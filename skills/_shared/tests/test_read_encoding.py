"""E88 (read-side encoding): contract documents saved or piped the Windows way are read correctly.

E84 fixed the write side. Two Windows defaults broke the read side: Windows PowerShell 5.1's `>`
redirect writes UTF-16 with a byte-order mark, and a pipe into Python decodes stdin with the
console code page (cp1252 on most installs). These tests force both on any platform:
`PYTHONIOENCODING=cp1252` makes the child's stdin decode the way a Windows console pipe does.
"""

from __future__ import annotations

import codecs
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from contract.textio import decode_document, describe_bom
from contract.validate import main as validate_main
from contract.validate import validate_document
from skills._shared.artifact import ArtifactError, load_artifact

REPO_ROOT = Path(__file__).resolve().parents[3]
MERGE = REPO_ROOT / "skills" / "_shared" / "merge.py"
QUOTE = "The café → the naïve résumé"


def _judged(evidence: str) -> dict:
    return {
        "criterion": "PLAIN-AUDIENCE",
        "severity": 2,
        "location": "paragraph 1",
        "evidence": evidence,
        "violation": "PLAIN-AUDIENCE was breached.",
        "fix": "Rewrite it.",
        "lane": "judged",
        "confidence": "high",
    }


@pytest.fixture()
def artifact(tmp_path: Path) -> Path:
    path = tmp_path / "sample.md"
    path.write_bytes(f"# Heading\n\n{QUOTE}.\n".encode("utf-8"))
    return path


def _merge(artifact: Path, *extra: str, stdin: bytes | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="cp1252")
    return subprocess.run(
        [sys.executable, str(MERGE), "--skill", "critique-clarity", "--artifact", str(artifact), *extra],
        input=stdin,
        capture_output=True,
        cwd=REPO_ROOT,
        env=env,
    )


def test_decode_document_reads_utf8_utf8_bom_and_utf16_bom() -> None:
    assert decode_document(QUOTE.encode("utf-8")) == QUOTE
    assert decode_document(codecs.BOM_UTF8 + QUOTE.encode("utf-8")) == QUOTE
    assert decode_document(QUOTE.encode("utf-16")) == QUOTE  # Python writes a byte-order mark
    with pytest.raises(UnicodeDecodeError):
        decode_document("café".encode("cp1252"))  # no byte-order mark, not UTF-8


def test_describe_bom_names_utf16() -> None:
    assert describe_bom(QUOTE.encode("utf-16")) == "UTF-16"
    assert describe_bom(QUOTE.encode("utf-8")) is None


def test_merge_keeps_non_ascii_evidence_piped_through_a_cp1252_console(artifact: Path) -> None:
    """The stdin half. Before E88, sys.stdin decoded these UTF-8 bytes as cp1252 and the
    envelope quoted 'cafÃ©' where the artifact says 'café'."""
    payload = json.dumps({"findings": [_judged(QUOTE)]}, ensure_ascii=False).encode("utf-8")

    proc = _merge(artifact, stdin=payload)

    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")
    envelope = json.loads(proc.stdout.decode("utf-8"))
    assert validate_document(envelope).ok
    assert [f["evidence"] for f in envelope["findings"] if f["criterion"] == "PLAIN-AUDIENCE"] == [QUOTE]


def test_merge_reads_a_utf16_findings_file(artifact: Path, tmp_path: Path) -> None:
    findings = tmp_path / "findings.json"
    findings.write_text(json.dumps({"findings": [_judged(QUOTE)]}, ensure_ascii=False), encoding="utf-16")

    proc = _merge(artifact, "--findings", str(findings))

    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")
    envelope = json.loads(proc.stdout.decode("utf-8"))
    assert [f["evidence"] for f in envelope["findings"] if f["criterion"] == "PLAIN-AUDIENCE"] == [QUOTE]


def test_merge_refuses_a_utf16_artifact_by_name(tmp_path: Path) -> None:
    """An artifact is hashed by its bytes and read by the critic itself, so it is refused rather
    than re-encoded, with a message that names the encoding instead of a decode error."""
    artifact = tmp_path / "sample.md"
    artifact.write_text(f"# Heading\n\n{QUOTE}.\n", encoding="utf-16")

    proc = _merge(artifact, stdin=b'{"findings": []}')

    assert proc.returncode == 1
    err = proc.stderr.decode("utf-8", "replace")
    assert "is UTF-16" in err and "save it as UTF-8" in err


def test_load_artifact_refuses_utf16_by_name(tmp_path: Path) -> None:
    artifact = tmp_path / "page.html"
    artifact.write_text("<p>café</p>", encoding="utf-16")

    with pytest.raises(ArtifactError, match="is UTF-16"):
        load_artifact(str(artifact), repo_root=tmp_path)


def test_validator_reads_a_utf16_envelope(tmp_path: Path, capsys) -> None:
    """What Windows PowerShell 5.1 writes for `... > envelope.json`."""
    source = (REPO_ROOT / "examples" / "accessibility" / "envelope.json").read_text(encoding="utf-8")
    path = tmp_path / "envelope.json"
    path.write_text(source, encoding="utf-16")

    code = validate_main([str(path)])

    assert code == 0
    assert "valid" in capsys.readouterr().out
