"""Tests for skills/_shared/artifact.py."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from skills._shared.artifact import ArtifactError, load_artifact


def test_load_artifact_reads_text_and_hashes_raw_bytes(tmp_path):
    target = tmp_path / "sub" / "doc.md"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"Hello, artifact.\n")

    artifact = load_artifact(str(target), repo_root=tmp_path)

    assert artifact.text == "Hello, artifact.\n"
    assert artifact.sha256 == hashlib.sha256(b"Hello, artifact.\n").hexdigest()


def test_load_artifact_records_a_posix_relative_path(tmp_path):
    target = tmp_path / "sub" / "doc.md"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"content")

    artifact = load_artifact(str(target), repo_root=tmp_path)

    assert artifact.path == "sub/doc.md"
    assert "\\" not in artifact.path


def test_load_artifact_strips_a_bom_from_text_but_hashes_raw_bytes(tmp_path):
    target = tmp_path / "doc.md"
    raw = b"\xef\xbb\xbfHello.\n"
    target.write_bytes(raw)

    artifact = load_artifact(str(target), repo_root=tmp_path)

    assert artifact.text == "Hello.\n"
    assert artifact.sha256 == hashlib.sha256(raw).hexdigest()


def test_load_artifact_missing_file_raises_artifact_error(tmp_path):
    with pytest.raises(ArtifactError):
        load_artifact(str(tmp_path / "does-not-exist.md"), repo_root=tmp_path)


def test_load_artifact_invalid_utf8_raises_artifact_error(tmp_path):
    target = tmp_path / "bad.md"
    target.write_bytes(b"\xff\xfe\x00not utf-8")

    with pytest.raises(ArtifactError):
        load_artifact(str(target), repo_root=tmp_path)


def test_load_artifact_outside_repo_root_raises_artifact_error(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    target = outside / "doc.md"
    target.write_bytes(b"content")
    repo_root = tmp_path / "repo"
    repo_root.mkdir()

    with pytest.raises(ArtifactError):
        load_artifact(str(target), repo_root=repo_root)


def test_load_artifact_relative_path_resolves_against_cwd(tmp_path, monkeypatch):
    target = tmp_path / "doc.md"
    target.write_bytes(b"content")
    monkeypatch.chdir(tmp_path)

    artifact = load_artifact("doc.md", repo_root=tmp_path)

    assert artifact.path == "doc.md"
    assert os.path.isabs(str(artifact.disk_path))


def test_a_file_outside_the_current_folder_is_refused_with_a_command_that_works(tmp_path):
    """E116: the refusal is one of the first errors a new user meets, so what
    it says to add is run here rather than only read."""
    checks = Path(__file__).resolve().parents[2] / "critique-clarity" / "scripts" / "checks.py"
    elsewhere = tmp_path / "my files"
    working = tmp_path / "project"
    elsewhere.mkdir()
    working.mkdir()
    memo = elsewhere / "memo.md"
    memo.write_text("The report was written by the team.\n", encoding="utf-8")

    def run(*extra):
        return subprocess.run(
            [sys.executable, str(checks), str(memo), *extra],
            cwd=working,
            capture_output=True,
            encoding="utf-8",
            timeout=60,
        )

    refused = run()
    assert refused.returncode == 1
    assert "outside the current folder" in refused.stderr
    suggested = re.search(r'--repo-root "([^"]+)"', refused.stderr)
    assert suggested, refused.stderr

    accepted = run("--repo-root", suggested.group(1))
    assert accepted.returncode == 0, accepted.stderr
    assert json.loads(accepted.stdout)["run"]["artifact"] == "memo.md"


def test_a_file_outside_an_explicit_repo_root_names_that_option(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    target = tmp_path / "doc.md"
    target.write_text("text", encoding="utf-8")
    with pytest.raises(ArtifactError, match="outside the --repo-root folder") as refusal:
        load_artifact(str(target), repo_root=root)
    assert "current folder" not in str(refusal.value)
