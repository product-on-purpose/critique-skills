# what-it-is:   the three invariants every prose-view finding must hold (E82 rework)
# what-it-does: runs critique-clarity and critique-argument's scripted lanes over every corpus and golden
#               markdown file plus adversarial fixtures, and checks each finding's evidence and location
#               against the source and against the scorer's own location resolver
# why:          an adversarial review of the first E82 build found evidence that was not a quote and
#               "paragraph N" locations that pointed at the wrong block; nothing tested either
# used-by:      python -m pytest
"""Invariants of the prose view, checked through real findings.

1. **Evidence is a quote.** The quoted part of every finding's evidence is a span of the artifact,
   compared the way `contract.evidence` compares a quotation (whitespace collapsed, quotes unified).
2. **Every location resolves to the right text.** A "paragraph N" location, resolved by bench's own
   resolver (`bench/metrics/resolve_markdown.py`), names a block that holds the evidence. A "line N"
   location names a line inside a block that holds it. A "list item K" location names a section that
   holds it.
3. **Ordinary documents are unchanged.** On a document with none of the constructs the prose view drops
   or splits, the blocks and paragraph numbers equal what `main`'s parser produced before E82. The only
   difference allowed is whitespace: the old parser joined hard-wrapped lines without stripping them.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from bench.metrics.markdown_blocks import parse_markdown
from bench.metrics.resolve_markdown import resolve
from contract.evidence import normalize
from skills._shared.artifact import Artifact
from skills._shared.merge import run_script_checks
from skills._shared.prose import parse_prose_blocks

REPO = Path(__file__).resolve().parents[3]
SKILLS = ("critique-clarity", "critique-argument")

ADVERSARIAL = {
    "inline-comment": (
        "# Report\n\nThe report was <!-- hidden -->written by the team last week. It was reviewed.\n"
    ),
    "wrapped-wordy": "# Save\n\nSave the file in\n order to proceed with the export.\n",
    "front-matter-rule-linkdef": (
        "---\ntitle: Notes\n---\n\n# Release notes\n\n[1]: https://example.com\n\n---\n\n"
        "The export was written by the platform team.\n\nIn order to ship, the review was finished.\n"
    ),
    "fence-in-list": (
        "# Steps\n\n- Step one:\n\n  ```\n  The shall was written by code.\n  ```\n\n"
        "  The rest of step one was written by hand.\n\n"
        "After the list, the report was written by the team.\n"
    ),
    "unclosed-fence-in-list": (
        "# Steps\n\n- Step one:\n\n  ```\n  code\n\nAfter the list, the report was written by the team.\n"
    ),
    "nested-bullets": (
        "# Plan\n\n- Parent item was approved by the board.\n    - Child item was written by the team.\n"
    ),
    "dashes-around-prose": (
        "---\nThe intro was written by the team.\n---\n\nThe body was reviewed by the board.\n"
    ),
    "pipe-led-prose": (
        "# Notes\n\n| this line starts with a pipe but the report was written by the team.\n"
        "It is not a table.\n"
    ),
    "table-then-heading": (
        "# Data\n\n| A | B |\n|---|---|\n| 1 | 2 |\n## Findings\n\nThe report was written by the team.\n"
    ),
    "labels-and-sign-offs": (
        "# Status\n\n**It was written.**\n\nThe review was finished by the board.\n\n"
        "Thanks to automation, the export was finished in order to ship.\n\nThanks,\nMaria\n"
    ),
    "shall-in-comment": (
        "# Rules\n\nThe system shall log every event.\n\n"
        "<!-- The service shall retry. The client shall wait. You must not skip. -->\n\n"
        "Users can export a report.\n"
    ),
    "glued-paragraph": (
        "# Plan\n\n- An item.\nThe paragraph after the list was written by the team.\n"
    ),
    # The second review's inputs (round 2).
    "r2-comment-in-heading": "# Over<!-- hidden -->view\n\nThe report was written by the team.\n",
    "r2-nested-fence-lengths": (
        "# Notes\n\n````\n```\n\nsample\n````\n\nThe report was written.\n\nThe appendix follows.\n"
    ),
    "r2-short-heading-list": "# Q\n\n- The report was written.\n",
    "r2-glued-heading": "# Notes\nThe report was written.\n",
    "r2-comment-opener-in-code-span": "Use `<!--` as a marker.\n\nThe report was written.\n",
    "r2-comment-opener-in-info-string": (
        "```text <!-- literal\nThe report was written.\n```\n\nThe log was reviewed.\n"
    ),
    "r2-fence-on-bullet-line": "- ```text\n  The report was written.\n  ```\n\nThe log was reviewed.\n",
    "r2-indented-code-after-heading": "# Notes\n    The report was written.\n",
    "r2-indented-heading-ends-table": (
        "| A | B |\n| --- | --- |\n  ## Findings\nThe report was written.\n"
    ),
    "r2-bad-fence-in-table": "| A | B |\n| --- | --- |\n```bad`info | The report was written.\n",
    "r2-invalid-link-definition": "[ref]: /help The report was written.\n",
    "r2-link-title-next-line": "[ref]: /help\n  \"The report was written.\"\n",
    "r2-dashes-around-mixed-prose": (
        "---\nNotes: The report was written.\nThe log was reviewed.\n\n---\n\nActual body.\n"
    ),
    "r2-tab-in-list-continuation": "- Item.\n\n  \tThe report was written.\n",
}


def _documents():
    docs = []
    for path in sorted(REPO.glob("bench/corpus/*/*.md")):
        if path.parent.name in ("toy",):
            continue
        docs.append((path.relative_to(REPO).as_posix(), path.read_text(encoding="utf-8")))
    for skill in SKILLS:
        for path in sorted((REPO / "skills" / skill / "examples").glob("*.md")):
            docs.append((path.relative_to(REPO).as_posix(), path.read_text(encoding="utf-8")))
    for name, text in ADVERSARIAL.items():
        docs.append((f"adversarial/{name}.md", text))
    return docs


DOCUMENTS = _documents()

# Evidence shapes that measure rather than quote (contract.evidence's "measurement").
_MEASURED = (
    re.compile(r"^\d+ words in one paragraph\.$"),
    re.compile(r"^\d+ words follow this heading"),
    re.compile(r"^\d+ conclusion-marker phrases found across \d+ words\.$"),
    re.compile(r"^\d+ of \d+ sentences \(\d+\.\d+\) carry at least one hedging term\.$"),
)
_PREFIXES = (
    re.compile(r"^heading: "),
    re.compile(r"^\d+-word sentence, \d+ subordinate-clause markers: "),
    re.compile(r"^\d+-word sentence: "),
)


def _quoted_part(evidence):
    """The part of an evidence string that claims to quote the artifact, or None for a measurement."""
    if any(p.match(evidence) for p in _MEASURED):
        return None
    for prefix in _PREFIXES:
        evidence = prefix.sub("", evidence)
    if evidence.endswith("..."):
        evidence = evidence[:-3]
    return evidence


def _findings():
    out = []
    for name, text in DOCUMENTS:
        artifact = Artifact(path=Path(name).name, text=text, sha256="0" * 64, disk_path=Path(name))
        for skill in SKILLS:
            for finding in run_script_checks(skill, artifact, repo_root=REPO):
                out.append((name, text, skill, finding))
    return out


FINDINGS = _findings()


def test_the_invariants_see_findings_from_every_source():
    names = {name for name, *_ in FINDINGS}
    assert any(n.startswith("bench/corpus/") for n in names)
    assert any(n.startswith("adversarial/") for n in names)
    assert len(FINDINGS) > 50


@pytest.mark.parametrize("name,text,skill,finding", FINDINGS, ids=lambda v: v if isinstance(v, str) else None)
def test_evidence_is_a_quote_of_the_artifact(name, text, skill, finding):
    quoted = _quoted_part(finding.evidence)
    if quoted is None:
        return
    assert "\n" not in finding.evidence
    assert normalize(quoted) in normalize(text), f"{finding.criterion} evidence is not in the artifact"


def _section_span(doc, title_norm, text_lines):
    """(first_line, last_line) of the section under the heading the scorer resolved."""
    from bench.metrics.text_util import normalize_heading

    for pos in doc.heading_positions():
        block = doc.blocks[pos]
        if normalize_heading(block.title or "") == title_norm:
            end = len(text_lines)
            for later in doc.blocks[pos + 1:]:
                if later.kind == "heading":
                    end = later.line_start - 1
                    break
            return block.line_start, end
    return None


@pytest.mark.parametrize("name,text,skill,finding", FINDINGS, ids=lambda v: v if isinstance(v, str) else None)
def test_every_location_resolves_to_text_holding_the_evidence(name, text, skill, finding):
    quoted = _quoted_part(finding.evidence)
    location = finding.location
    if quoted is None or not re.search(r"\b(?:paragraph|line|list item) \d+\b", location):
        return
    doc = parse_markdown(text)
    want = normalize(quoted)
    resolved = resolve(doc, location)
    line_match = re.search(r"\bline (\d+)\b", location)
    if line_match:
        # A reader finds the line; the scorer reads "line N" only inside a paragraph block, so it finds
        # the section, which must hold the evidence too.
        pos = doc.block_at_line(int(line_match.group(1)))
        assert pos is not None, f"{location!r} names no block"
        assert want in normalize(doc.blocks[pos].text), f"{location!r} does not hold the evidence"
    if line_match or "list item" in location:
        section = re.split(r", (?:line|list item) \d+", location)[0]
        if section == location or not re.search(r", (?:line|list item) \d+$", location):
            return  # no section named: a line or list item before the first heading
        if resolved.section_title_norm is None:
            # Known limit: the scorer finds this section by title alone, and cannot find this one.
            blocks = parse_prose_blocks(text)
            assert not any(b.get("section") == section and b.get("section_resolves") for b in blocks), (
                f"{location!r}: the view says the scorer finds {section!r}, but it does not"
            )
            return
        span = _section_span(doc, resolved.section_title_norm, text.split("\n"))
        assert span is not None
        section_text = "\n".join(text.split("\n")[span[0] - 1:span[1]])
        assert want in normalize(section_text), f"{location!r}: the section does not hold the evidence"
        return
    assert resolved.paragraph_exact is not None, f"{location!r} does not resolve to a paragraph"
    block = doc.blocks[doc.paragraph_positions()[resolved.paragraph_exact - 1]]
    assert want in normalize(block.text), f"{location!r} resolves to a paragraph without the evidence"


# ---------------------------------------------------------------------------
# Invariant 3: main's parser, frozen as an oracle for ordinary documents
# ---------------------------------------------------------------------------

_OLD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def _main_parse_blocks(text):
    """critique-clarity's `_parse_blocks` on main before E82 (and critique-argument's, which was the
    same), copied verbatim apart from this docstring."""
    blocks = []
    lines = text.splitlines()
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        heading_match = _OLD_HEADING_RE.match(line)
        if heading_match:
            blocks.append({
                "kind": "heading",
                "level": len(heading_match.group(1)),
                "text": heading_match.group(2).strip(),
            })
            i += 1
            continue
        para_lines = []
        while i < n and lines[i].strip() and not _OLD_HEADING_RE.match(lines[i]):
            para_lines.append(lines[i])
            i += 1
        blocks.append({"kind": "paragraph", "text": " ".join(para_lines).strip()})
    return blocks


def _main_paragraph_numbers(blocks):
    """main's `_iter_paragraphs` numbering: relative to the last heading, else whole-document."""
    numbers = []
    count = 0
    for block in blocks:
        if block["kind"] == "heading":
            count = 0
            continue
        count += 1
        numbers.append(count)
    return numbers


_CONSTRUCT_RE = re.compile(
    r"^ {0,3}(?:```|~~~|\||[-*+] |\d+[.)] |---|\*\*\*|___|===|\[[^\]]+\]:|>|<)"
    r"|<!--|^(?:\*\*|__)|^ {4}|\t",
    re.MULTILINE,
)


# A heading with text on the very next line: bench reads the pair as one heading block, so that text
# has no paragraph number for the scorer and the view names it by line, a deliberate change from main.
_GLUED_HEADING_RE = re.compile(r"^ {0,3}#{1,6}[ \t].*\n[ \t]*\S", re.MULTILINE)


def _is_ordinary(text):
    if _CONSTRUCT_RE.search(text) or _GLUED_HEADING_RE.search(text):
        return False
    blocks = parse_prose_blocks(text)
    return all(b["kind"] in ("heading", "paragraph") for b in blocks)


ORDINARY = [(name, text) for name, text in DOCUMENTS if _is_ordinary(text)] + [
    ("synthetic/plain", "# Title\n\nOne line\nwrapped here.\n\n## Section two\n\nSecond.\n\nThird.\n"),
    ("synthetic/no-heading", "First paragraph.\n\nSecond paragraph\nwrapped.\n"),
    ("synthetic/indented-wrap", "# Save time\n\nSave the file in\n order to proceed.\n"),
]


def test_ordinary_documents_exist_in_the_corpus():
    assert any(name.startswith("bench/corpus/") for name, _ in ORDINARY)


def _collapse(text):
    return re.sub(r"\s+", " ", text).strip()


@pytest.mark.parametrize("name,text", ORDINARY, ids=[n for n, _ in ORDINARY])
def test_ordinary_documents_parse_as_main_parsed_them(name, text):
    old = _main_parse_blocks(text)
    new = parse_prose_blocks(text)
    assert [(b["kind"], _collapse(b["text"])) for b in new] == [(b["kind"], _collapse(b["text"])) for b in old]
    # A heading the scorer cannot find by title (shorter than four characters, or shared) makes the
    # number a whole-file count, a deliberate change from main; skip the comparison there.
    resolvable_headings = all(
        b["section_resolves"] for b in new if b["kind"] == "paragraph" and b["section"]
    )
    if resolvable_headings:
        assert [b["paragraph"] for b in new if b["kind"] == "paragraph"] == _main_paragraph_numbers(old)
