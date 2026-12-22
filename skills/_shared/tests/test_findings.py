"""Tests for skills/_shared/findings.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from skills._shared.findings import RawFinding, to_finding_dict


def _raw(**overrides) -> RawFinding:
    fields = dict(
        criterion="TOY-ACTIVE",
        severity=2,
        location="Service window, second paragraph, first sentence",
        evidence="The meter log is reviewed before the shift ends.",
        violation="Passive voice with the acting party deleted.",
        fix="Restate with the actor as subject: 'The field crew reviews the meter log.'",
    )
    fields.update(overrides)
    return RawFinding(**fields)


def test_to_finding_dict_forces_scripted_lane_and_high_confidence():
    finding = to_finding_dict(_raw(), finding_id="F-001")

    assert finding["lane"] == "scripted"
    assert finding["confidence"] == "high"
    assert finding["id"] == "F-001"


def test_to_finding_dict_carries_every_required_field():
    raw = _raw()
    finding = to_finding_dict(raw, finding_id="F-002")

    assert finding["criterion"] == raw.criterion
    assert finding["severity"] == raw.severity
    assert finding["location"] == raw.location
    assert finding["evidence"] == raw.evidence
    assert finding["violation"] == raw.violation
    assert finding["fix"] == raw.fix


def test_to_finding_dict_omits_optional_fields_when_absent():
    finding = to_finding_dict(_raw(), finding_id="F-003")

    assert "instances" not in finding
    assert "rubric_source" not in finding
    assert "selector" not in finding


def test_to_finding_dict_defaults_to_scripted_high_confidence():
    finding = to_finding_dict(_raw(), finding_id="F-005")

    assert finding["lane"] == "scripted"
    assert finding["confidence"] == "high"


def test_to_finding_dict_carries_an_explicit_judged_lane_through():
    raw = _raw(lane="judged", confidence="medium")

    finding = to_finding_dict(raw, finding_id="F-006")

    assert finding["lane"] == "judged"
    assert finding["confidence"] == "medium"


def test_to_finding_dict_carries_instances_and_rubric_source_when_present():
    raw = _raw(
        instances=({"location": "s2.p1"}, {"location": "s3.p1"}),
        rubric_source="byor",
        selector={"css": "#hero"},
    )

    finding = to_finding_dict(raw, finding_id="F-004")

    assert finding["instances"] == [{"location": "s2.p1"}, {"location": "s3.p1"}]
    assert finding["rubric_source"] == "byor"
    assert finding["selector"] == {"css": "#hero"}


# --- punctuation the contract refuses, in text quoted from the artifact -----------------------------

EM, EN = chr(0x2014), chr(0x2013)


def _quoting(text, **fields):
    return RawFinding(criterion="X-1", severity=3, violation="v", fix="f", **{"location": "line 1", "evidence": text, **fields})


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (f"last week {EM} and the rest", "last week - and the rest"),
        (f"last week{EM}and the rest", "last week - and the rest"),
        (f"{EM} opens with one", "- opens with one"),
        (f"ends with one {EN}", "ends with one -"),
        (f"pages 5{EN}10", "pages 5-10"),
        ("no dash,  two spaces kept", "no dash,  two spaces kept"),
    ],
)
def test_a_quoted_dash_is_rewritten_not_refused(text, expected):
    assert to_finding_dict(_quoting(text), finding_id="F-001")["evidence"] == expected


def test_every_prose_field_and_instance_is_rewritten():
    dashed = f"a {EM} b"
    raw = RawFinding(criterion="X-1", severity=3, location=dashed, evidence=dashed, violation=dashed, fix=dashed,
                     instances=({"location": dashed, "evidence": dashed},))
    assert EM not in json.dumps(to_finding_dict(raw, finding_id="F-001"), ensure_ascii=False)


def test_text_over_the_contract_limit_is_cut():
    finding = to_finding_dict(_quoting("x" * 5000, location="y" * 500), finding_id="F-001")
    assert len(finding["evidence"]) == 2000 and finding["evidence"].endswith("...")
    assert len(finding["location"]) == 400


def _lanes():
    long_sentence = ("the new onboarding process was finished by the support team ahead of the date that everyone "
                     "had agreed on during the spring planning meeting in the main office. ") * 2
    page = (f"<!DOCTYPE html><html><head><title>A {EM} B</title></head><body><h1>A {EM} B</h1>"
            f'<form><p>Name {EM} full</p><input type="text" name="n" placeholder="Your name {EM} full"></form>'
            f'<p><a href="/h" aria-label="Donate">Give now {EM} it helps</a></p></body></html>')
    text = f"# Plan {EM} draft\n\nThe plan was approved {EM} and {long_sentence}\n"
    return [("accessibility", "a.html", page), ("forms", "a.html", page), ("usability", "a.html", page),
            ("clarity", "a.md", text), ("argument", "a.md", text), ("docs", "a.md", text),
            ("microcopy", "a.md", f"## Screen: Save {EM} draft\n\n- Button: OK\n- Error message: Oops {EM} an error occurred!\n")]


@pytest.mark.parametrize(("domain", "name", "text"), _lanes(), ids=lambda value: value if len(value) < 14 else "")
def test_every_lane_survives_a_dash_in_the_artifact(tmp_path, domain, name, text):
    """The defect: one em dash in a flagged sentence and the user got an internal error instead of findings."""
    (tmp_path / name).write_text(text, encoding="utf-8")
    checks = Path(__file__).resolve().parents[2] / f"critique-{domain}" / "scripts" / "checks.py"
    done = subprocess.run([sys.executable, str(checks), name], cwd=tmp_path, capture_output=True)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    json.loads(done.stdout.decode("utf-8"))
