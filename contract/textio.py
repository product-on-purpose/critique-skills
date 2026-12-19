"""Read contract documents as text, whatever encoding Windows saved them in.

E84 (Windows output encoding) made every shared CLI write UTF-8. This module is the read-side
twin, E88 (read-side encoding). Two Windows defaults broke reading:

- Windows PowerShell 5.1's ``>`` redirect and ``Out-File`` write UTF-16 with a byte-order mark,
  so an envelope or findings file saved that way could not be decoded as UTF-8.
- A pipe into Python on a Windows console decodes stdin with the locale code page, cp1252 on most
  installs, so UTF-8 findings piped into ``merge.py`` arrived garbled: ``café`` became
  ``cafÃ©``, and the quoted evidence no longer quoted the artifact.

A contract document is JSON, and what it carries is its parsed content, so decoding a
byte-order-marked UTF-16 document loses nothing. An artifact is different: its sha256 is taken
over its bytes and the critic reads the file itself, so ``describe_bom`` exists to let an artifact
loader refuse a UTF-16 file by name instead of silently re-encoding it.
"""

from __future__ import annotations

import codecs
import sys
from pathlib import Path

_UTF16_BOMS = (codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)


def describe_bom(raw: bytes) -> str | None:
    """Name the encoding a byte-order mark declares, or None when there is none."""
    if raw.startswith(codecs.BOM_UTF8):
        return "UTF-8 with a byte-order mark"
    if raw.startswith(_UTF16_BOMS):
        return "UTF-16"
    return None


def decode_document(raw: bytes) -> str:
    """Decode a contract document's bytes.

    UTF-8 is the default, with or without a byte-order mark. A UTF-16 byte-order mark selects
    UTF-16. Anything else must be valid UTF-8, or ``UnicodeDecodeError`` is raised; no other
    encoding is guessed, because a wrong guess yields text that parses and quotes the wrong
    characters.
    """
    if raw.startswith(_UTF16_BOMS):
        return raw.decode("utf-16")
    return raw.decode("utf-8-sig")


def read_document_text(path: str | Path) -> str:
    """Read a contract document from disk. Raises OSError or UnicodeDecodeError."""
    return decode_document(Path(path).read_bytes())


def read_stdin_text() -> str:
    """Read all of stdin as a contract document, by bytes rather than through the console code
    page. Falls back to ``sys.stdin.read()`` when stdin has no binary buffer (a test double)."""
    buffer = getattr(sys.stdin, "buffer", None)
    if buffer is None:
        return sys.stdin.read()
    return decode_document(buffer.read())
