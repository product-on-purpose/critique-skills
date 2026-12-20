"""Tests for skills/_shared/envelope.py.

`assemble_envelope`'s output is also checked against the real contract
validator (contract/validate.py), not just against this module's own
expectations, because AC-4's whole point is that a skill's checks.py
produces exactly what the contract validator accepts.
"""

from __future__ import annotations

from contract.validate import validate_document

from skills._shared.envelope import (
    OUTPUT_BOUND_BELOW_SEVERITY_3,
    SCRIPTED_SLOTS_BELOW_SEVERITY_3,
    assemble_envelope,
    by_severity_histogram,
    rank_and_bound,
)
from skills._shared.findings import RawFinding

ARTIFACT_SHA256 = "a" * 64


def _raw(criterion="TOY-ACTIVE", severity=2, location="s1.p1") -> RawFinding:
    return RawFinding(
        criterion=criterion,
        severity=severity,
        location=location,
        evidence="evidence text",
        violation="violation text",
        fix="fix text",
    )


def test_by_severity_histogram_counts_every_finding():
    findings = [_raw(severity=4), _raw(severity=3), _raw(severity=2), _raw(severity=2)]

    histogram = by_severity_histogram(findings)

    assert histogram == {"0": 0, "1": 0, "2": 2, "3": 1, "4": 1}


def test_rank_and_bound_keeps_all_severity_3_and_4():
    findings = [_raw(severity=4), _raw(severity=3), _raw(severity=3)]

    emitted, suppressed = rank_and_bound(findings)

    assert len(emitted) == 3
    assert suppressed == 0


def test_rank_and_bound_caps_below_threshold_findings_and_counts_the_rest():
    below = [_raw(severity=1, location=f"s1.p{i}") for i in range(OUTPUT_BOUND_BELOW_SEVERITY_3 + 3)]

    emitted, suppressed = rank_and_bound(below)

    # Every finding here is scripted, so E80's scripted slots are the cap, not the whole bound.
    assert len(emitted) == SCRIPTED_SLOTS_BELOW_SEVERITY_3
    assert suppressed == len(below) - SCRIPTED_SLOTS_BELOW_SEVERITY_3


def test_judged_findings_alone_fill_the_whole_bound():
    below = [_judged(location=f"s1.p{i}") for i in range(OUTPUT_BOUND_BELOW_SEVERITY_3 + 3)]

    emitted, suppressed = rank_and_bound(below)

    assert len(emitted) == OUTPUT_BOUND_BELOW_SEVERITY_3
    assert suppressed == 3


# E80 (output-bound lane slots, ruled 2026-11-26). The property the ruling exists for: which
# scripted findings an envelope shows never depends on how many judged findings a run produced.


def _judged(criterion="TOY-JUDGED", severity=2, location="s1.p1") -> RawFinding:
    return RawFinding(
        criterion=criterion,
        severity=severity,
        location=location,
        evidence="evidence text",
        violation="violation text",
        fix="fix text",
        lane="judged",
        confidence="medium",
    )


def _emitted_scripted(emitted):
    return [(f.criterion, f.location) for f in emitted if f.lane == "scripted"]


def test_the_emitted_scripted_set_does_not_depend_on_the_judged_count():
    scripted = [_raw(criterion=f"TOY-S{i}", location=f"s{i}") for i in range(6)]
    expected = _emitted_scripted(rank_and_bound(scripted)[0])
    assert len(expected) == SCRIPTED_SLOTS_BELOW_SEVERITY_3
    for judged_count in range(0, 11):
        judged = [_judged(location=f"j{i}") for i in range(judged_count)]
        emitted, _ = rank_and_bound(scripted + judged)
        assert _emitted_scripted(emitted) == expected, judged_count


def test_judged_findings_always_get_the_remaining_slots():
    scripted = [_raw(criterion=f"TOY-S{i}", location=f"s{i}") for i in range(6)]
    judged = [_judged(location=f"j{i}") for i in range(6)]

    emitted, suppressed = rank_and_bound(scripted + judged)

    lanes = [f.lane for f in emitted]
    assert lanes.count("scripted") == SCRIPTED_SLOTS_BELOW_SEVERITY_3
    assert lanes.count("judged") == OUTPUT_BOUND_BELOW_SEVERITY_3 - SCRIPTED_SLOTS_BELOW_SEVERITY_3
    assert suppressed == 12 - OUTPUT_BOUND_BELOW_SEVERITY_3


def test_judged_findings_take_the_slots_scripted_leaves_empty():
    scripted = [_raw(location="s1")]
    judged = [_judged(location=f"j{i}") for i in range(6)]

    emitted, suppressed = rank_and_bound(scripted + judged)

    assert [f.lane for f in emitted].count("judged") == OUTPUT_BOUND_BELOW_SEVERITY_3 - 1
    assert suppressed == 2


def test_spare_judged_slots_never_pass_to_the_scripted_lane():
    scripted = [_raw(criterion=f"TOY-S{i}", location=f"s{i}") for i in range(4)]
    judged = [_judged(location="j0")]

    emitted, suppressed = rank_and_bound(scripted + judged)

    # Three scripted and one judged: the fifth slot stays empty rather than taking a fourth scripted.
    assert [f.lane for f in emitted].count("scripted") == SCRIPTED_SLOTS_BELOW_SEVERITY_3
    assert len(emitted) == SCRIPTED_SLOTS_BELOW_SEVERITY_3 + 1
    assert suppressed == 1


def test_kept_findings_are_emitted_in_one_ranked_order():
    scripted = [_raw(criterion="TOY-B", severity=1, location="s1")]
    judged = [_judged(criterion="TOY-A", severity=2, location="j1"), _judged(criterion="TOY-C", severity=1, location="j2")]

    emitted, _ = rank_and_bound(scripted + judged)

    assert [(f.criterion, f.severity) for f in emitted] == [("TOY-A", 2), ("TOY-B", 1), ("TOY-C", 1)]


def test_shuffled_input_keeps_exactly_the_top_ranked_findings_of_each_lane():
    # Found by an adversarial review: the tests above feed findings already in rank order, so a
    # bound that took the first three scripted inputs before sorting would have passed them.
    import random

    scripted = [_raw(criterion=f"TOY-S{i}", severity=2 - (i % 3), location=f"s{i}") for i in range(7)]
    judged = [_judged(criterion=f"TOY-J{i}", severity=2 - (i % 3), location=f"j{i}") for i in range(7)]
    expected = {
        (f.criterion, f.location)
        for f in sorted(scripted, key=lambda r: (-r.severity, r.criterion, r.location))[:SCRIPTED_SLOTS_BELOW_SEVERITY_3]
        + sorted(judged, key=lambda r: (-r.severity, r.criterion, r.location))[:2]
    }
    rng = random.Random(80)
    for _ in range(20):
        pool = scripted + judged
        rng.shuffle(pool)
        emitted, suppressed = rank_and_bound(pool)
        assert {(f.criterion, f.location) for f in emitted} == expected
        assert suppressed == len(pool) - len(emitted)


def test_an_unknown_lane_is_refused_even_when_it_would_be_suppressed():
    import pytest

    bad = RawFinding(criterion="TOY-X", severity=0, location="x", evidence="e", violation="v", fix="f", lane="script")
    findings = [_raw(location=f"s{i}") for i in range(6)] + [bad]
    with pytest.raises(ValueError, match="unknown finding lane"):
        rank_and_bound(findings)


def test_severity_3_and_4_findings_are_never_lane_bounded():
    scripted = [_raw(severity=3, location=f"s{i}") for i in range(8)]
    judged = [_judged(severity=4, location=f"j{i}") for i in range(8)]

    emitted, suppressed = rank_and_bound(scripted + judged)

    assert len(emitted) == 16
    assert suppressed == 0


def test_rank_and_bound_orders_severity_descending_then_criterion_then_location():
    findings = [
        _raw(criterion="B", severity=2, location="z"),
        _raw(criterion="A", severity=4, location="y"),
        _raw(criterion="A", severity=4, location="x"),
    ]

    emitted, _ = rank_and_bound(findings)

    assert [(f.criterion, f.severity, f.location) for f in emitted] == [
        ("A", 4, "x"),
        ("A", 4, "y"),
        ("B", 2, "z"),
    ]


def _assemble(raw_findings, **overrides):
    kwargs = dict(
        skill="critique-toy",
        skill_version="0.1.0",
        artifact_path="bench/corpus/toy/toy-001.md",
        artifact_sha256=ARTIFACT_SHA256,
        model="none",
        timestamp="2026-07-17T14:22:03Z",
        rubrics=["TOY"],
        raw_findings=raw_findings,
    )
    kwargs.update(overrides)
    return assemble_envelope(**kwargs)


def test_assemble_envelope_is_contract_valid_with_no_findings():
    envelope = _assemble([])

    result = validate_document(envelope)

    assert result.ok, [str(issue) for issue in result.errors]
    assert envelope["summary"]["gate"] == "pass"
    assert envelope["findings"] == []


def test_assemble_envelope_is_contract_valid_with_findings():
    envelope = _assemble([_raw(severity=3), _raw(severity=2)])

    result = validate_document(envelope)

    assert result.ok, [str(issue) for issue in result.errors]
    assert envelope["summary"]["gate"] == "fail"
    assert [f["id"] for f in envelope["findings"]] == ["F-001", "F-002"]


def test_assemble_envelope_suppresses_and_still_validates():
    below = [_raw(severity=1, location=f"s1.p{i}") for i in range(OUTPUT_BOUND_BELOW_SEVERITY_3 + 4)]

    envelope = _assemble(below)

    result = validate_document(envelope)

    assert result.ok, [str(issue) for issue in result.errors]
    assert envelope["summary"]["suppressed_count"] == len(below) - SCRIPTED_SLOTS_BELOW_SEVERITY_3
    assert len(envelope["findings"]) == SCRIPTED_SLOTS_BELOW_SEVERITY_3
    assert envelope["summary"]["by_severity"]["1"] == OUTPUT_BOUND_BELOW_SEVERITY_3 + 4


def test_assemble_envelope_gate_fails_on_severity_4():
    envelope = _assemble([_raw(severity=4)])

    assert envelope["summary"]["gate"] == "fail"


def test_assemble_envelope_respects_declared_threshold():
    envelope = _assemble([_raw(severity=3)], severity_3_threshold=1)

    assert envelope["summary"]["gate"] == "pass"
    assert envelope["summary"]["severity_3_threshold"] == 1


def test_assemble_envelope_carries_stripped_context_when_given():
    envelope = _assemble(
        [],
        stripped_context=[{"kind": "requester-opinion", "note": "Author said section 2 is fine."}],
    )

    result = validate_document(envelope)

    assert result.ok, [str(issue) for issue in result.errors]
    assert envelope["run"]["stripped_context"][0]["kind"] == "requester-opinion"


def test_assemble_envelope_omits_stripped_context_when_absent():
    envelope = _assemble([])

    assert "stripped_context" not in envelope["run"]
