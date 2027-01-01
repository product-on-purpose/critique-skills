# what-it-is:   the guard on sample envelopes whose findings all come from a script
# what-it-does: runs each skill's checks.py on the sample's artifact and compares findings and summary
# why:          E80 changed how many findings a run lists, and five samples kept the old lists until
#               2026-12-31, including one that QUICKSTART.md promised to a new user (E128)
# used-by:      python -m pytest (the CI unit-python job)
"""A sample with no judged finding must equal what its skill's script prints."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


def _script_only_samples() -> list[Path]:
    out = []
    for path in sorted((REPO_ROOT / "skills").glob("critique-*/examples/golden-*.json")):
        envelope = json.loads(path.read_text(encoding="utf-8"))["expected_envelope"]
        if all(f["lane"] == "scripted" for f in envelope["findings"]):
            out.append(path)
    return out


def test_samples_are_discoverable() -> None:
    assert len(_script_only_samples()) >= 18


@pytest.mark.parametrize("path", _script_only_samples(), ids=lambda p: f"{p.parents[1].name}-{p.stem}")
def test_sample_matches_a_real_run(path: Path) -> None:
    expected = json.loads(path.read_text(encoding="utf-8"))["expected_envelope"]
    script = path.parents[1] / "scripts" / "checks.py"
    proc = subprocess.run([sys.executable, str(script), expected["run"]["artifact"]],
                          cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8")
    assert proc.returncode in (0, 1, 2), proc.stderr
    live = json.loads(proc.stdout)
    assert (expected["findings"], expected["summary"]) == (live["findings"], live["summary"])
