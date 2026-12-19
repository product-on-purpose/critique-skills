"""bench/estimate.py: the wall-time estimate a paid dispatch's go rests on (E96)."""

from __future__ import annotations

import json
from pathlib import Path

from bench.estimate import Estimate, estimate, format_estimate, load_history
from bench.run_bench import ArtifactRef, GridCell, Tier

ALIASES = {"claude-haiku-x": "haiku", "claude-sonnet-x": "sonnet"}


def _envelope(path: Path, *, skill: str, artifact: str, model: str, timestamp: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    run = {"skill": skill, "artifact": artifact, "model": model, "timestamp": timestamp}
    path.write_text(json.dumps({"run": run, "findings": [], "summary": {}}), encoding="utf-8")
    return path


def _dispatch(results: Path, name: str, stamps: list[tuple[str, str]], *, model: str = "claude-haiku-x") -> Path:
    """A run directory whose envelopes are (condition, timestamp) pairs for clarity-001."""
    run_dir = results / name
    for i, (condition, stamp) in enumerate(stamps):
        skill = "critique-clarity" if condition == "skill" else "baseline-generic"
        _envelope(
            run_dir / condition / f"r{i}.json",
            skill=skill,
            artifact="bench/corpus/clarity/clarity-001.md",
            model=model,
            timestamp=stamp,
        )
    return run_dir


def test_timestamp_gaps_in_a_dispatch_directory_time_the_later_cell(tmp_path: Path) -> None:
    _dispatch(
        tmp_path,
        "runs-dispatch-1",
        [("skill", "2026-10-28T10:00:00Z"), ("baseline", "2026-10-28T10:01:00Z"), ("skill", "2026-10-28T10:04:00Z")],
    )
    history = load_history(tmp_path, aliases=ALIASES)
    got = sorted((s.condition, s.seconds) for s in history.samples)
    assert got == [("baseline", 60.0), ("skill", 180.0)]
    assert {s.skill for s in history.samples} == {"critique-clarity"}
    assert {s.tier for s in history.samples} == {"haiku"}


def test_synthetic_stamps_outside_dispatch_directories_are_not_history(tmp_path: Path) -> None:
    """runs/ and runs-cal1/ were assembled with stamps that say nothing about how long a cell ran."""
    _dispatch(tmp_path, "runs", [("skill", "2026-07-31T00:00:00Z"), ("skill", "2026-07-31T00:45:00Z")])
    assert load_history(tmp_path, aliases=ALIASES).samples == []


def test_a_duration_sidecar_beats_the_timestamp_gap(tmp_path: Path) -> None:
    run_dir = _dispatch(tmp_path, "runs-local", [("skill", "2026-12-18T10:00:00Z")])
    envelope = next(run_dir.rglob("*.json"))
    envelope.with_name(envelope.name + ".duration.txt").write_text("93.5\n", encoding="utf-8")
    samples = load_history(tmp_path, aliases=ALIASES).samples
    assert [(s.condition, s.seconds) for s in samples] == [("skill", 93.5)]


def test_an_excluded_directory_is_left_out(tmp_path: Path) -> None:
    run_dir = _dispatch(tmp_path, "runs-dispatch-1", [("skill", "2026-10-28T10:00:00Z"), ("skill", "2026-10-28T10:02:00Z")])
    assert load_history(tmp_path, aliases=ALIASES, exclude=[run_dir]).samples == []


def test_a_scored_results_file_is_not_an_envelope(tmp_path: Path) -> None:
    run_dir = _dispatch(tmp_path, "runs-dispatch-1", [("skill", "2026-10-28T10:00:00Z"), ("skill", "2026-10-28T10:02:00Z")])
    (run_dir / "results.json").write_text(json.dumps({"entries": []}), encoding="utf-8")
    assert len(load_history(tmp_path, aliases=ALIASES).samples) == 1


def _cell(artifact_id: str, *, domain: str = "clarity", tier: str = "haiku", condition: str = "skill") -> GridCell:
    ref = ArtifactRef(domain=domain, path=f"bench/corpus/{domain}/{artifact_id}.md", sha256="0" * 64, artifact_type="markdown")
    skill = f"critique-{domain}" if condition == "skill" else "baseline-generic"
    return GridCell(
        condition=condition, skill=skill, artifact=ref, tier=Tier(alias=tier, model_id=f"claude-{tier}-x"),
        run_index=1, out_path=Path("x.json"),
    )


def test_a_cell_takes_its_own_median_then_the_tiers_then_none(tmp_path: Path) -> None:
    _dispatch(
        tmp_path,
        "runs-dispatch-1",
        [("skill", "2026-10-28T10:00:00Z"), ("skill", "2026-10-28T10:01:00Z"), ("skill", "2026-10-28T10:04:00Z")],
    )
    history = load_history(tmp_path, aliases=ALIASES)  # clarity haiku skill cells: 60s and 180s
    cells = [
        _cell("clarity-001"),  # own history: median 120s
        _cell("forms-001", domain="forms"),  # no forms history: the haiku skill median, 120s
        _cell("clarity-001", tier="sonnet"),  # no sonnet history at all
    ]
    result = estimate(cells, history)
    assert result.groups == [
        ("critique-clarity", "haiku", 1, 120.0, 1, 0, 0),
        ("critique-forms", "haiku", 1, 120.0, 0, 1, 0),
        ("critique-clarity", "sonnet", 1, 0.0, 0, 0, 1),
    ]
    assert result.without_history == 1


def test_the_printed_estimate_says_what_it_rests_on() -> None:
    result = Estimate(
        groups=[("critique-clarity", "haiku", 60, 5400.0, 50, 10, 0), ("critique-clarity", "sonnet", 60, 12000.0, 60, 0, 0)],
        history_cells=951,
        history_directories=24,
    )
    lines = format_estimate(result)
    assert lines[0].startswith("bench: estimate from 951 timed cell(s) in 24 committed run")
    assert "bench: estimate critique-clarity haiku: 60 cell(s), about 1h30m (50 from this skill's history, 10 from the tier's)" in lines
    assert any("about 4h50m of cells run one after another" in line and "about 3h20m" in line for line in lines)
    assert any("no token or dollar figure" in line for line in lines)


def test_no_history_gives_no_estimate_rather_than_zero() -> None:
    lines = format_estimate(Estimate(groups=[("critique-clarity", "haiku", 2, 0.0, 0, 0, 2)], history_cells=0, history_directories=0))
    assert lines == ["bench: estimate: no timed cell in the committed history, so no estimate (E96)."]
