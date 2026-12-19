"""bench/carried-forward.json: carried figures stay honest (ADR 0044).

Every entry is re-checked on every run. Its scripted fingerprint on the measured documents and its
fingerprint of what the model is given must both still match, and it must name the active version.
Separately, every active skill version must have figures, measured or carried, so a version move
can never silently blank a skill's page.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bench import carry_forward as cf

ROOT = Path(__file__).resolve().parents[2]
ENTRIES = cf.load_carried()
REQUIRED = {"skill", "version", "measured_version", "ruled", "reason", "scripted_fingerprint", "model_inputs_fingerprint",
            "pipeline_fingerprint"}


def _active_versions() -> dict[str, str]:
    library = json.loads((ROOT / "library.json").read_text(encoding="utf-8"))
    # Active only: a skill registered `experimental` ships no figures until its ship verdict
    # (ADR 0036), so it must not fail the coverage check before its first paid measurement.
    return {c["name"]: c["version"] for c in library["components"]["skills"] if c.get("status") == "active"}


def _ids(entries):
    return [f"{e.get('skill')}-{e.get('version')}" for e in entries]


@pytest.mark.parametrize("entry", ENTRIES, ids=_ids(ENTRIES))
def test_an_entry_is_complete(entry) -> None:
    missing = REQUIRED - set(entry)
    assert not missing, f"missing {sorted(missing)}"
    if "exception" in entry:
        assert isinstance(entry["exception"], str) and entry["exception"].strip()


@pytest.mark.parametrize("entry", ENTRIES, ids=_ids(ENTRIES))
def test_an_entry_names_the_active_version(entry) -> None:
    """A stale entry would label figures for a version nobody installs."""
    assert _active_versions().get(entry["skill"]) == entry["version"], (
        f"{entry['skill']} ships {_active_versions().get(entry['skill'])}, but the entry carries to {entry['version']}"
    )


@pytest.mark.parametrize("entry", ENTRIES, ids=_ids(ENTRIES))
def test_the_scripted_output_on_the_measured_documents_is_unchanged(entry) -> None:
    documents = cf.measured_documents(entry["skill"], entry["measured_version"])
    got = cf.scripted_fingerprint(entry["skill"], documents)
    assert got == entry["scripted_fingerprint"], (
        f"{entry['skill']}'s scripted output on the {len(documents)} document(s) {entry['measured_version']} "
        "was scored on has changed, so its figures no longer describe this version. Re-measure it, or "
        "remove the entry (ADR 0044)."
    )


@pytest.mark.parametrize("entry", ENTRIES, ids=_ids(ENTRIES))
def test_the_shared_scoring_pipeline_is_unchanged_since_the_entry(entry) -> None:
    """merge.py, envelope.py and findings.py turn lane output into a scored envelope. A change there
    can move a figure without moving any skill's own output, as E80's lane slots would."""
    assert cf.pipeline_fingerprint() == entry["pipeline_fingerprint"], (
        "skills/_shared/merge.py, envelope.py or findings.py changed after this skill's figures were "
        "carried forward, so the scored envelopes may differ. Re-measure, or show the change moves no "
        "scored output and record the new fingerprint with the reason (ADR 0044)."
    )


@pytest.mark.parametrize("entry", ENTRIES, ids=_ids(ENTRIES))
def test_what_the_model_is_given_is_unchanged_since_the_entry(entry) -> None:
    assert cf.model_inputs_fingerprint(entry["skill"]) == entry["model_inputs_fingerprint"], (
        f"{entry['skill']}'s SKILL.md, references/ or the critic agent changed after its figures were "
        "carried forward. Re-measure it, or record an accepted exception and the new fingerprint (ADR 0044)."
    )


def test_every_active_version_has_figures_measured_or_carried() -> None:
    results = json.loads((ROOT / "bench" / "results" / "results.json").read_text(encoding="utf-8"))
    measured = {(e["skill"], e["skill_version"]) for e in results["entries"]}
    scored = cf.score_versions(_active_versions(), ENTRIES)
    blank = sorted(f"{skill} {version}" for skill, version in scored.items() if (skill, version) not in measured)
    assert not blank, f"no measured or carried figures for: {', '.join(blank)}"


def test_a_skill_is_carried_at_most_once() -> None:
    skills = [e["skill"] for e in ENTRIES]
    assert len(skills) == len(set(skills))


# --- the mechanism itself ---------------------------------------------------------------------------


def test_score_versions_maps_only_an_entry_for_the_active_version() -> None:
    active = {"critique-a": "0.1.2", "critique-b": "0.3.0"}
    carried = [
        {"skill": "critique-a", "version": "0.1.2", "measured_version": "0.1.1"},
        {"skill": "critique-b", "version": "0.2.9", "measured_version": "0.2.8"},
    ]
    assert cf.score_versions(active, carried) == {"critique-a": "0.1.1", "critique-b": "0.3.0"}


def test_a_version_move_does_not_move_the_model_inputs_fingerprint() -> None:
    before = "---\nname: x\nmetadata:\n  version: 0.1.1\n---\n\nBody.\n"
    after = before.replace("0.1.1", "0.1.2")
    assert cf._without_version_line(before) == cf._without_version_line(after)


def test_a_body_line_starting_with_version_is_not_the_declaration() -> None:
    text = "---\nname: x\nmetadata:\n  version: 0.1.1\n---\n\nversion: 9\n"
    assert cf._without_version_line(text).endswith("\nversion: 9\n")


def _fake_skill(root: Path, body: str) -> None:
    (root / "skills" / "critique-x" / "references").mkdir(parents=True)
    (root / "skills" / "critique-x" / "SKILL.md").write_text(
        f"---\nname: critique-x\nmetadata:\n  version: 0.1.0\n---\n\n{body}\n", encoding="utf-8"
    )
    (root / "skills" / "critique-x" / "references" / "R.md").write_text("Rubric.\n", encoding="utf-8")
    (root / "agents").mkdir()
    (root / "agents" / "critique-critic.md").write_text("Critic.\n", encoding="utf-8")


def test_a_prose_edit_moves_the_model_inputs_fingerprint(tmp_path: Path) -> None:
    one, two = tmp_path / "one", tmp_path / "two"
    _fake_skill(one, "Grade the copy.")
    _fake_skill(two, "Grade the copy, and say so.")
    assert cf.model_inputs_fingerprint("critique-x", repo_root=one) != cf.model_inputs_fingerprint(
        "critique-x", repo_root=two
    )


def test_the_model_inputs_fingerprint_orders_references_the_same_on_every_platform(tmp_path: Path) -> None:
    """Case-sensitive string order, so Windows and Linux agree: CI failed on Linux once because
    Windows sorted `severity-anchors.md` before `WCAG.md` and Linux did not."""
    import hashlib

    _fake_skill(tmp_path, "Body.")
    refs = tmp_path / "skills" / "critique-x" / "references"
    (refs / "R.md").unlink()
    (refs / "WCAG.md").write_text("Upper.\n", encoding="utf-8")
    (refs / "severity-anchors.md").write_text("Lower.\n", encoding="utf-8")
    skill_md = (tmp_path / "skills" / "critique-x" / "SKILL.md").read_text(encoding="utf-8")
    digest = hashlib.sha256()
    for name, text in [
        ("SKILL.md", cf._without_version_line(skill_md)),
        ("references/WCAG.md", "Upper.\n"),
        ("references/severity-anchors.md", "Lower.\n"),
        ("agents/critique-critic.md", "Critic.\n"),
    ]:
        digest.update(name.encode("utf-8") + b"\0" + text.encode("utf-8") + b"\0")
    assert cf.model_inputs_fingerprint("critique-x", repo_root=tmp_path) == digest.hexdigest()


def test_the_scripted_fingerprint_depends_on_the_findings(tmp_path: Path, monkeypatch) -> None:
    doc = tmp_path / "a.md"
    doc.write_text("Text.\n", encoding="utf-8")
    from skills._shared.findings import RawFinding

    def finding(severity):
        return [RawFinding(criterion="X-1", severity=severity, location="line 1", evidence="Text.", violation="v", fix="f")]

    monkeypatch.setattr(cf, "run_script_checks", lambda *a, **k: finding(2))
    first = cf.scripted_fingerprint("critique-x", [doc])
    monkeypatch.setattr(cf, "run_script_checks", lambda *a, **k: finding(3))
    assert cf.scripted_fingerprint("critique-x", [doc]) != first


def test_a_version_with_no_envelopes_cannot_be_carried() -> None:
    with pytest.raises(cf.CarryError, match="no committed envelope"):
        cf.measured_documents("critique-clarity", "9.9.9")
