# what-it-is:   the shared "prose view" of a markdown artifact (E82)
# what-it-does: splits markdown text into heading, paragraph, list-item and label blocks, dropping the
#               constructs a prose criterion must not read as prose
# why:          clarity and argument each carried a copy of a parser that read table rows, code,
#               front matter, comments and list items as sentences and paragraphs
# used-by:      skills/critique-clarity/scripts/checks.py, skills/critique-argument/scripts/checks.py
"""The prose view of a markdown artifact.

`parse_prose_blocks(text)` returns the blocks a prose criterion may read, in document order. Each block
is a dict with these keys:

- `kind`: `"heading"`, `"paragraph"`, `"list_item"` or `"label"`.
- `text`: the block's prose. Hard-wrapped lines are joined with one space, as the old parsers did.
- `line_start`, `line_end`: 1-based inclusive line numbers in the ORIGINAL file, so a caller can still
  point at the right place. Stripping never shifts them, because nothing is rewritten: constructs are
  skipped line by line, not cut out of a copy of the text.
- `level`: the heading level, present only on a heading.
- `label`: the run-in label text (without its bold markers) when a paragraph or list item opened with
  one, else absent.

Every `text` is a substring of the original artifact with only line breaks and the leading run-in
label removed, so a finding that quotes it is still an exact quote of the artifact (apart from the
hard-wrap join the old parsers already did).

## What is dropped (never reaches a prose criterion)

YAML front matter (a `---` first line to the next `---` or `...`), fenced code (backtick or tilde, the
CommonMark close rule: a closing fence of the same character, at least as long as the opener, with
nothing after it; an unclosed fence runs to the end of the file), indented code after a blank line,
HTML comments (single- or multi-line, also inline), link reference definitions (`[1]: https://...`),
thematic breaks (`---`, `***`, `___`), tables (a header row plus a delimiter row, or any line that
starts with `|`, up to the next blank line), a lone salutation line (`Hi team,`) and a closing
sign-off (`Thanks,` and an optional name). A line of the form `Title` over `===` or `---` is a
setext heading, as in CommonMark.

## Decision: list items

Each list item is its own unit, `kind == "list_item"`. The old parsers joined a whole list into one
paragraph, which produced a 43-word "sentence" out of an email's four bullets and drew
PLAIN-TRANSITIONS because no bullet opens with a transition word. Neither is a defect of the artifact.
A list item is still prose: a bullet can hold a passive verb, a double negative or a 60-word sentence.
So list items are read by sentence-level criteria, one item at a time, and never by paragraph-level
criteria (opening sentence, transitions, paragraph length). They are also not counted as paragraphs,
which matches bench's normative block parser (`bench/metrics/markdown_blocks.py`, where a list is an
"other" block) and keeps "paragraph N" in a finding's location meaning what the scorer means by it.
Nested items are separate units; continuation lines (lazy or indented, including after a blank line)
join the item they continue. A task-list checkbox (`[ ]`, `[x]`) is dropped from the text.

## Decision: run-in labels

A paragraph or list item that opens with a bold span (`**What this release does.**`) followed by more
text is a paragraph with a run-in label: the label is removed from `text` and recorded under `label`,
so the paragraph's opening sentence is its real first sentence. The bold span must end in `.` or `:`
inside or directly after the markers, so ordinary emphasis (`**Important** news arrived`) stays in the
text. A paragraph that consists of the bold span alone is a `"label"` block: it carries no prose, but it
behaves like a heading for "what opens a topic", so the paragraph after it is an opener. A salutation
is also a `"label"` block, for the same reason. The caller decides what an opener means; clarity
exempts a paragraph that follows a label, or carries one, from PLAIN-TRANSITIONS.

## Known limits

This is a line-based scanner, not a CommonMark parser. It does not read blockquotes (a `>` line stays in
the text, as before), raw HTML blocks other than comments, or footnote definitions. An ordinary line
that happens to look like a salutation or sign-off closed by a name is dropped. Bench's parser counts
front matter, a lone rule and a link definition as paragraphs; this view does not, so for an artifact
holding one of those, a "paragraph N" here can be lower than the scorer's N.
"""

from __future__ import annotations

import re

_ATX_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_THEMATIC_BREAK_RE = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
_SETEXT_RE = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
_LINK_DEF_RE = re.compile(r"^ {0,3}\[[^\]\n]+\]:[ \t]*\S")
_BULLET_RE = re.compile(r"^( {0,3})([-*+]|\d{1,9}[.)])(?:[ \t]+|$)(.*)$")
_TABLE_DELIM_RE = re.compile(r"^ {0,3}\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
_TABLE_ROW_START_RE = re.compile(r"^ {0,3}\|")
_INDENTED_CODE_RE = re.compile(r"^(?: {4}|\t)")
_TASK_BOX_RE = re.compile(r"^\[[ xX]\][ \t]+")
_RUN_IN_LABEL_RE = re.compile(
    r"^(?:\*\*|__)(?P<label>[^*_\n]{1,100}?)(?:\*\*|__)(?P<after>[ \t]*[:.]?)[ \t]*(?P<rest>.*)$",
    re.DOTALL,
)
_SALUTATION_RE = re.compile(
    r"^(?:hi|hello|hey|dear|greetings|good\s+(?:morning|afternoon|evening))\b[^.!?\n]{0,60}[,:!]$",
    re.IGNORECASE,
)
_SIGN_OFF_RE = re.compile(
    r"^(?:thanks|thank\s+you|many\s+thanks|with\s+thanks|best|best\s+regards|kind\s+regards|"
    r"warm\s+regards|warmest\s+regards|regards|cheers|sincerely|yours\s+sincerely|yours\s+truly|"
    r"warmly|cordially|all\s+the\s+best|take\s+care)\b[ \t]*[,.!]*[ \t]*"
    r"(?:[A-Z][\w'’.-]*(?:[ \t]+[A-Z][\w'’.-]*){0,2})?$",
    re.IGNORECASE,
)
_NAME_LINE_RE = re.compile(r"^[A-Z][\w'’.-]*(?:[ \t]+[A-Z][\w'’.-]*){0,2}$")
_COMMENT_OPEN = "<!--"
_COMMENT_CLOSE = "-->"


def _strip_comments(line, in_comment):
    """Remove HTML comment spans from one line. Returns (remaining_line, in_comment_after).

    An unclosed comment swallows the rest of the line and every following line until a line holding
    the closer, as CommonMark's HTML block type 2 does."""
    out = []
    pos = 0
    while pos < len(line):
        if in_comment:
            end = line.find(_COMMENT_CLOSE, pos)
            if end < 0:
                return "".join(out), True
            pos = end + len(_COMMENT_CLOSE)
            in_comment = False
            continue
        start = line.find(_COMMENT_OPEN, pos)
        if start < 0:
            out.append(line[pos:])
            break
        out.append(line[pos:start])
        pos = start + len(_COMMENT_OPEN)
        in_comment = True
    return "".join(out), in_comment


def _fence_closes(line, fence):
    """CommonMark's close rule: the same character, at least as many of it as the opener, then only
    whitespace."""
    stripped = line.lstrip(" ")
    if len(line) - len(stripped) > 3 or not stripped.startswith(fence[0]):
        return False
    run = len(stripped) - len(stripped.lstrip(fence[0]))
    return run >= len(fence) and not stripped[run:].strip()


def _split_run_in_label(text, *, whole_paragraph):
    """Return (label, rest). `label` is None when the text does not open with a run-in label."""
    match = _RUN_IN_LABEL_RE.match(text)
    if not match:
        return None, text
    label = match.group("label").strip()
    inner_punct = label[-1:] in (".", ":") if label else False
    after = match.group("after").strip()
    rest = match.group("rest").strip()
    if not rest:
        # The bold span is the whole text.
        return (label, "") if whole_paragraph else (None, text)
    if inner_punct or after in (".", ":"):
        return label, rest
    return None, text


def _is_salutation(lines):
    return len(lines) == 1 and len(lines[0].split()) <= 8 and bool(_SALUTATION_RE.match(lines[0].strip()))


def _is_sign_off(lines):
    if not 1 <= len(lines) <= 3 or any(len(line.split()) > 6 for line in lines):
        return False
    if not _SIGN_OFF_RE.match(lines[0].strip()):
        return False
    return all(_NAME_LINE_RE.match(line.strip()) for line in lines[1:])


def parse_prose_blocks(text):
    """See the module docstring. Returns a list of block dicts in document order."""
    lines = text.lstrip("﻿").splitlines()
    n = len(lines)
    blocks = []

    # Front matter: a "---" first line closed by "---" or "...".
    i = 0
    if n and lines[0].strip() == "---":
        for j in range(1, n):
            if lines[j].strip() in ("---", "..."):
                i = j + 1
                break

    in_comment = False
    fence = None
    para = []  # (line_number, text) of the paragraph being collected
    item = None  # {"lines": [(line_number, text)]} of the list item being collected
    after_blank = True  # the previous block-level line was blank (or the start)

    def flush_para():
        nonlocal para
        if not para:
            return
        raw_lines = [t for _, t in para]
        start, end = para[0][0], para[-1][0]
        para = []
        stripped = [t.strip() for t in raw_lines]
        if _is_salutation(stripped):
            blocks.append({"kind": "label", "text": "", "line_start": start, "line_end": end})
            return
        if _is_sign_off(stripped):
            return
        joined = " ".join(stripped).strip()
        label, rest = _split_run_in_label(joined, whole_paragraph=True)
        if label is not None and not rest:
            blocks.append({"kind": "label", "text": "", "line_start": start, "line_end": end, "label": label})
            return
        block = {"kind": "paragraph", "text": rest, "line_start": start, "line_end": end}
        if label is not None:
            block["label"] = label
        blocks.append(block)

    def flush_item():
        nonlocal item
        if item is None:
            return
        parts = item
        item = None
        joined = " ".join(t.strip() for _, t in parts).strip()
        joined = _TASK_BOX_RE.sub("", joined)
        label, rest = _split_run_in_label(joined, whole_paragraph=False)
        if label is not None:
            joined = rest
        if not joined:
            return
        block = {"kind": "list_item", "text": joined, "line_start": parts[0][0], "line_end": parts[-1][0]}
        if label is not None:
            block["label"] = label
        blocks.append(block)

    def flush_all():
        flush_para()
        flush_item()

    while i < n:
        number = i + 1
        line = lines[i]
        i += 1

        if fence is not None:
            if _fence_closes(line, fence):
                fence = None
            continue

        before_comment = in_comment
        line, in_comment = _strip_comments(line, in_comment)
        had_comment = before_comment or in_comment or _COMMENT_OPEN in lines[number - 1]
        if had_comment and not line.strip():
            # A comment-only line separates blocks like a blank line.
            flush_para()
            after_blank = True
            continue

        if not line.strip():
            flush_para()
            after_blank = True
            continue

        # A fence opener (backtick info strings may not hold a backtick).
        fence_match = _FENCE_OPEN_RE.match(line)
        if fence_match and not (fence_match.group(1)[0] == "`" and "`" in fence_match.group(2)):
            flush_all()
            fence = fence_match.group(1)
            after_blank = True
            continue

        # Indented code after a blank line, unless it continues a list item.
        if after_blank and not para and _INDENTED_CODE_RE.match(line):
            if item is not None:
                item.append((number, line))
            continue

        if item is not None and after_blank and not _BULLET_RE.match(line):
            # After a blank line, an indented line continues a loose list item; anything else ends it.
            if line.startswith("  ") and not _ATX_HEADING_RE.match(line):
                item.append((number, line))
                after_blank = False
                continue
            flush_item()

        # Thematic break (checked before bullets, since "* * *" and "- - -" are rules).
        if _THEMATIC_BREAK_RE.match(line):
            if para and _SETEXT_RE.match(line):
                # A paragraph over "---" or "===" is a setext heading.
                text_ = " ".join(t.strip() for _, t in para)
                level = 1 if line.strip().startswith("=") else 2
                blocks.append({
                    "kind": "heading", "level": level, "text": text_,
                    "line_start": para[0][0], "line_end": number,
                })
                para = []
            else:
                flush_all()
            after_blank = True
            continue
        if para and re.match(r"^ {0,3}=+[ \t]*$", line):
            text_ = " ".join(t.strip() for _, t in para)
            blocks.append({
                "kind": "heading", "level": 1, "text": text_,
                "line_start": para[0][0], "line_end": number,
            })
            para = []
            after_blank = True
            continue

        heading_match = _ATX_HEADING_RE.match(line)
        if heading_match:
            flush_all()
            blocks.append({
                "kind": "heading",
                "level": len(heading_match.group(1)),
                "text": heading_match.group(2).strip(),
                "line_start": number,
                "line_end": number,
            })
            after_blank = False
            continue

        # Link reference definitions cannot interrupt a paragraph.
        if not para and _LINK_DEF_RE.match(line):
            flush_item()
            after_blank = False
            continue

        # Tables: a header row over a delimiter row, or any line starting with a pipe.
        is_table_start = bool(_TABLE_ROW_START_RE.match(line)) or (
            "|" in line and i < n and _TABLE_DELIM_RE.match(lines[i]) and "|" in (line + lines[i])
        )
        if is_table_start:
            flush_all()
            while i < n and lines[i].strip():
                i += 1
            after_blank = True
            continue

        bullet = _BULLET_RE.match(line)
        if bullet and bullet.group(3).strip():
            marker = bullet.group(2)
            interrupts = not para or not marker[0].isdigit() or marker.rstrip(".)") == "1"
            if interrupts:
                flush_all()
                item = [(number, bullet.group(3))]
                after_blank = False
                continue

        if item is not None and not para:
            # Lazy continuation of the current list item.
            item.append((number, line))
            after_blank = False
            continue

        para.append((number, line))
        after_blank = False

    flush_all()
    return blocks


def prose_text(blocks):
    """Every readable block's text joined by one space: headings, paragraphs and list items. A label
    block carries no prose and is skipped."""
    return " ".join(b["text"] for b in blocks if b["kind"] != "label" and b["text"])
