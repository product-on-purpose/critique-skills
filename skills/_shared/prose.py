# what-it-is:   the shared "prose view" of a markdown artifact (E82)
# what-it-does: splits markdown text into heading, paragraph, list-item and label blocks, dropping the
#               constructs a prose criterion must not read as prose, and maps every block back to the
#               source so evidence is an exact quote and a location resolves where the scorer looks
# why:          clarity and argument each carried a copy of a parser that read table rows, code,
#               front matter, comments and list items as sentences and paragraphs
# used-by:      skills/critique-clarity/scripts/checks.py, skills/critique-argument/scripts/checks.py
"""The prose view of a markdown artifact.

`parse_prose_blocks(text)` returns the blocks a prose criterion may read, in document order. Each block
is a dict with these keys:

- `kind`: `"heading"`, `"paragraph"`, `"list_item"` or `"label"`.
- `text`: the block's prose, the visible text of each source line stripped and joined with one space
  (the old parsers' hard-wrap join). An inline HTML comment is not part of `text`, so no criterion reads
  it.
- `line_start`, `line_end`: 1-based inclusive line numbers in the original file, counted the way
  bench's normative parser counts them (`text.split("\\n")`).
- `level`: the heading level, present only on a heading.
- `label`, `body_start`: present when a paragraph or list item opens with a run-in label
  (`**What this release does.** It adds export.`). `label` is the label's text without its bold
  markers; `text[body_start:]` is the body after it. The label stays in `text`, so a sentence-level
  criterion still reads it; paragraph-level criteria read the body.
- `section`, `paragraph`: where the scorer finds this block. `section` is the title of the nearest
  heading before it in bench's normative block parse, or None. `paragraph` is the block's paragraph
  number counted from that heading (or from the top of the file when `section` is None), or None
  when the scorer does not read this block's first line as part of a paragraph. `section_resolves`
  says whether the scorer can find `section` by its title (see "Locations").

## Quotes

`quote(block, start, end)` returns the source text behind `block["text"][start:end]`: the exact span of
the original file, with each line break and the indentation around it written as one space. A
sentence that runs across an inline comment is quoted with the comment in it, because that is what
the file holds. `quote_fragment(block, fragment)` does the same for the first occurrence of a
substring of `text`. Every quote therefore passes `contract.evidence`'s quotation test, which compares
whitespace-collapsed text.

## Locations

bench (`bench/metrics/markdown_blocks.py`) resolves "Heading, paragraph N" by splitting the file into
blank-line-separated blocks and counting the paragraph blocks under that heading. It counts some
blocks this view drops (front matter, a lone rule, a link definition, a bold label line) and does not
count some it keeps (a list, a block opened by a table row). `_bench_layout` is a copy of that rule, so
a paragraph number here always names the block the scorer will look in. The copy lives here because a
benchmark cell runs the plugin without `bench/`; `skills/_shared/tests/test_prose.py` holds it equal
to the original. The scorer finds a section only by a title of at least four characters that no other
heading shares (`bench/metrics/resolve_markdown.py`); for any other title it reads the number as a
whole-file count, so `paragraph` is then the whole-file count too.

## What is dropped (never reaches a prose criterion)

- YAML front matter: a `---` first line, a closing `---` or `...`, and a first content line shaped
  like a key (`title: ...`). Anything else between two `---` lines is prose and rules.
- Fenced code (backtick or tilde, CommonMark's close rule, an unclosed fence runs to the end of its
  container), including a fence inside a list item, which opens and closes at the item's indentation.
- Indented code after a blank line, and indented code inside a list item.
- HTML comments (single-line, multi-line and inline).
- Link reference definitions (`[1]: https://...`), where one may start (not inside a paragraph).
- Thematic breaks (`---`, `***`, `___`). A paragraph over `===` or `---` (any length) is a setext
  heading, checked before the rule, as in CommonMark.
- Tables: a header row with a pipe over a delimiter row with the same number of cells, then its rows,
  up to a blank line or the start of another block. A line that merely starts with a pipe is prose.
- A lone salutation line (`Hi team,`) before any prose (an email header line such as
  `**Subject**: ...` does not count as prose), and a closing sign-off (`Thanks,` and an optional
  name) after the last prose.

## Decision: list items

Each list item is its own unit, `kind == "list_item"`. The old parsers joined a whole list into one
paragraph, which produced a 43-word "sentence" out of an email's four bullets and drew
PLAIN-TRANSITIONS because no bullet opens with a transition word. Neither is a defect of the artifact.
A list item is still prose: a bullet can hold a passive verb, a double negative or a 60-word sentence.
So list items are read by sentence-level criteria, one item at a time, and never by paragraph-level
criteria (opening sentence, transitions, paragraph length). A nested item is its own unit. Continuation
lines join the item they continue: lazy lines, and lines after a blank line indented to the item's
content. A task-list checkbox (`[ ]`, `[x]`) is not part of the text.

bench's scorer has no anchor for a list item: it finds "Heading, list item K" by the heading alone. So
a list item under a heading the scorer cannot find by title (shorter than four characters, or shared
with another heading) has a location the scorer cannot resolve. A line number does not help, because
the scorer reads "line N" only when the line falls in a paragraph block.

## Decision: labels

A paragraph or list item that opens with a bold span ending in `.` or `:` (inside the markers or just
after them) has a run-in label. A paragraph that is a bold span alone (`**Summary**`,
`**It was written.**`) is a label line: a paragraph with `label_line` set and an empty body. No label
is ever removed from `text`, so no sentence is erased; the label only changes what opens a topic. A
label line opens a topic like a heading, so the paragraph after it is an opener
(`opens_after_label`). A lone salutation before any prose is a `"label"` block, the one block kind that
carries no prose. The caller decides what an opener means; clarity exempts a label line, a paragraph
with a run-in label, and a paragraph after a label from PLAIN-TRANSITIONS, and reads a paragraph's
opening sentence from its body.

## Known limits

This is a line-based scanner, not a CommonMark parser. It does not read blockquotes (a `>` line stays
in the text, as before), raw HTML blocks other than comments, or footnote definitions. A tab counts as
four columns of indentation wherever indentation matters.
"""

from __future__ import annotations

import re
import unicodedata

# ---------------------------------------------------------------------------
# The prose scanner
# ---------------------------------------------------------------------------

_ATX_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.*)$")
_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_THEMATIC_BREAK_RE = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
_SETEXT_RE = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
# A link reference definition: a label, a destination, and an optional title; nothing else on the
# line. A title may also stand alone on the next line.
_LINK_TITLE = r"(?:\"[^\"]*\"|'[^']*'|\([^()]*\))"
_LINK_DEF_RE = re.compile(
    r"^ {0,3}\[[^\]\n]+\]:[ \t]*(?:<[^<>\n]*>|[^\s<>]+)(?P<title>[ \t]+" + _LINK_TITLE + r")?[ \t]*$"
)
_LINK_TITLE_LINE_RE = re.compile(r"^[ \t]*" + _LINK_TITLE + r"[ \t]*$")
_CODE_SPAN_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_BULLET_RE = re.compile(r"^([-*+]|\d{1,9}[.)])(?:[ \t]+|$)")
_TABLE_DELIM_RE = re.compile(r"^ {0,3}\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$")
_FRONT_MATTER_KEY_RE = re.compile(r"^[A-Za-z0-9_\"'][^:]{0,80}:(?:[ \t]|$)")
_TASK_BOX_RE = re.compile(r"^\[[ xX]\][ \t]+")
_RUN_IN_LABEL_RE = re.compile(
    r"^(?:\*\*|__)(?P<label>[^*_\n]{1,100}?)(?:\*\*|__)(?P<after>[ \t]*[:.]?)[ \t]*(?P<rest>.*)$",
    re.DOTALL,
)
_SALUTATION_RE = re.compile(
    r"^(?:hi|hello|hey|dear|greetings|good\s+(?:morning|afternoon|evening))\b[^.!?\n]{0,60}[,:!]$",
    re.IGNORECASE,
)
# The sign-off word is matched in any case; a name after it must be capitalized, so a sentence such as
# "Thanks to automation." never reads as a sign-off.
_SIGN_OFF_RE = re.compile(
    r"^(?i:thanks|thank\s+you|many\s+thanks|with\s+thanks|best|best\s+regards|kind\s+regards|"
    r"warm\s+regards|warmest\s+regards|regards|cheers|sincerely|yours\s+sincerely|yours\s+truly|"
    r"warmly|cordially|all\s+the\s+best|take\s+care)[ \t]*[,.!]*"
    r"(?:[ \t]+[A-Z][\w'’.-]*(?:[ \t]+[A-Z][\w'’.-]*){0,2})?$"
)
_NAME_LINE_RE = re.compile(r"^[A-Z][\w'’.-]*(?:[ \t]+[A-Z][\w'’.-]*){0,2}$")
_LINE_BREAK_RUN_RE = re.compile(r"[ \t]*\r?\n[ \t]*")
_COMMENT_OPEN = "<!--"
_COMMENT_CLOSE = "-->"


def _visible(line, in_comment):
    """The line with HTML comment spans removed, as (visible_text, raw_columns, in_comment_after).

    raw_columns[k] is the column in `line` that visible_text[k] came from. An unclosed comment swallows
    the rest of the line and every following line until a line holding the closer, as CommonMark's
    HTML block type 2 does."""
    vis = []
    cols = []
    pos = 0
    n = len(line)
    # An opener inside an inline code span is literal text, not a comment.
    code_spans = [m.span() for m in _CODE_SPAN_RE.finditer(line)]

    def find_open(from_pos):
        at = line.find(_COMMENT_OPEN, from_pos)
        while at >= 0 and any(a <= at < b for a, b in code_spans):
            at = line.find(_COMMENT_OPEN, at + 1)
        return at

    while pos < n:
        if in_comment:
            end = line.find(_COMMENT_CLOSE, pos)
            if end < 0:
                break
            pos = end + len(_COMMENT_CLOSE)
            in_comment = False
            continue
        start = find_open(pos)
        stop = n if start < 0 else start
        vis.append(line[pos:stop])
        cols.extend(range(pos, stop))
        if start < 0:
            break
        pos = start + len(_COMMENT_OPEN)
        in_comment = True
    return "".join(vis), cols, in_comment


def _indent(text):
    """Leading indentation in columns, a tab advancing to the next multiple of four (CommonMark's tab
    stop)."""
    width = 0
    for ch in text:
        if ch == " ":
            width += 1
        elif ch == "\t":
            width += 4 - width % 4
        else:
            break
    return width


def _fence_opener(text):
    """(char, length) when `text`, after up to three columns of indentation, opens a fence. A backtick
    fence's info string may not hold a backtick."""
    if _indent(text) > 3:
        return None
    match = _FENCE_OPEN_RE.match(text.lstrip(" \t"))
    if not match or (match.group(1)[0] == "`" and "`" in match.group(2)):
        return None
    return match.group(1)[0], len(match.group(1))


def _fence_closes(text, fence_char, fence_len, container=0):
    """CommonMark's close rule, relative to the fence's container: up to three columns of indentation,
    the same character at least as many times as the opener, then only whitespace."""
    if _indent(text) - container > 3:
        return False
    stripped = text.lstrip(" \t")
    if not stripped.startswith(fence_char):
        return False
    run = len(stripped) - len(stripped.lstrip(fence_char))
    return run >= fence_len and not stripped[run:].strip()


def _table_cells(row):
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    return len(re.split(r"(?<!\\)\|", row))


def _is_table_start(header, delimiter):
    if "|" not in header or not _TABLE_DELIM_RE.match(delimiter):
        return False
    if "|" not in delimiter and not header.strip().startswith("|"):
        # A one-column delimiter without a pipe is a setext underline unless the header is a pipe row.
        return False
    return _table_cells(header) == _table_cells(delimiter)


def _interrupts_table(vis):
    stripped = vis.lstrip()
    return bool(
        _ATX_HEADING_RE.match(vis)
        or _fence_opener(vis)
        or _THEMATIC_BREAK_RE.match(vis)
        or stripped.startswith(">")
        or _BULLET_RE.match(stripped)
    )


def _is_front_matter_line(line):
    """A line YAML front matter can hold: a key, a list entry, a comment, or an indented continuation."""
    return bool(
        _FRONT_MATTER_KEY_RE.match(line)
        or line.startswith((" ", "\t", "- ", "#"))
        or line.strip() == "-"
    )


def _front_matter_end(lines):
    """Index just past the front matter, or 0 when the file has none: a `---` first line, a closing
    `---` or `...`, a key as the first content line, and every content line shaped like YAML."""
    if not lines or lines[0].strip() != "---":
        return 0
    for j in range(1, len(lines)):
        if lines[j].strip() in ("---", "..."):
            content = [line for line in lines[1:j] if line.strip()]
            if (content and _FRONT_MATTER_KEY_RE.match(content[0].strip())
                    and all(_is_front_matter_line(line) for line in content)):
                return j + 1
            return 0
    return 0


class _Unit:
    """The source lines behind one block being collected: (line_index, visible_text, raw_columns,
    content_start) per line, content_start the first visible character that belongs to the block."""

    def __init__(self):
        self.pieces = []

    def add(self, index, vis, cols, start=0):
        self.pieces.append((index, vis, cols, start))

    def __bool__(self):
        return bool(self.pieces)


def _assemble(pieces, offsets):
    """Join the pieces' stripped visible text with one space. Returns (text, positions), positions[k]
    the offset in the original file of text[k], or -1 for a joining space."""
    chars = []
    positions = []
    for index, vis, cols, start in pieces:
        segment = vis[start:]
        lead = len(segment) - len(segment.lstrip())
        body = segment.strip()
        if not body:
            continue
        if chars:
            chars.append(" ")
            positions.append(-1)
        base = offsets[index]
        first = start + lead
        for k, ch in enumerate(body):
            chars.append(ch)
            positions.append(base + cols[first + k])
    return "".join(chars), positions


_HEADER_LINE_RE = re.compile(r"^(?:\*\*|__)?(?:subject|to|from|cc|bcc|date|re)(?:\*\*|__)?[ \t]*:", re.IGNORECASE)


def _is_header_line(block):
    """An email header line (`**Subject**: ...`, `To: ...`) before the greeting. A salutation may
    follow one and still be a salutation."""
    return block["kind"] == "paragraph" and "\n" not in block["text"] and bool(_HEADER_LINE_RE.match(block["text"]))


def _is_salutation(text):
    return len(text.split()) <= 8 and bool(_SALUTATION_RE.match(text))


def _is_sign_off(pieces):
    texts = [vis[start:].strip() for _, vis, _, start in pieces]
    texts = [t for t in texts if t]
    if not 1 <= len(texts) <= 3 or any(len(t.split()) > 6 for t in texts):
        return False
    if not _SIGN_OFF_RE.match(texts[0]):
        return False
    return all(_NAME_LINE_RE.match(t) for t in texts[1:])


def _split_label(text):
    """Return (label, body_start) for a text opening with a run-in label, else (None, 0). body_start is
    len(text) when the bold span is the whole text."""
    match = _RUN_IN_LABEL_RE.match(text)
    if not match:
        return None, 0
    label = match.group("label").strip()
    if not label:
        return None, 0
    inner_punct = label[-1] in ".:!?"
    after = match.group("after").strip()
    if not match.group("rest").strip():
        return label, len(text)
    if inner_punct or after in (".", ":"):
        return label, match.start("rest")
    return None, 0


def parse_prose_blocks(text):
    """See the module docstring. Returns a list of block dicts in document order."""
    source = text
    raw_lines = text.split("\n")
    offsets = []
    position = 0
    for raw in raw_lines:
        offsets.append(position)
        position += len(raw) + 1
    lines = [raw[:-1] if raw.endswith("\r") else raw for raw in raw_lines]
    if lines and lines[0].startswith("﻿"):
        lines[0] = lines[0][1:]
        offsets[0] += 1
    n = len(lines)

    blocks = []
    pending_sign_offs = []  # indices into blocks of sign-off candidates, settled at the end
    seen_prose = False

    in_comment = False
    fence = None  # (char, length, container_indent)
    para = _Unit()
    item = None  # {"unit": _Unit, "indent": content indent}
    container = None  # content indent of the list item the following lines may continue
    after_blank = True
    previous_was_label_line = False

    def emit(block, pieces):
        nonlocal seen_prose
        block["_source"] = source
        block["line_start"] = pieces[0][0] + 1
        block["line_end"] = pieces[-1][0] + 1
        blocks.append(block)
        if block["kind"] in ("paragraph", "list_item") and not _is_header_line(block):
            seen_prose = True
        return block

    def flush_para():
        nonlocal para
        if not para:
            return
        pieces = para.pieces
        para = _Unit()
        body, positions = _assemble(pieces, offsets)
        if not body:
            return
        if not seen_prose and len(pieces) == 1 and _is_salutation(body):
            emit({"kind": "label", "text": "", "_pos": []}, pieces)
            return
        block = {"kind": "paragraph", "text": body, "_pos": positions}
        if _is_sign_off(pieces):
            block["_sign_off"] = True
        label, body_start = _split_label(body)
        if label is not None and body_start == len(body):
            # A bold span alone: a label line. It stays prose, so no sentence is ever erased, and it
            # opens a topic like a heading does.
            block["label"] = label
            block["body_start"] = body_start
            block["label_line"] = True
        elif label is not None:
            block["label"] = label
            block["body_start"] = body_start
        emit(block, pieces)
        if block.get("_sign_off"):
            pending_sign_offs.append(len(blocks) - 1)

    def flush_item():
        nonlocal item
        if item is None:
            return
        pieces = item["unit"].pieces
        item = None
        body, positions = _assemble(pieces, offsets)
        if not body:
            return
        block = {"kind": "list_item", "text": body, "_pos": positions}
        label, body_start = _split_label(body)
        if label is not None and body_start < len(body):
            block["label"] = label
            block["body_start"] = body_start
        emit(block, pieces)

    def flush_all():
        flush_para()
        flush_item()

    def start_item(index, vis, cols, content_col):
        """Open a list item. Returns True when the item's first line opens a fence instead."""
        nonlocal item, container, fence, in_comment
        flush_all()
        indent = len(vis[:content_col].expandtabs(4))
        container = indent
        opener = _fence_opener(vis[content_col:])
        if opener is not None:
            fence = (opener[0], opener[1], indent)
            in_comment = False
            return True
        box = _TASK_BOX_RE.match(vis[content_col:])
        start = content_col + (box.end() if box else 0)
        unit = _Unit()
        unit.add(index, vis, cols, start)
        item = {"unit": unit, "indent": indent}
        return False

    i = _front_matter_end(lines)
    while i < n:
        index = i
        raw = lines[i]
        i += 1

        if fence is not None:
            char, length, fence_indent = fence
            if fence_indent and raw.strip() and _indent(raw) < fence_indent:
                # A line outside the list item ends the item, and with it a fence it never closed.
                fence = None
                container = None
                after_blank = True
                i -= 1
                continue
            if _fence_closes(raw, char, length, fence_indent):
                fence = None
            continue

        # Indented code is recognized on the raw line, before comment spans are read, so a literal
        # `<!--` in code cannot open a comment that swallows the prose after it. Code is four columns
        # past the enclosing list item's content, or past the margin outside any item.
        if not in_comment and after_blank and not para and raw.strip():
            raw_indent = _indent(raw)
            base = container if container is not None and raw_indent >= container else 0
            if raw_indent - base >= 4:
                if container is not None:
                    flush_item()  # code inside the item, or code that ends it
                    if not base:
                        container = None
                continue

        vis, cols, in_comment = _visible(raw, in_comment)
        if not vis.strip():
            # A blank line, or a line holding only a comment, separates blocks.
            flush_para()
            after_blank = True
            continue

        indent = _indent(vis)
        stripped_vis = vis.lstrip(" \t")
        lead_chars = len(vis) - len(stripped_vis)

        # Inside a list item's container: a fence, indented code, a nested item or a continuation.
        if container is not None and not para:
            relative = indent - container
            in_container = relative >= 0
            if in_container:
                opener = _fence_opener(stripped_vis) if relative <= 3 else None
                if opener is not None:
                    flush_item()
                    fence = (opener[0], opener[1], container)
                    in_comment = False  # a comment opener in an info string is literal
                    after_blank = True
                    continue
                if after_blank and relative >= 4:
                    flush_item()  # indented code inside the item
                    continue
            bullet = None if _THEMATIC_BREAK_RE.match(vis) else _BULLET_RE.match(stripped_vis)
            if bullet and stripped_vis[bullet.end():].strip() and (in_container or indent <= 3):
                after_blank = start_item(index, vis, cols, lead_chars + bullet.end())
                continue
            if in_container and (after_blank or item is not None):
                if item is None:
                    # The item continues after a dropped fence or code block, as a new unit.
                    item = {"unit": _Unit(), "indent": container}
                item["unit"].add(index, vis, cols, 0)
                after_blank = False
                continue
            if after_blank:
                flush_item()
                container = None

        # A fence opener (a backtick info string may not hold a backtick).
        opener = _fence_opener(vis)
        if opener is not None:
            flush_all()
            container = None
            fence = (opener[0], opener[1], 0)
            in_comment = False  # a comment opener in an info string is literal
            after_blank = True
            continue

        # Indented code after a blank line.
        if after_blank and not para and indent >= 4:
            continue

        # A setext underline under a paragraph, before any rule or bullet reading of the same line.
        if para and _SETEXT_RE.match(vis):
            pieces = para.pieces
            para = _Unit()
            heading_text, positions = _assemble(pieces, offsets)
            level = 1 if vis.strip().startswith("=") else 2
            block = {"kind": "heading", "level": level, "text": heading_text, "_pos": positions}
            emit(block, pieces)
            block["line_end"] = index + 1
            after_blank = True
            continue

        if _THEMATIC_BREAK_RE.match(vis):
            flush_all()
            container = None
            after_blank = True
            continue

        heading_match = _ATX_HEADING_RE.match(vis)
        if heading_match:
            flush_all()
            container = None
            unit = _Unit()
            unit.add(index, vis, cols, heading_match.start(2))
            heading_text, positions = _assemble(unit.pieces, offsets)
            emit({"kind": "heading", "level": len(heading_match.group(1)), "text": heading_text,
                  "_pos": positions}, unit.pieces)
            after_blank = True  # a heading closes its block, so an indented line after it is code
            continue

        # Link reference definitions cannot interrupt a paragraph.
        link_def = _LINK_DEF_RE.match(vis) if not para else None
        if link_def:
            flush_item()
            container = None
            if link_def.group("title") is None and i < n and _LINK_TITLE_LINE_RE.match(lines[i]):
                i += 1
            after_blank = False
            continue

        # A table: a header row over a delimiter row with the same number of cells.
        if i < n and _is_table_start(vis, lines[i]):
            flush_all()
            container = None
            i += 1
            while i < n and lines[i].strip() and not _interrupts_table(lines[i]):
                i += 1
            after_blank = True
            continue

        bullet = _BULLET_RE.match(stripped_vis) if indent <= 3 else None
        if bullet and stripped_vis[bullet.end():].strip():
            marker = bullet.group(1)
            interrupts = not para or not marker[0].isdigit() or marker.rstrip(".)") == "1"
            if interrupts:
                after_blank = start_item(index, vis, cols, lead_chars + bullet.end())
                continue

        if item is not None and not para:
            # Lazy continuation of the current list item.
            item["unit"].add(index, vis, cols, 0)
            after_blank = False
            continue

        if after_blank:
            container = None
        para.add(index, vis, cols, 0)
        after_blank = False

    flush_all()

    # A sign-off is dropped only in closing position: nothing but sign-offs and name lines after it.
    drop = set()
    for position_ in reversed(range(len(blocks))):
        block = blocks[position_]
        if block["kind"] == "heading":
            break
        if block.get("_sign_off"):
            drop.add(position_)
            continue
        if block["kind"] == "paragraph" and _NAME_LINE_RE.match(block["text"]) and position_ - 1 >= 0 \
                and (blocks[position_ - 1].get("_sign_off") or position_ - 1 in drop):
            drop.add(position_)
            continue
        if block["kind"] in ("paragraph", "list_item"):
            break
    kept = [b for k, b in enumerate(blocks) if k not in drop]
    for block in kept:
        block.pop("_sign_off", None)

    # Mark each label line's successor as an opener.
    for k, block in enumerate(kept[:-1]):
        if block["kind"] == "label" or block.get("label_line"):
            kept[k + 1]["_after_label"] = True

    _anchor(kept, source)
    return kept


def prose_text(blocks):
    """Every readable block's text joined by one space: headings, paragraphs and list items. A label
    block carries no prose and is skipped."""
    return " ".join(b["text"] for b in blocks if b["kind"] != "label" and b["text"])


def opens_after_label(block):
    """True when the block directly follows a label line (a salutation, or a bold line standing alone)."""
    return bool(block.get("_after_label"))


# ---------------------------------------------------------------------------
# Quotes
# ---------------------------------------------------------------------------


def quote(block, start, end):
    """The source text behind block["text"][start:end], line breaks and their indentation written as
    one space. See the module docstring."""
    positions = [p for p in block.get("_pos", [])[start:end] if p >= 0]
    if not positions:
        return block["text"][start:end].strip()
    raw = block["_source"][positions[0]:positions[-1] + 1]
    return _LINE_BREAK_RUN_RE.sub(" ", raw).strip()


def quote_fragment(block, fragment, start=0):
    """`quote` for the first occurrence of `fragment` in block["text"] at or after `start`."""
    at = block["text"].find(fragment, start)
    if at < 0:
        return fragment
    return quote(block, at, at + len(fragment))


def quote_words(block, count, start=0):
    """The first `count` words of block["text"][start:] as a source quote, with "..." when more follow."""
    words = list(re.finditer(r"\S+", block["text"][start:]))
    if not words:
        return ""
    last = words[min(count, len(words)) - 1]
    snippet = quote(block, start + words[0].start(), start + last.end())
    return snippet + ("..." if len(words) > count else "")


# ---------------------------------------------------------------------------
# Locations: a copy of bench's normative block rule (bench/metrics/markdown_blocks.py)
# ---------------------------------------------------------------------------

_B_FENCE = re.compile(r"^ {0,3}(```|~~~)")
_B_FENCE_RUN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_B_INDENTED_CODE = re.compile(r"^(?: {4}|\t)")
_B_ATX_HEADING = re.compile(r"^(#{1,6})(?:\s+(.*?)\s*#*\s*)?$")
_B_LIST = re.compile(r"^(?:[-*+] |[0-9]+[.)] )")
_B_BLOCKQUOTE = re.compile(r"^>")
_B_TABLE_ROW = re.compile(r"^\|")
_B_HTML_BLOCK = re.compile(r"^<[A-Za-z!/]")
_B_SETEXT_UNDERLINE = re.compile(r"^(=+|-+)\s*$")
_B_LEADING_SPACES = re.compile(r"^( {0,3})(.*)$", re.S)


def _bench_classify(block_lines):
    first = block_lines[0]
    if _B_INDENTED_CODE.match(first):
        return "other", None, None
    m = _B_LEADING_SPACES.match(first)
    rest = m.group(2) if m else first
    atx = _B_ATX_HEADING.match(rest)
    if atx:
        return "heading", len(atx.group(1)), (atx.group(2) or "").strip()
    if (_B_LIST.match(rest) or _B_BLOCKQUOTE.match(rest) or _B_FENCE.match(first)
            or _B_TABLE_ROW.match(rest) or _B_HTML_BLOCK.match(rest)):
        return "other", None, None
    if len(block_lines) == 2 and block_lines[0].strip() and _B_SETEXT_UNDERLINE.match(block_lines[1]):
        level = 1 if block_lines[1].lstrip().startswith("=") else 2
        return "heading", level, block_lines[0].strip()
    return "paragraph", None, None


def _bench_layout(text):
    """bench's `parse_blocks`, as a list of (kind, line_start, line_end, level, title) with 1-based
    inclusive lines. Kept identical to the original by test_prose.py."""
    raw_lines = text.split("\n")
    n = len(raw_lines)
    out = []
    i = 0
    while i < n:
        if raw_lines[i].strip() == "":
            i += 1
            continue
        start = i
        opener = _B_FENCE_RUN.match(raw_lines[i])
        if opener:
            fence_char, fence_len = opener.group(1)[0], len(opener.group(1))
            j = i + 1
            closed_at = None
            while j < n:
                close = _B_FENCE_RUN.match(raw_lines[j])
                if (close and close.group(1)[0] == fence_char and len(close.group(1)) >= fence_len
                        and raw_lines[j][close.end():].strip(" \t") == ""):
                    closed_at = j
                    break
                j += 1
            end = closed_at if closed_at is not None else n - 1
            i = end + 1
        else:
            j = i
            while j < n and raw_lines[j].strip() != "":
                j += 1
            end = j - 1
            i = j
        kind, level, title = _bench_classify(tuple(raw_lines[start:end + 1]))
        out.append((kind, start + 1, end + 1, level, title))
    return out


def _normalize_heading(text):
    """bench/metrics/text_util.py's normalize_heading."""
    t = unicodedata.normalize("NFC", text).casefold()
    t = re.sub(r"\s+", " ", t).strip()
    return t.rstrip(".,:;!?")


def _anchor(blocks, source):
    """Set each block's `section`, `section_resolves` and `paragraph` from bench's block rule."""
    layout = _bench_layout(source)
    titles = [_normalize_heading(title or "") for kind, _, _, _, title in layout if kind == "heading"]
    counts = {}
    for title in titles:
        counts[title] = counts.get(title, 0) + 1

    # Per bench block: (section title, resolves, paragraph number) where the number is relative to the
    # section when the scorer can find the section, else a whole-file count.
    info = []
    section = None
    resolves = False
    relative = 0
    absolute = 0
    for kind, line_start, line_end, level, title in layout:
        if kind == "heading":
            section = title or ""
            norm = _normalize_heading(section)
            resolves = len(norm) >= 4 and counts.get(norm, 0) == 1
            relative = 0
            info.append((line_start, line_end, section, resolves, None))
            continue
        number = None
        if kind == "paragraph":
            relative += 1
            absolute += 1
            number = relative if resolves else absolute
        info.append((line_start, line_end, section, resolves, number))

    for block in blocks:
        line = block["line_start"]
        found = None
        for entry in info:
            if entry[0] <= line <= entry[1]:
                found = entry
                break
        if found is None:
            # A block the scorer cannot see (it starts on a line bench reads as blank): name the
            # nearest section before it.
            earlier = [e for e in info if e[1] < line]
            found = earlier[-1] if earlier else (0, 0, None, False, None)
            found = (found[0], found[1], found[2], found[3], None)
        _, _, section_title, section_resolves, number = found
        block["section"] = section_title
        block["section_resolves"] = section_resolves
        block["paragraph"] = number
