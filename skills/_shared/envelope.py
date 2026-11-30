"""Envelope assembly: pass 4 of the four-pass protocol (rank and bound,
methodology section 7) plus the run record and summary, producing one
contract-valid run envelope from a skill's raw scripted-lane findings.

This is the one place in the library that decides what "rank and bound"
means in code, so every skill's checks.py bounds output the same way.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from skills._shared.findings import RawFinding, to_finding_dict

SEVERITY_KEYS: tuple[str, ...] = ("0", "1", "2", "3", "4")

# methodology section 7, "Output bounding": all severity 3 and 4 findings,
# plus at most five below that threshold. Mirrors
# contract/validate.py's OUTPUT_BOUND_BELOW_SEVERITY_3, which is the
# validator's own copy of the same number; kept as a plain constant here
# rather than imported, because contract/validate.py's constant is
# private to that module's warning rule, not part of its public API.
OUTPUT_BOUND_BELOW_SEVERITY_3 = 5

# E80 (ruled 2026-11-26): below severity 3, each lane gets its own slots. Scripted findings fill
# at most this many of the OUTPUT_BOUND_BELOW_SEVERITY_3 slots; judged findings fill the rest,
# so they always get at least two, and they may also take scripted slots the scripted lane
# leaves empty. Spare judged slots never pass back to the scripted lane: if they did, which
# scripted findings appear would depend on how many judged findings a repetition produced,
# which is the nondeterminism the ruling removes. The 3-and-2 split is unmeasured; the paid
# re-measure that ships it is its test. See docs/internal/decisions/0043-output-bound-lane-slots.md.
SCRIPTED_SLOTS_BELOW_SEVERITY_3 = 3

# The contract's lane enum (contract/critique-contract.schema.json, $defs/lane).
LANES = frozenset({"scripted", "judged"})

# contract/critique-contract.schema.json's own header: "This file is
# contract version 1.1.0". Not machine-readable from the schema file
# itself (the version lives in prose, not a queryable field), so it is
# duplicated here; bump it if that header's version ever changes.
CONTRACT_VERSION = "1.1.0"


def _rank_key(raw: RawFinding) -> tuple[int, str, str]:
    """Deterministic ranking key: severity descending, then criterion,
    then location, both ascending. Two check functions run against the
    same artifact in the same order always produce the same ranking,
    which is what "same artifact, same output bytes" (S-04 spec)
    requires of findings[] and summary; see docs/internal/skill-template.md,
    "What determinism does and does not cover", for the one field this
    guarantee explicitly excludes (run.timestamp).
    """
    return (-raw.severity, raw.criterion, raw.location)


def by_severity_histogram(raw_findings: Sequence[RawFinding]) -> dict[str, int]:
    """The complete severity histogram over every finding a run
    produced, including ones the output bound will go on to suppress.
    Contract field: summary.by_severity.
    """
    counts = {key: 0 for key in SEVERITY_KEYS}
    for raw in raw_findings:
        counts[str(raw.severity)] += 1
    return counts


def rank_and_bound(raw_findings: Sequence[RawFinding]) -> tuple[list[RawFinding], int]:
    """Pass 4: order by severity (then criterion, then location) and
    bound. Every severity 3 and 4 finding is kept. Below severity 3, the
    lanes are bounded separately (E80): the scripted lane keeps its first
    SCRIPTED_SLOTS_BELOW_SEVERITY_3 findings in ranked order, and the
    judged lane keeps its first findings up to whatever remains of
    OUTPUT_BOUND_BELOW_SEVERITY_3. The kept findings are emitted in one
    ranked order. Returns (emitted, suppressed_count).

    A finding's lane is its own `lane` field. In a standalone scripted
    run every finding is scripted, so at most three below severity 3 are
    emitted; the other slots stay empty, because the scripted findings an
    envelope shows must not depend on whether, or how much, a judged lane
    ran.
    """
    unknown = sorted({r.lane for r in raw_findings} - LANES)
    if unknown:
        # The lane decides which slots a finding competes for, so an unknown value would silently
        # take a judged slot, or vanish into the suppressed count, before the contract validator
        # ever saw it. Refuse it here instead.
        raise ValueError(f"unknown finding lane(s) {unknown}; expected one of {sorted(LANES)}")
    ordered = sorted(raw_findings, key=_rank_key)
    at_or_above_3 = [r for r in ordered if r.severity >= 3]
    below_3 = [r for r in ordered if r.severity < 3]
    scripted_below = [r for r in below_3 if r.lane == "scripted"]
    judged_below = [r for r in below_3 if r.lane != "scripted"]
    kept_scripted = scripted_below[:SCRIPTED_SLOTS_BELOW_SEVERITY_3]
    kept_judged = judged_below[: OUTPUT_BOUND_BELOW_SEVERITY_3 - len(kept_scripted)]
    kept_below = sorted(kept_scripted + kept_judged, key=_rank_key)
    suppressed_count = len(below_3) - len(kept_below)
    return at_or_above_3 + kept_below, suppressed_count


def build_summary(
    *,
    histogram: Mapping[str, int],
    suppressed_count: int,
    severity_3_threshold: int,
) -> dict[str, Any]:
    """summary.gate is recomputed here using the same rule
    contract/validate.py's validator independently recomputes and checks
    (rule 4): fail when any severity-4 finding exists or the severity-3
    count exceeds the threshold, pass otherwise. Computing it the same
    way here is what makes that validator rule a no-op on this library's
    own output rather than a real risk.
    """
    severity_4 = int(histogram["4"])
    severity_3 = int(histogram["3"])
    gate = "fail" if (severity_4 > 0 or severity_3 > severity_3_threshold) else "pass"
    return {
        "by_severity": {key: int(histogram[key]) for key in SEVERITY_KEYS},
        "suppressed_count": suppressed_count,
        "gate": gate,
        "severity_3_threshold": severity_3_threshold,
    }


def assemble_envelope(
    *,
    skill: str,
    skill_version: str,
    artifact_path: str,
    artifact_sha256: str,
    model: str,
    timestamp: str,
    rubrics: Sequence[str],
    raw_findings: Sequence[RawFinding],
    severity_3_threshold: int = 0,
    stripped_context: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assemble one contract-valid run envelope. `raw_findings` is every
    breach the scripted lane detected, unranked and unbounded; this
    function performs pass 4 (rank_and_bound), assigns finding ids only
    to what survives bounding, and builds `run` and `summary`.

    Callers (skills/_shared/runner.py, or a judged-lane critic merging
    both lanes) still owe the result one thing this function cannot
    check: that `rubrics` actually lists every namespace `raw_findings`
    draws on. contract.validate.validate_document catches a mismatch,
    which is why runner.py validates its own output before printing it.
    """
    histogram = by_severity_histogram(raw_findings)
    emitted_raw, suppressed_count = rank_and_bound(raw_findings)
    findings = [
        to_finding_dict(raw, finding_id=f"F-{index:03d}")
        for index, raw in enumerate(emitted_raw, start=1)
    ]

    run: dict[str, Any] = {
        "skill": skill,
        "skill_version": skill_version,
        "contract_version": CONTRACT_VERSION,
        "artifact": artifact_path,
        "artifact_sha256": artifact_sha256,
        "model": model,
        "timestamp": timestamp,
        "rubrics": list(rubrics),
    }
    if stripped_context:
        run["stripped_context"] = [dict(entry) for entry in stripped_context]

    summary = build_summary(
        histogram=histogram,
        suppressed_count=suppressed_count,
        severity_3_threshold=severity_3_threshold,
    )

    return {"run": run, "findings": findings, "summary": summary}
