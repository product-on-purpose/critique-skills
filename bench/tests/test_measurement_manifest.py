"""bench/results/measurement-manifest.json: the one live part is held to the latest measurement (E96).

The manifest is the staging record of the p3-2026-07-31 run set, and most of it stays a dated
record by design: `bench/corpus/_frozen/README.md` and ADR 0023 (v0.1.0 measurement basis) cite it
as what was staged and hashed then, and its date, skill versions and corpus hash describe that run
alone. One field is live. `run_bench.py` reads `models[]` to decide which model ids a run calls,
so a model change that the latest measurement picked up and the manifest did not would make the
next dispatch measure a different model from the one the published figures name.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "bench" / "results" / "measurement-manifest.json"
RESULTS = ROOT / "bench" / "results" / "results.json"
_BENCH_RUN_SET = re.compile(r"^bench-(\d{4}-\d{2}-\d{2})$")


def _newest_bench_run_set(entries: list[dict]) -> str:
    dated = sorted(
        (m.group(1), e["run_set"]) for e in entries if (m := _BENCH_RUN_SET.match(str(e.get("run_set"))))
    )
    assert dated, "results.json holds no bench-<date> run set"
    return dated[-1][1]


def test_the_pinned_models_are_the_ones_the_newest_run_set_measured() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = json.loads(RESULTS.read_text(encoding="utf-8"))["entries"]
    newest = _newest_bench_run_set(entries)
    measured = {e["model"] for e in entries if e["run_set"] == newest}
    pinned = {m["id"] for m in manifest["models"]}
    assert pinned == measured, (
        f"measurement-manifest.json pins {sorted(pinned)}, but {newest}, the newest run set in "
        f"results.json, measured {sorted(measured)}. run_bench.py reads models[] to choose what to "
        "call, so update the pin in the commit that lands the run set."
    )


def test_every_pinned_model_has_a_unique_alias() -> None:
    aliases = [m["alias"] for m in json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]]
    assert len(aliases) == len(set(aliases))
