"""`python -m bench.report {table,scoreboard} --results FILE [--target FILE] [--check]`

Renders a `bench/results/results.schema.json`-valid `results.json` into
the markdown results tables `bench/README.md` publishes, replacing the
content between two marker comments in `--target` (default
`bench/README.md`) and leaving everything else in the file untouched.
`--check` recomputes the tables and compares them against what
`--target` currently holds, exiting 1 on drift without writing anything:
"No number appears in any document in this repository that is not present
in a committed `results.json`, and no table is hand-edited"
(bench/README.md, "Results").

`render_block` and `splice` are the library functions this CLI wraps; a
test (or another script) can call them directly.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Sequence

START_MARKER = "<!-- bench-results:start -->"
END_MARKER = "<!-- bench-results:end -->"


def _fmt_metric(metric_value: dict[str, Any]) -> str:
    value = metric_value["value"]
    return "n/a" if value is None else f"{value:.3f}"


def _fmt_value(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.3f}"


def render_entries_table(entries: list[dict[str, Any]]) -> str:
    if not entries:
        return "_No run set has been scored yet._"
    header = (
        "| Skill | Version | Model | Domain | Run set | Artifact type | Artifact-runs (k=5) | Recall | Precision | "
        "Clean FP rate | Consistency | Consistency (exact) | Unresolvable | Severity agreement |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    )
    rows = [
        "| {skill} | {version} | {model} | {domain} | {run_set} | {artifact_type} | {n} | {recall} | {precision} | "
        "{fp} | {cons} | {cons_exact} | {unresolved} | {severity} |".format(
            skill=e["skill"],
            version=e["skill_version"],
            model=e["model"],
            domain=e["domain"],
            run_set=_run_set(e, "?"),
            artifact_type=e["artifact_type"],
            n=e["artifacts_scored"],
            recall=_fmt_metric(e["recall"]),
            precision=_fmt_metric(e["precision"]),
            fp=_fmt_metric(e["clean_fp_rate"]),
            cons=_fmt_metric(e["consistency"]),
            cons_exact=_fmt_metric(e["consistency_exact"]),
            unresolved=e["unresolvable_claims"],
            # Absent from files written before results_version 1.3.0, which did not score it.
            severity=_fmt_metric(e["severity_agreement"]) if "severity_agreement" in e else "n/a",
        )
        for e in sorted(entries, key=lambda e: (e["domain"], e["skill"], e["skill_version"], e["model"], _run_set(e)))
    ]
    return "\n".join([header, *rows])


BASELINE_SKILL = "baseline-generic"


CellKey = tuple[str, str, str]  # (skill, skill_version, run_set)


def _run_set(entry: dict[str, Any], fallback: str = "") -> str:
    """An entry's own run set. Files written before results_version 1.2.0 carry none, and every
    entry in such a file came from the one run set the top-level `run_set` names."""
    return entry.get("run_set") or fallback


def _by_domain_model(
    entries: list[dict[str, Any]],
) -> dict[tuple[str, str], dict[CellKey, dict[str, Any]]]:
    """`(domain, model)` to `(skill, skill_version, run_set)` to entry.

    Keyed on `(skill, skill_version)` rather than on the skill name alone
    because `results.json` may legitimately carry two versions of the
    same skill in the same `(domain, model)` cell: a run set that
    re-measures one skill after a calibration iteration holds the before
    and the after side by side, distinguished only by `skill_version`.
    Keying on the name alone silently dropped whichever row was inserted
    first, which would have deleted a published failure from the
    comparison tables rather than showing it beside its fix.

    Keyed on `run_set` as well (E63), because two run sets can measure the
    same `(skill, skill_version, model, domain)`: the frozen baseline is
    re-run inside every dispatch, so `baseline-generic` 1.0.0 appears once
    per run set that ran it. Without `run_set` in the key, the second
    silently overwrote the first, the same dropped-row defect as above.
    """
    by_domain_model: dict[tuple[str, str], dict[CellKey, dict[str, Any]]] = {}
    for e in entries:
        key = (e["skill"], e["skill_version"], _run_set(e))
        cell = by_domain_model.setdefault((e["domain"], e["model"]), {})
        if key in cell:
            raise ValueError(
                f"results.json holds two entries for {key} on {e['domain']}/{e['model']}; every "
                "(run_set, skill, skill_version, model, domain) group must be unique"
            )
        cell[key] = e
    return by_domain_model


_RUN_SET_DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})$")


def _run_set_date(run_set: str) -> str:
    """The date a run-set label ends with (`p3-2026-07-31` to `2026-07-31`). Every committed label
    carries one; a label that does not is refused rather than ordered by guesswork."""
    match = _RUN_SET_DATE_RE.search(run_set)
    if match is None:
        raise ValueError(f"run set {run_set!r} does not end in a YYYY-MM-DD date; cannot pair it with a baseline")
    return match.group(1)


def _find_baseline(skills: dict[CellKey, dict[str, Any]], run_set: str) -> dict[str, Any] | None:
    """The `baseline-generic` entry a skill entry from `run_set` is compared against, within one
    `(domain, model)` cell.

    The baseline measured in the same run set, when there is one, because that pair ran under the
    same harness, CLI and date, which is why every dispatch re-runs the baseline at all. A run set
    that ran no baseline (cal1, a calibration re-run of one skill) is compared against the most
    recent baseline measured on or before its own date, which is the baseline that existed when it
    was measured and the one its published verdict was read against."""
    baselines = {k[2]: e for k, e in skills.items() if k[0] == BASELINE_SKILL}
    if run_set in baselines:
        return baselines[run_set]
    if len(baselines) <= 1:
        # Nothing to choose between: the cell's one baseline, or none.
        return next(iter(baselines.values()), None)
    own_date = _run_set_date(run_set)
    earlier = sorted(
        (_run_set_date(rs), rs) for rs in baselines if _run_set_date(rs) <= own_date
    )
    return baselines[earlier[-1][1]] if earlier else None


def render_criterion_table(entries: list[dict[str, Any]]) -> str:
    """Each skill's own recall and precision against its own cited
    rubric, by `(domain, model)`. This is not a baseline comparison: a
    claim matches a planted defect only when its criterion string equals
    the defect's, `baseline-generic` carries the fixed criterion
    `BASELINE-GENERIC` (no manifest plants a defect under it, because a
    prompt with no rubric has nothing to cite), so a baseline column here
    would read exactly 0.000 in every row by construction, not by
    measurement, and a verdict column built on that column would be
    vacuous. Neither is rendered. What is meaningful at this level, and
    is rendered, is whether a skill's own criterion-tagged findings land
    on the planted defects, i.e. whether the rubric was operationalized.
    See `render_baseline_comparison_location` for the skill-versus-
    baseline comparison, which is not pinned this way.
    """
    rows: list[str] = []
    for (domain, model), skills in sorted(_by_domain_model(entries).items()):
        for skill_name, skill_version, run_set in sorted(skills):
            if skill_name == BASELINE_SKILL:
                continue
            entry = skills[(skill_name, skill_version, run_set)]
            rows.append(
                f"| {skill_name} | {skill_version} | {domain} | {model} | {run_set or '?'} | "
                f"{_fmt_metric(entry['recall'])} | {_fmt_metric(entry['precision'])} |"
            )

    if not rows:
        return "_No rubric-operationalization figures available yet._"
    header = "| Skill | Version | Domain | Model | Run set | Recall | Precision |\n|---|---|---|---|---|---|---|"
    return "\n".join([header, *rows])


LANES = ("judged", "scripted")


def render_lanes_table(entries: list[dict[str, Any]]) -> str:
    """Each skill cell's judged-lane and scripted-lane figures, side by
    side, at criterion level.

    `results_version` 1.2.0 (E6) writes three entries per cell, one per
    lane, so these figures are fields to read rather than a scorer to
    re-run. Before that they were derived outside the file by filtering
    each envelope's findings and re-scoring (bench/results/README.md,
    "Judged-lane figures are derived"), and even after it they were the
    one published cut no drift check covered, because every other reader
    in this module filters to the overall lane. Rendering them here puts
    them under the same `--check` as every other number.

    `baseline-generic` is omitted. It has no scripted lane, so its judged
    entry is its overall row repeated, and the full per-run table already
    shows that row. A file written before 1.2.0 carries no lane field and
    so has nothing to render here; it says so rather than rendering an
    empty table.
    """
    cells: dict[tuple[str, str, str, str, str], dict[str, dict[str, Any]]] = {}
    for e in entries:
        lane = e.get("lane")
        if lane not in LANES or e["skill"] == BASELINE_SKILL:
            continue
        key = (e["domain"], e["skill"], e["skill_version"], e["model"], e.get("run_set", "?"))
        cells.setdefault(key, {})[lane] = e

    if not cells:
        return "_No per-lane figures: this results.json predates the lane dimension (results version 1.2.0)._"

    rows: list[str] = []
    for domain, skill, version, model, run_set in sorted(cells):
        lanes = cells[(domain, skill, version, model, run_set)]
        values: list[str] = []
        for lane in LANES:
            entry = lanes.get(lane)
            if entry is None:
                values.extend(["n/a", "n/a", "n/a", "n/a"])
                continue
            values.extend(
                [
                    _fmt_metric(entry["recall"]),
                    _fmt_metric(entry["precision"]),
                    _fmt_metric(entry["consistency"]),
                    _fmt_metric(entry["severity_agreement"]) if "severity_agreement" in entry else "n/a",
                ]
            )
        rows.append(f"| {skill} | {version} | {model} | {domain} | {run_set} | " + " | ".join(values) + " |")

    header = (
        "| Skill | Version | Model | Domain | Run set | Recall, judged | Precision, judged | "
        "Consistency, judged | Severity agreement, judged | Recall, scripted | Precision, scripted | "
        "Consistency, scripted | Severity agreement, scripted |"
        "\n|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    )
    return "\n".join([header, *rows])


def _tier_label(model: str) -> str:
    """A short tier name for a pinned model ID, for verdict prose only
    (`claude-haiku-4-5-20251001` to `haiku`). Falls back to the full
    model ID for any model this library has not pinned before, so a new
    tier degrades to a longer but still correct label instead of a wrong
    one."""
    lower = model.lower()
    for tier in ("haiku", "sonnet", "opus"):
        if tier in lower:
            return tier
    return model


def _dominance_verdict(
    skill_recall: float | None,
    baseline_recall: float | None,
    skill_precision: float | None,
    baseline_precision: float | None,
) -> str:
    """AC-6's own rule (`bench/results/verdicts.md`, "The gate"): a skill
    passes a tier by beating the baseline's recall at equal-or-better
    precision, or by tying recall and winning precision. Recall alone is
    not enough: `critique-usability` on sonnet wins recall (0.857 against
    0.829) while losing precision (0.169 against 0.181), which is a
    dominance loss even though the recall column alone would read as a
    win (bench/results/README.md, "Core skills, S-05 AC-6"). Anything
    that does not dominate on at least one metric while losing nothing
    on the other reads as a flat loss; anything that wins one metric and
    loses the other reads as a mixed non-pass, distinct from a flat
    loss, so a reader is not told a skill lost everything when it only
    lost precision."""
    if skill_recall is None or baseline_recall is None or skill_precision is None or baseline_precision is None:
        return "n/a"
    if skill_recall > baseline_recall and skill_precision >= baseline_precision:
        return "beats baseline"
    if skill_recall == baseline_recall and skill_precision >= baseline_precision:
        return "ties baseline"
    if skill_recall <= baseline_recall and skill_precision <= baseline_precision:
        return "below baseline"
    return "no pass on this tier"


_QUALIFYING_VERDICTS = ("beats baseline", "ties baseline")


def render_baseline_comparison_location(entries: list[dict[str, Any]]) -> str:
    """The fair skill-versus-baseline comparison: reads `recall_location`
    and `precision_location`, where a claim matches a planted defect when
    its location resolves within the artifact type's tolerance, criterion
    ID ignored entirely (`bench/metrics/score.py`,
    `score_artifact_location`). Unlike the criterion-level cut, the
    baseline is not pinned at 0.000 by construction here, and in several
    cells below it is the baseline, not the skill, that reads the higher
    number.

    The verdict is decided by `_dominance_verdict`, which reads both
    columns, not recall alone: a tier that wins recall but loses
    precision is a mixed non-pass ("no pass on this tier"), not a win.
    When a row reads that way, this function looks at the same skill's
    other pinned tier for the same domain and version; if that tier
    passes, the row is annotated "(qualifies via <tier>)" so a reader
    sees the skill still ships without mistaking the failing tier for a
    pass (`bench/results/README.md`, "Core skills, S-05 AC-6": "passes on
    haiku only, ... not a pass on either reading" for the sonnet cell).
    """
    raw_rows: list[dict[str, Any]] = []
    for (domain, model), skills in sorted(_by_domain_model(entries).items()):
        for skill_name, skill_version, run_set in sorted(skills):
            if skill_name == BASELINE_SKILL:
                continue
            baseline = _find_baseline(skills, run_set)
            if baseline is None:
                continue
            entry = skills[(skill_name, skill_version, run_set)]
            raw_rows.append(
                {
                    "skill": skill_name,
                    "version": skill_version,
                    "domain": domain,
                    "model": model,
                    "run_set": run_set,
                    "baseline_run_set": _run_set(baseline),
                    "recall": entry["recall_location"]["value"],
                    "baseline_recall": baseline["recall_location"]["value"],
                    "precision": entry["precision_location"]["value"],
                    "baseline_precision": baseline["precision_location"]["value"],
                }
            )

    if not raw_rows:
        return "_No baseline comparison available yet._"

    def _key(r: dict[str, Any]) -> tuple[str, str, str, str, str]:
        return (r["skill"], r["version"], r["domain"], r["model"], r["run_set"])

    verdicts = {
        _key(r): _dominance_verdict(r["recall"], r["baseline_recall"], r["precision"], r["baseline_precision"])
        for r in raw_rows
    }

    def _qualifying_sibling_tier(row: dict[str, Any]) -> str | None:
        for other in raw_rows:
            if other["model"] == row["model"]:
                continue
            if (other["skill"], other["version"], other["domain"]) != (row["skill"], row["version"], row["domain"]):
                continue
            if verdicts[_key(other)] in _QUALIFYING_VERDICTS:
                return _tier_label(other["model"])
        return None

    rows: list[str] = []
    for r in raw_rows:
        verdict = verdicts[_key(r)]
        if verdict == "no pass on this tier":
            sibling_tier = _qualifying_sibling_tier(r)
            if sibling_tier is not None:
                verdict = f"no pass on this tier (qualifies via {sibling_tier})"
        run_set = r["run_set"] or "?"
        if r["baseline_run_set"] != r["run_set"]:
            run_set += f" (baseline from {r['baseline_run_set'] or '?'})"
        rows.append(
            f"| {r['skill']} | {r['version']} | {r['domain']} | {r['model']} | {run_set} | "
            f"{_fmt_value(r['recall'])} | {_fmt_value(r['baseline_recall'])} | "
            f"{_fmt_value(r['precision'])} | {_fmt_value(r['baseline_precision'])} | {verdict} |"
        )

    header = (
        "| Skill | Version | Domain | Model | Run set | Skill recall (location) | Baseline recall (location) | "
        "Skill precision (location) | Baseline precision (location) | Verdict |"
        "\n|---|---|---|---|---|---|---|---|---|---|"
    )
    return "\n".join([header, *rows])


def render_block(results: dict[str, Any]) -> str:
    """The full marker-to-marker text `--target` should hold for this
    `results.json`, markers included. An empty `entries[]` (no run set
    scored yet) renders a short placeholder rather than a "Run set
    `none`, generated 1970-01-01..." line built from filler values."""
    # Published tables report the overall lane, which is what every committed figure has always
    # meant. Files written before results_version 1.2.0 carry no lane field at all; treating a
    # missing lane as "overall" keeps this reader working against both shapes.
    all_entries = results.get("entries", [])
    entries = [e for e in all_entries if e.get("lane", "overall") == "overall"]
    if not entries:
        return "\n".join(
            [
                START_MARKER,
                "<!-- Generated by `python -m bench.report table`. Do not edit by hand: run "
                "`python -m bench.metrics score` for a run set, then regenerate. -->",
                "",
                "_No run set has been scored yet._",
                END_MARKER,
            ]
        )
    return "\n".join(
        [
            START_MARKER,
            # The committed results file is bench/results/results.json and always has been.
            # Building this path out of run_set named a directory that has never existed, while
            # render_scoreboard() below hardcoded the correct one: two generators in one module
            # disagreeing about where their own source lives.
            "<!-- Generated by `python -m bench.report table`. Do not edit by hand: edit "
            "`bench/results/results.json` and regenerate. -->",
            "",
            f"Run set `{results.get('run_set', '?')}`, generated {results.get('generated_at', '?')}.",
            "",
            "**Baseline comparison (location-level, criterion ignored).** The fair cross-condition "
            "comparison, first because it is the one the baseline could actually have failed; not "
            "pinned at 0.000. A skill passes a tier by beating baseline recall at equal-or-better "
            "precision, or by tying recall and winning precision; a tier that wins one metric and "
            "loses the other reads \"no pass on this tier\", annotated with the sibling tier that "
            "qualifies the skill if one does. See bench/results/README.md, \"Baseline comparison\", "
            "and bench/results/verdicts.md, \"The gate\".",
            "",
            render_baseline_comparison_location(entries),
            "",
            "**Full per-run figures.** Every skill, baseline, model, and domain in this run set; "
            "the location-level table above and the rubric-operationalization table below are both "
            "derived from these rows. Severity agreement pools both lanes and is mostly the scripted "
            "lane's by-design 1.000; the per-lane table at the end carries the judged-lane figure, "
            "which is the one that measures a model. It is n/a for `baseline-generic`, which has no "
            "criterion-level matches.",
            "",
            render_entries_table(entries),
            "",
            "**Rubric operationalization (criterion-level).** Each skill's own recall and precision "
            "against its own cited criteria; not a baseline comparison. `baseline-generic` has no "
            "rubric to cite, so none of its claims can ever match a planted defect's criterion string "
            "and its criterion-level recall and precision are structurally 0.000 in every row, not "
            "measured; it is omitted from this table rather than shown as a comparison it cannot "
            "lose. See bench/results/README.md, \"Baseline comparison\".",
            "",
            render_criterion_table(entries),
            "",
            "**Per lane (criterion-level).** The same cells split by the lane that produced each "
            "finding: the judged lane is the model's, the scripted lane is `checks.py`'s. The "
            "rubric-operationalization table above is both lanes pooled. Each lane's recall is measured "
            "against every seeded defect, not only those under its own criteria, so it reads as that "
            "lane's share of the pooled recall; each lane's precision is over its own claims only. "
            "Severity agreement is the share of matched defects whose claim carries exactly the planted "
            "`severity_expected`. Read it on the judged lane: the corpus generator plants each scripted "
            "defect at the severity `checks.py`'s own anchor rule assigns, so scripted agreement is "
            "1.000 by design and says nothing about a model. `baseline-generic` has no scripted lane "
            "and is omitted. See bench/results/README.md, \"The numbers\".",
            "",
            render_lanes_table(all_entries),
            END_MARKER,
        ]
    )


SCOREBOARD_START_MARKER = "<!-- bench-scoreboard:start -->"
SCOREBOARD_END_MARKER = "<!-- bench-scoreboard:end -->"


def _active_versions(library_path: Path) -> dict[str, str]:
    """The version of each skill this plugin currently ships, read from
    `library.json`'s active component set.

    The scoreboard is a front-door summary, so it shows the skill a
    reader can actually install and nothing else. `critique-accessibility`
    has two measured versions in `results.json` and only 0.1.1 ships; a
    scoreboard row for 0.1.0 would describe software no one can get. The
    full grid keeps both, because the 0.1.0-to-0.1.1 comparison is the
    most instructive thing the benchmark has produced, and the receipts
    explorer is where that comparison belongs.

    Reading `library.json` rather than "highest version wins" is
    deliberate: it is the same source `scripts/gen-site.mjs` and
    `scripts/gen-readme-catalog.mjs` read, so three generators cannot
    disagree about which skills ship.
    """
    data = json.loads(library_path.read_text(encoding="utf-8"))
    return {
        component["name"]: component["version"]
        for component in data.get("components", {}).get("skills", [])
        if component.get("status") == "active"
    }


def render_scoreboard(
    entries: list[dict[str, Any]], active: dict[str, str], carried: Sequence[dict[str, Any]] = ()
) -> str:
    """One row per shipped skill: location-level recall and precision on
    each pinned tier, plus the baseline verdict.

    Location-level rather than criterion-level, because that is the cut
    where the comparison is fair: the frozen baseline emits prose
    findings carrying no criterion ID, so its criterion-level score is
    pinned at 0.000 by construction and a table using it would flatter
    every skill for a reason that has nothing to do with the skill.

    The verdict column reuses `_dominance_verdict`, so the scoreboard
    and the full grid cannot disagree about whether a skill passed a
    tier: recall alone is not a pass, and a row that wins recall while
    losing precision reads as a mixed non-pass rather than a win.

    A version ADR 0044 carries forward shows its measured version's figures,
    and its row names that version, so a carried figure is never unlabelled.
    """
    from bench.carry_forward import score_versions

    scored = score_versions(active, list(carried))
    by_skill: dict[str, dict[str, dict[str, Any]]] = {}

    for (domain, model), skills in _by_domain_model(entries).items():
        for skill_name, skill_version, run_set in skills:
            if skill_name == BASELINE_SKILL:
                continue
            if scored.get(skill_name) != skill_version:
                continue
            tier = _tier_label(model)
            if tier in by_skill.get(skill_name, {}):
                raise ValueError(
                    f"{skill_name} {skill_version} has two measured {tier} cells (run sets "
                    f"{by_skill[skill_name][tier]['run_set']!r} and {run_set!r}); the scoreboard shows "
                    "one figure per shipped version and tier, so one of them must be retired first"
                )
            by_skill.setdefault(skill_name, {})[tier] = {
                "entry": skills[(skill_name, skill_version, run_set)],
                "baseline": _find_baseline(skills, run_set),
                "run_set": run_set,
            }

    if not by_skill:
        return "_No shipped skill has been measured yet._"

    tiers = sorted({tier for cells in by_skill.values() for tier in cells})
    header = (
        "| Skill "
        + "".join(f"| Recall, {tier} " for tier in tiers)
        + "".join(f"| Precision, {tier} " for tier in tiers)
        + "| Versus rubric-free baseline |"
    )
    divider = "|---" + "|---:" * (2 * len(tiers)) + "|---|"

    rows: list[str] = []
    for skill_name in sorted(by_skill):
        cells = by_skill[skill_name]
        version = active[skill_name]
        if scored[skill_name] != version:
            carry = next((e for e in carried if e["skill"] == skill_name and e["version"] == version), {})
            by_exception = ", carried by exception" if carry.get("exception") else ""
            version = f"{version} (measured on {scored[skill_name]}{by_exception})"
        recalls = []
        precisions = []
        verdicts: dict[str, str] = {}
        for tier in tiers:
            cell = cells.get(tier)
            if cell is None:
                recalls.append("| n/a ")
                precisions.append("| n/a ")
                continue
            entry = cell["entry"]
            recalls.append(f"| {_fmt_value(entry['recall_location']['value'])} ")
            precisions.append(f"| {_fmt_value(entry['precision_location']['value'])} ")
            baseline = cell["baseline"]
            verdicts[tier] = _dominance_verdict(
                entry["recall_location"]["value"],
                None if baseline is None else baseline["recall_location"]["value"],
                entry["precision_location"]["value"],
                None if baseline is None else baseline["precision_location"]["value"],
            )
        rows.append(
            f"| `{skill_name}` {version} "
            + "".join(recalls)
            + "".join(precisions)
            + f"| {_summarize_verdicts(verdicts, tiers)} |"
        )

    return "\n".join([header, divider, *rows])


def _summarize_verdicts(verdicts: dict[str, str], tiers: list[str]) -> str:
    """Collapse the per-tier verdicts into one readable phrase, without
    rounding a mixed result into a clean one. "beats on both tiers" only
    when every tier beats; a tier that did not pass is named, because a
    scoreboard that hid it would be the flattering summary this library
    exists not to publish."""
    if not verdicts:
        return "not measured"
    values = [verdicts.get(tier) for tier in tiers if tier in verdicts]
    if all(v == "beats baseline" for v in values):
        return "beats on both tiers" if len(values) > 1 else "beats baseline"
    if all(v in _QUALIFYING_VERDICTS for v in values):
        return "ties on both tiers" if len(values) > 1 else "ties baseline"
    parts = []
    for tier in tiers:
        verdict = verdicts.get(tier)
        if verdict is None:
            continue
        if verdict == "beats baseline":
            parts.append(f"beats on {tier}")
        elif verdict == "ties baseline":
            parts.append(f"ties on {tier}")
        elif verdict == "no pass on this tier":
            parts.append(f"no pass on {tier}")
        else:
            parts.append(f"below baseline on {tier}")
    return ", ".join(parts)


def render_scoreboard_block(
    results: dict[str, Any], active: dict[str, str], carried: Sequence[dict[str, Any]] = ()
) -> str:
    """The full marker-to-marker text a scoreboard target should hold."""
    # Published tables report the overall lane, which is what every committed figure has always
    # meant. Files written before results_version 1.2.0 carry no lane field at all; treating a
    # missing lane as "overall" keeps this reader working against both shapes.
    entries = [e for e in results.get("entries", []) if e.get("lane", "overall") == "overall"]
    run_set = results.get("run_set", "")
    return "\n".join(
        [
            SCOREBOARD_START_MARKER,
            (
                "<!-- Generated by `python -m bench.report scoreboard`. Do not edit by hand: edit "
                "`bench/results/results.json` and regenerate. -->"
            ),
            "",
            render_scoreboard(entries, active, carried),
            "",
            (
                f"_Location-level, shipped versions only, run set `{run_set}`. "
                "Every figure is computed from `bench/results/results.json`._"
            ),
            SCOREBOARD_END_MARKER,
        ]
    )


def splice_scoreboard(target_text: str, block: str) -> str:
    """`splice`, for the scoreboard marker pair."""
    if SCOREBOARD_START_MARKER not in target_text or SCOREBOARD_END_MARKER not in target_text:
        raise ValueError(
            f"{SCOREBOARD_START_MARKER} / {SCOREBOARD_END_MARKER} not found in target; add the pair "
            "once before this command can update it"
        )
    before = target_text.split(SCOREBOARD_START_MARKER, 1)[0]
    after = target_text.split(SCOREBOARD_END_MARKER, 1)[1]
    return before + block + after


def splice(target_text: str, block: str) -> str:
    """Replace the marker-to-marker region of `target_text` with `block`
    (which itself starts and ends with the markers), leaving everything
    else untouched. Raises ValueError if the markers are not present."""
    if START_MARKER not in target_text or END_MARKER not in target_text:
        raise ValueError(
            f"{START_MARKER} / {END_MARKER} not found in target; add the pair once before "
            "this command can update it"
        )
    before = target_text.split(START_MARKER, 1)[0]
    after = target_text.split(END_MARKER, 1)[1]
    return before + block + after


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m bench.report", description="Render bench results.json into markdown result tables."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    table_cmd = sub.add_parser("table", help="Render results.json into the markdown results tables.")
    table_cmd.add_argument("--results", required=True, type=Path, help="Path to a results.json")
    table_cmd.add_argument(
        "--target", type=Path, default=Path("bench/README.md"), help="Markdown file to update (default bench/README.md)"
    )
    table_cmd.add_argument(
        "--check", action="store_true", help="Compare against --target instead of writing; exit 1 on drift."
    )

    scoreboard_cmd = sub.add_parser(
        "scoreboard",
        help="Render the front-door scoreboard: one row per shipped skill, location-level.",
    )
    scoreboard_cmd.add_argument(
        "--results", type=Path, default=Path("bench/results/results.json"), help="results.json to read"
    )
    scoreboard_cmd.add_argument(
        "--target", type=Path, default=Path("README.md"), help="Markdown file to update (default README.md)"
    )
    scoreboard_cmd.add_argument(
        "--library", type=Path, default=Path("library.json"), help="library.json naming the shipped skills"
    )
    scoreboard_cmd.add_argument(
        "--carried",
        type=Path,
        default=Path("bench/carried-forward.json"),
        help="Versions that carry an earlier version's figures (ADR 0044); a missing file carries none",
    )
    scoreboard_cmd.add_argument(
        "--check", action="store_true", help="Compare against --target instead of writing; exit 1 on drift."
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)

    if args.command not in ("table", "scoreboard"):
        print(f"usage error: unknown command {args.command!r}", file=sys.stderr)
        return 1

    try:
        results = json.loads(args.results.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"usage error: cannot read {args.results}: {exc}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"usage error: {args.results} is not valid JSON: {exc}", file=sys.stderr)
        return 1

    if not args.target.exists():
        print(f"error: target file {args.target} does not exist", file=sys.stderr)
        return 1
    target_text = args.target.read_text(encoding="utf-8")

    if args.command == "scoreboard":
        try:
            active = _active_versions(args.library)
        except OSError as exc:
            print(f"usage error: cannot read {args.library}: {exc}", file=sys.stderr)
            return 1
        except json.JSONDecodeError as exc:
            print(f"usage error: {args.library} is not valid JSON: {exc}", file=sys.stderr)
            return 1
        carried = (
            json.loads(args.carried.read_text(encoding="utf-8")).get("entries", [])
            if args.carried.exists()
            else []
        )
        block = render_scoreboard_block(results, active, carried)
        splicer = splice_scoreboard
    else:
        block = render_block(results)
        splicer = splice

    try:
        new_text = splicer(target_text, block)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.check:
        if new_text != target_text:
            print(
                f"drift: {args.target} does not match the {args.command} regenerated from {args.results}",
                file=sys.stderr,
            )
            return 1
        print("no drift")
        return 0

    with args.target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(new_text)
    print(f"updated {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
