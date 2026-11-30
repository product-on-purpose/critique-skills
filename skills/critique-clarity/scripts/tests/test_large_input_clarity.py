"""E90 regression: the scripted lane stays near-linear on a large artifact.

what-it-is:   a timing guard for critique-clarity's scripts/checks.py
what-it-does: runs the lane end to end on a 1.5 MB artifact built by
              repeating the skill's own golden examples, and fails if it
              takes longer than the bound below
why:          a CI job on a large generated document should not appear to
              hang. This is a catastrophe guard with a wide margin, not
              the test that tells the E90 fix from the code before it.
              On this input the lane took about 13 s from the command
              line before E90, because the contract validator's
              uniqueItems check compared every pair of findings, and about
              2 s after. A bound tight enough to fail the old code would be
              too close to the new code's time to be stable on a slow CI
              runner, so the bound is 30 s. The discriminating test is
              contract/tests/test_unique_items_linear.py, where 8000
              findings take about 0.03 s against about 59 s for the stock
              keyword.
used-by:      `python -m pytest`
"""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path

_SKILL_DIR = Path(__file__).resolve().parents[2]
_BOUND_SECONDS = 30.0
_TARGET_BYTES = 1_500_000


def _load_checks():
    spec = importlib.util.spec_from_file_location(
        "clarity_checks_large_input", _SKILL_DIR / "scripts" / "checks.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_a_one_and_a_half_megabyte_artifact_finishes_within_the_bound(tmp_path, monkeypatch):
    seed = "".join(
        path.read_text(encoding="utf-8") + "\n\n"
        for path in sorted((_SKILL_DIR / "examples").glob("clarity-golden-*.md"))
    )
    target = tmp_path / "large.md"
    target.write_text((seed * (_TARGET_BYTES // len(seed) + 1))[:_TARGET_BYTES], encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)
    checks = _load_checks()

    out = io.StringIO()
    started = time.perf_counter()
    with redirect_stdout(out):
        code = checks.main([str(target)])
    elapsed = time.perf_counter() - started

    assert code == 0
    assert len(json.loads(out.getvalue())["findings"]) > 1000
    assert elapsed < _BOUND_SECONDS, f"took {elapsed:.1f}s, bound {_BOUND_SECONDS}s"
