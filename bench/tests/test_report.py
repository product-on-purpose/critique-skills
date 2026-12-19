"""Tests for bench/report.py: the results-table generator and its
--check drift mode (S-03 AC-6)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bench.report import (
    END_MARKER,
    START_MARKER,
    main,
    render_baseline_comparison_location,
    render_block,
    render_criterion_table,
    render_entries_table,
    splice,
)


def _metric(value, numerator=0, denominator=0) -> dict:
    return {"value": value, "numerator": numerator, "denominator": denominator}


def _consistency(value, artifacts_with_pairs=0, total_pairs=0) -> dict:
    return {"value": value, "artifacts_with_pairs": artifacts_with_pairs, "total_pairs": total_pairs}


def _entry(skill: str, **overrides) -> dict:
    base = {
        "skill": skill,
        "skill_version": "1.0.0",
        "model": "claude-sonnet-4-5-20250929",
        "domain": "toy",
        "artifact_type": "markdown-prose",
        "artifacts_scored": 3,
        "unresolvable_claims": 0,
        "recall": _metric(0.667, 2, 3),
        "precision": _metric(1.0, 2, 2),
        "recall_location": _metric(0.667, 2, 3),
        "precision_location": _metric(1.0, 2, 2),
        "clean_fp_rate": _metric(0.0, 0, 1),
        "consistency": _consistency(0.8, 2, 4),
        "consistency_exact": _consistency(0.6, 2, 4),
    }
    base.update(overrides)
    return base


def test_render_entries_table_empty_says_so() -> None:
    assert render_entries_table([]) == "_No run set has been scored yet._"


def test_render_entries_table_formats_values_to_three_decimals() -> None:
    table = render_entries_table([_entry("critique-toy")])
    assert "critique-toy" in table
    assert "0.667" in table
    assert "1.000" in table


def test_render_entries_table_null_metric_renders_as_na() -> None:
    table = render_entries_table([_entry("critique-toy", recall=_metric(None, 0, 0))])
    assert "n/a" in table


def test_render_entries_table_header_names_the_k() -> None:
    """The artifact-count column is artifact-*runs* at k=5 (a 4-artifact
    domain shows 20), not a count of distinct artifacts; the header must
    say so rather than read as a plain artifact count."""
    table = render_entries_table([_entry("critique-toy")])
    assert "Artifact-runs (k=5)" in table
    assert "| Artifacts |" not in table


def test_criterion_table_has_no_baseline_or_verdict_columns() -> None:
    """The criterion-level cut is not a baseline comparison: baseline
    recall and precision are structurally 0.000 in every row by
    construction (`baseline-generic` carries a criterion no manifest
    plants a defect under), so a baseline column or a verdict built on
    it would be vacuous. Neither is rendered; only the skill's own
    recall and precision are, because those are measured."""
    entries = [
        _entry("critique-toy", recall=_metric(0.8, 4, 5), precision=_metric(0.9, 9, 10)),
        _entry("baseline-generic", recall=_metric(0.0, 0, 5), precision=_metric(0.0, 0, 3)),
    ]
    table = render_criterion_table(entries)
    assert "critique-toy" in table
    assert "0.800" in table and "0.900" in table
    assert "baseline-generic" not in table
    assert "Verdict" not in table
    assert "beats baseline" not in table
    header = table.splitlines()[0]
    assert header == "| Skill | Version | Domain | Model | Run set | Recall | Precision |"


# E63: two run sets may measure the same (skill, skill_version, model, domain), because the frozen
# baseline is re-run inside every dispatch. Cells are keyed on run_set too, and a skill entry is
# compared against the baseline from its own run set.


def _located(skill: str, run_set: str, recall: float, precision: float, **over) -> dict:
    return _entry(
        skill,
        run_set=run_set,
        recall_location=_metric(recall, int(recall * 10), 10),
        precision_location=_metric(precision, int(precision * 10), 10),
        **over,
    )


def test_two_run_sets_keep_both_baselines_and_pair_each_skill_with_its_own() -> None:
    entries = [
        _located("baseline-generic", "p3-2026-07-31", 0.3, 0.3),
        _located("baseline-generic", "bench-2026-10-28", 0.9, 0.9),
        _located("critique-toy", "p3-2026-07-31", 0.5, 0.5, skill_version="0.1.0"),
        _located("critique-toy", "bench-2026-10-28", 0.5, 0.5, skill_version="0.1.1"),
    ]
    rows = [line for line in render_baseline_comparison_location(entries).splitlines() if "critique-toy" in line]
    old = next(r for r in rows if "| 0.1.0 |" in r)
    new = next(r for r in rows if "| 0.1.1 |" in r)
    # The p3 skill is compared with the p3 baseline (0.300) and beats it; the new one with the new
    # baseline (0.900) and does not. Keyed without run_set, both would read whichever loaded last.
    assert "| p3-2026-07-31 |" in old and "0.300" in old and "beats baseline" in old
    assert "| bench-2026-10-28 |" in new and "0.900" in new and "below baseline" in new
    assert render_entries_table(entries).count("baseline-generic") == 2


def test_a_run_set_without_a_baseline_borrows_the_latest_one_measured_on_or_before_its_date() -> None:
    """cal1 re-measured one skill the day after p3 and ran no baseline; its published verdict was read
    against p3's. A baseline measured later (bench-2026-10-28) must not replace that."""
    entries = [
        _located("baseline-generic", "p3-2026-07-31", 0.3, 0.3),
        _located("baseline-generic", "bench-2026-10-28", 0.9, 0.9),
        _located("critique-toy", "cal1-2026-08-01", 0.5, 0.5, skill_version="0.1.1"),
    ]
    row = next(line for line in render_baseline_comparison_location(entries).splitlines() if "critique-toy" in line)
    assert "cal1-2026-08-01 (baseline from p3-2026-07-31)" in row
    assert "0.300" in row and "0.900" not in row


def test_a_duplicate_run_set_identity_is_refused() -> None:
    entries = [_located("critique-toy", "rs-2026-01-01", 0.5, 0.5), _located("critique-toy", "rs-2026-01-01", 0.6, 0.6)]
    with pytest.raises(ValueError, match="must be unique"):
        render_entries_table(entries) and render_baseline_comparison_location(entries)


def test_criterion_table_absent_says_so() -> None:
    entries = [_entry("baseline-generic")]
    assert render_criterion_table(entries) == "_No rubric-operationalization figures available yet._"


def test_baseline_comparison_location_reads_location_fields_not_criterion_fields() -> None:
    """Criterion-level and location-level must read independent columns:
    a skill can beat the baseline criterion-level while losing to it
    location-level, which is exactly the accessibility-domain finding
    this table exists to surface (bench/results/README.md, "Baseline
    comparison")."""
    entries = [
        _entry(
            "critique-weak",
            recall=_metric(0.2, 2, 10),  # beats baseline criterion-level
            recall_location=_metric(0.3, 3, 10),  # but loses location-level
            precision_location=_metric(0.4, 3, 8),
        ),
        _entry(
            "baseline-generic",
            recall=_metric(0.0, 0, 10),
            recall_location=_metric(0.5, 5, 10),
            precision_location=_metric(0.6, 5, 9),
        ),
    ]
    criterion_table = render_criterion_table(entries)
    location_table = render_baseline_comparison_location(entries)

    assert "0.200" in criterion_table  # criterion-level recall is shown, unlike baseline's 0.000
    assert "below baseline" in location_table  # 0.3 < 0.5, location-level
    assert "0.300" in location_table and "0.500" in location_table
    assert "0.400" in location_table and "0.600" in location_table


def test_baseline_comparison_location_absent_says_so() -> None:
    entries = [_entry("critique-toy")]
    assert render_baseline_comparison_location(entries) == "_No baseline comparison available yet._"


def test_baseline_comparison_location_ties_verdict() -> None:
    entries = [
        _entry("critique-toy", recall_location=_metric(0.5, 5, 10), precision_location=_metric(0.9, 9, 10)),
        _entry("baseline-generic", recall_location=_metric(0.5, 5, 10), precision_location=_metric(0.5, 5, 10)),
    ]
    table = render_baseline_comparison_location(entries)
    assert "ties baseline" in table


def test_baseline_comparison_location_wins_recall_loses_precision_is_not_a_pass() -> None:
    """A tier that wins recall but loses precision does not dominate the
    baseline and must not read "beats baseline": this is the exact
    critique-usability/sonnet shape (recall 0.857 against 0.829, precision
    0.169 against 0.181; bench/results/README.md, "Core skills, S-05
    AC-6")."""
    entries = [
        _entry(
            "critique-usability",
            skill_version="0.1.0",
            domain="usability",
            model="claude-sonnet-5",
            recall_location=_metric(0.857),
            precision_location=_metric(0.169),
        ),
        _entry(
            "baseline-generic",
            domain="usability",
            model="claude-sonnet-5",
            recall_location=_metric(0.829),
            precision_location=_metric(0.181),
        ),
    ]
    table = render_baseline_comparison_location(entries)
    assert "no pass on this tier" in table
    assert "beats baseline" not in table


def test_baseline_comparison_location_mixed_loss_annotates_qualifying_sibling_tier() -> None:
    """A skill that fails dominance on one tier but passes on the other
    ships on the strength of the passing tier; the failing row is
    annotated with which tier qualifies it, so a reader does not need to
    cross-reference the whole table to see whether "no pass on this
    tier" means the skill held or not."""
    entries = [
        _entry(
            "critique-usability",
            skill_version="0.1.0",
            domain="usability",
            model="claude-haiku-4-5-20251001",
            recall_location=_metric(0.8),
            precision_location=_metric(0.231),
        ),
        _entry(
            "baseline-generic",
            domain="usability",
            model="claude-haiku-4-5-20251001",
            recall_location=_metric(0.0),
            precision_location=_metric(0.0),
        ),
        _entry(
            "critique-usability",
            skill_version="0.1.0",
            domain="usability",
            model="claude-sonnet-5",
            recall_location=_metric(0.857),
            precision_location=_metric(0.169),
        ),
        _entry(
            "baseline-generic",
            domain="usability",
            model="claude-sonnet-5",
            recall_location=_metric(0.829),
            precision_location=_metric(0.181),
        ),
    ]
    table = render_baseline_comparison_location(entries)
    assert "no pass on this tier (qualifies via haiku)" in table


def test_baseline_comparison_location_mixed_loss_with_no_qualifying_sibling_stays_unannotated() -> None:
    """A mixed-result tier with no passing sibling (only one tier
    measured, or both fail) gets the plain "no pass on this tier" text,
    not a fabricated qualification."""
    entries = [
        _entry(
            "critique-lonely",
            recall_location=_metric(0.6),
            precision_location=_metric(0.2),
        ),
        _entry(
            "baseline-generic",
            recall_location=_metric(0.5),
            precision_location=_metric(0.3),
        ),
    ]
    table = render_baseline_comparison_location(entries)
    assert "no pass on this tier" in table
    assert "qualifies via" not in table


def test_render_block_empty_entries_is_a_short_placeholder() -> None:
    results = {"run_set": "none", "generated_at": "1970-01-01T00:00:00Z", "entries": []}
    block = render_block(results)
    assert block.startswith(START_MARKER)
    assert block.endswith(END_MARKER)
    assert "No run set has been scored yet" in block
    assert "1970-01-01" not in block


def test_render_block_contains_markers() -> None:
    results = {"run_set": "rs-1", "generated_at": "2026-07-31T00:00:00Z", "entries": [_entry("critique-toy")]}
    block = render_block(results)
    assert block.startswith(START_MARKER)
    assert block.endswith(END_MARKER)
    assert "rs-1" in block


def test_render_block_leads_with_the_fair_location_level_table() -> None:
    """The front page must lead with the fair comparison: the
    location-level table's own header has to appear before the
    criterion-level table's header, and before the per-run entries
    table, in the rendered block."""
    entries = [
        _entry("critique-toy", recall=_metric(0.8, 4, 5)),
        _entry("baseline-generic", recall=_metric(0.0, 0, 5)),
    ]
    results = {"run_set": "rs-1", "generated_at": "2026-07-31T00:00:00Z", "entries": entries}
    block = render_block(results)

    location_pos = block.index("Skill recall (location)")
    entries_pos = block.index("Artifact-runs (k=5)")
    criterion_pos = block.index("Rubric operationalization (criterion-level)")

    assert location_pos < entries_pos < criterion_pos


def test_splice_replaces_only_the_marked_region() -> None:
    target = f"# Title\n\nBefore text.\n\n{START_MARKER}\nold content\n{END_MARKER}\n\nAfter text.\n"
    new_text = splice(target, f"{START_MARKER}\nnew content\n{END_MARKER}")
    assert "Before text." in new_text
    assert "After text." in new_text
    assert "old content" not in new_text
    assert "new content" in new_text


def test_splice_without_markers_raises() -> None:
    with pytest.raises(ValueError):
        splice("no markers here", f"{START_MARKER}\nx\n{END_MARKER}")


def test_cli_check_reports_no_drift_after_update(tmp_path: Path) -> None:
    results = {
        "results_version": "1.0.0",
        "run_set": "rs-1",
        "generated_at": "2026-07-31T00:00:00Z",
        "entries": [_entry("critique-toy")],
    }
    results_path = tmp_path / "results.json"
    results_path.write_text(json.dumps(results), encoding="utf-8")

    target_path = tmp_path / "README.md"
    target_path.write_text(f"# Bench\n\n{START_MARKER}\nplaceholder\n{END_MARKER}\n", encoding="utf-8")

    exit_code = main(["table", "--results", str(results_path), "--target", str(target_path)])
    assert exit_code == 0
    assert "critique-toy" in target_path.read_text(encoding="utf-8")

    check_code = main(["table", "--results", str(results_path), "--target", str(target_path), "--check"])
    assert check_code == 0


def test_cli_check_detects_drift_before_update(tmp_path: Path) -> None:
    results = {
        "results_version": "1.0.0",
        "run_set": "rs-1",
        "generated_at": "2026-07-31T00:00:00Z",
        "entries": [_entry("critique-toy")],
    }
    results_path = tmp_path / "results.json"
    results_path.write_text(json.dumps(results), encoding="utf-8")

    target_path = tmp_path / "README.md"
    target_path.write_text(f"# Bench\n\n{START_MARKER}\nplaceholder\n{END_MARKER}\n", encoding="utf-8")

    check_code = main(["table", "--results", str(results_path), "--target", str(target_path), "--check"])
    assert check_code == 1
    # --check must not have written anything.
    assert "placeholder" in target_path.read_text(encoding="utf-8")


# --- the front-door scoreboard (W8) ------------------------------------------


def _scoreboard_results() -> dict:
    """Two skills across two tiers plus the baseline, with one skill carrying a
    superseded version that must not reach the scoreboard."""

    def cell(recall: float, precision: float) -> dict:
        return {"value": recall, "numerator": 1, "denominator": 1}, {
            "value": precision,
            "numerator": 1,
            "denominator": 1,
        }

    entries = []
    for model, base_r, base_p in (("claude-haiku-4-5-20251001", 0.30, 0.20), ("claude-sonnet-5", 0.40, 0.25)):
        r, p = cell(base_r, base_p)
        entries.append(
            {
                "skill": "baseline-generic",
                "skill_version": "1.0.0",
                "model": model,
                "domain": "clarity",
                "artifact_type": "markdown-prose",
                "recall_location": r,
                "precision_location": p,
            }
        )
        for version, sr, sp in (("0.1.0", 0.10, 0.10), ("0.1.1", 0.90, 0.80)):
            r, p = cell(sr, sp)
            entries.append(
                {
                    "skill": "critique-shipped",
                    "skill_version": version,
                    "model": model,
                    "domain": "clarity",
                    "artifact_type": "markdown-prose",
                    "recall_location": r,
                    "precision_location": p,
                }
            )
    return {"entries": entries, "run_set": "fixture"}


def test_scoreboard_shows_only_the_shipped_version() -> None:
    """A scoreboard row for a superseded version would describe software nobody
    can install. The full grid keeps both versions; this cut does not."""
    from bench.report import render_scoreboard

    rendered = render_scoreboard(_scoreboard_results()["entries"], {"critique-shipped": "0.1.1"})
    assert "`critique-shipped` 0.1.1" in rendered
    assert "0.1.0" not in rendered
    assert "baseline-generic" not in rendered


def test_scoreboard_labels_a_carried_version_with_its_measured_one() -> None:
    """ADR 0044: a version that carries 0.1.1's figures shows them, and says so in its row."""
    from bench.report import render_scoreboard

    entries = _scoreboard_results()["entries"]
    carried = [{"skill": "critique-shipped", "version": "0.1.2", "measured_version": "0.1.1"}]
    rendered = render_scoreboard(entries, {"critique-shipped": "0.1.2"}, carried)
    assert rendered == render_scoreboard(entries, {"critique-shipped": "0.1.1"}).replace(
        "`critique-shipped` 0.1.1", "`critique-shipped` 0.1.2 (measured on 0.1.1)"
    )
    assert "No shipped skill" in render_scoreboard(entries, {"critique-shipped": "0.1.2"})


def test_scoreboard_names_a_carry_by_exception() -> None:
    """ADR 0044: a carry the maintainer accepted despite a change to what the model is given says so."""
    from bench.report import render_scoreboard

    carried = [
        {"skill": "critique-shipped", "version": "0.1.2", "measured_version": "0.1.1", "exception": "SKILL.md changed."}
    ]
    rendered = render_scoreboard(_scoreboard_results()["entries"], {"critique-shipped": "0.1.2"}, carried)
    assert "`critique-shipped` 0.1.2 (measured on 0.1.1, carried by exception)" in rendered


def test_scoreboard_verdict_reuses_the_dominance_rule() -> None:
    """The scoreboard and the full grid must not disagree about whether a skill
    passed a tier, so the verdict column is computed by _dominance_verdict."""
    from bench.report import render_scoreboard

    rendered = render_scoreboard(_scoreboard_results()["entries"], {"critique-shipped": "0.1.1"})
    assert "beats on both tiers" in rendered


def test_scoreboard_names_a_tier_it_did_not_pass() -> None:
    """A scoreboard that collapsed a mixed result into a clean one would be the
    flattering summary this library exists not to publish."""
    from bench.report import render_scoreboard

    results = _scoreboard_results()
    # Make the sonnet cell win recall and lose precision: a mixed non-pass.
    for entry in results["entries"]:
        if entry["skill"] == "critique-shipped" and entry["skill_version"] == "0.1.1" and "sonnet" in entry["model"]:
            entry["recall_location"]["value"] = 0.50
            entry["precision_location"]["value"] = 0.10

    rendered = render_scoreboard(results["entries"], {"critique-shipped": "0.1.1"})
    assert "no pass on sonnet" in rendered


def test_scoreboard_block_round_trips_through_its_markers(tmp_path) -> None:
    from bench.report import main

    target = tmp_path / "README.md"
    target.write_text(
        "before\n<!-- bench-scoreboard:start -->\nstale\n<!-- bench-scoreboard:end -->\nafter\n",
        encoding="utf-8",
    )
    results_path = tmp_path / "results.json"
    results_path.write_text(json.dumps(_scoreboard_results()), encoding="utf-8")
    library_path = tmp_path / "library.json"
    library_path.write_text(
        json.dumps(
            {"components": {"skills": [{"name": "critique-shipped", "version": "0.1.1", "status": "active"}]}}
        ),
        encoding="utf-8",
    )

    argv = [
        "scoreboard",
        "--results",
        str(results_path),
        "--target",
        str(target),
        "--library",
        str(library_path),
    ]
    assert main(argv) == 0
    text = target.read_text(encoding="utf-8")
    assert text.startswith("before\n") and text.endswith("after\n"), "content outside the markers is untouched"
    assert "stale" not in text
    assert main([*argv, "--check"]) == 0

    target.write_text(text.replace("0.900", "0.999"), encoding="utf-8")
    assert main([*argv, "--check"]) == 1, "drift must fail"


def test_scoreboard_ignores_a_skill_library_json_does_not_ship() -> None:
    """library.json is the source of truth for what ships, not the results file:
    three generators read it so they cannot disagree."""
    from bench.report import render_scoreboard

    rendered = render_scoreboard(_scoreboard_results()["entries"], {})
    assert rendered == "_No shipped skill has been measured yet._"


# --- the per-lane table (results version 1.2.0's judged and scripted entries) ---


def _lane_entries(skill: str, **per_lane: dict) -> list[dict]:
    """One entry per lane for a single cell, overall included, with any lane's
    fields overridden by the keyword of the same name."""
    return [_entry(skill, lane=lane, run_set="rs-1", **per_lane.get(lane, {})) for lane in ("overall", "judged", "scripted")]


def test_lanes_table_reads_each_lane_from_its_own_entry() -> None:
    from bench.report import render_lanes_table

    entries = _lane_entries(
        "critique-toy",
        judged={"recall": _metric(0.130), "precision": _metric(0.110), "consistency": _consistency(0.150)},
        scripted={"recall": _metric(0.580), "precision": _metric(0.853), "consistency": _consistency(0.768)},
    )
    rendered = render_lanes_table(entries)
    row = next(line for line in rendered.splitlines() if line.startswith("| critique-toy"))
    # The fixture entries predate results_version 1.3.0, so severity agreement reads n/a.
    assert row.endswith("| rs-1 | 0.130 | 0.110 | 0.150 | n/a | 0.580 | 0.853 | 0.768 | n/a |")


def test_lanes_table_omits_the_baseline() -> None:
    """The baseline has no scripted lane, so its judged entry is its overall row
    repeated, which the full per-run table already carries."""
    from bench.report import render_lanes_table

    rendered = render_lanes_table([*_lane_entries("critique-toy"), *_lane_entries("baseline-generic")])
    assert "critique-toy" in rendered
    assert "baseline-generic" not in rendered


def test_lanes_table_marks_a_missing_lane_rather_than_dropping_the_row() -> None:
    from bench.report import render_lanes_table

    entries = [e for e in _lane_entries("critique-toy") if e["lane"] != "scripted"]
    row = next(line for line in render_lanes_table(entries).splitlines() if line.startswith("| critique-toy"))
    assert row.endswith("| n/a | n/a | n/a |")


def test_lanes_table_says_so_for_a_file_with_no_lane_dimension() -> None:
    """A results.json written before 1.2.0 carries no lane field at all."""
    from bench.report import render_lanes_table

    assert render_lanes_table([_entry("critique-toy")]).startswith("_No per-lane figures")


def test_render_block_carries_the_lanes_table_and_keeps_the_others_overall_only() -> None:
    """The lane split joins the block without leaking into the overall-lane tables:
    one cell must still render one row in the full per-run table."""
    results = {"run_set": "rs-1", "generated_at": "2026-10-14T00:00:00Z", "entries": _lane_entries("critique-toy")}
    block = render_block(results)
    assert "**Per lane (criterion-level).**" in block
    full_table = block.split("**Full per-run figures.**", 1)[1].split("**Rubric operationalization", 1)[0]
    assert sum(1 for line in full_table.splitlines() if line.startswith("| critique-toy")) == 1


# --- the committed generated blocks match the committed results.json ---------
#
# `--check` exists so that no published table is hand-edited (bench/README.md, "Results"), but until
# 2026-10-14 nothing ran it: no CI job and no test invoked `bench.report` against the committed files,
# so a hand edit inside either marker pair, or a results.json change without a regeneration, would
# have passed every check. These two tests are that run, in the unit-python job.

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMITTED_RESULTS = REPO_ROOT / "bench" / "results" / "results.json"


def test_committed_results_tables_have_no_drift() -> None:
    target = REPO_ROOT / "bench" / "README.md"
    assert main(["table", "--results", str(COMMITTED_RESULTS), "--target", str(target), "--check"]) == 0, (
        "bench/README.md does not match results.json; run "
        "`python -m bench.report table --results bench/results/results.json`"
    )


def test_committed_scoreboard_has_no_drift() -> None:
    argv = [
        "scoreboard",
        "--results",
        str(COMMITTED_RESULTS),
        "--target",
        str(REPO_ROOT / "README.md"),
        "--library",
        str(REPO_ROOT / "library.json"),
        "--check",
    ]
    assert main(argv) == 0, "README.md's scoreboard does not match results.json; run `python -m bench.report scoreboard`"
