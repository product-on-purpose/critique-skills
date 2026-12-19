"""Tests for bench/run_bench.py: grid planning, ground-truth isolation, the skill-lane transport,
envelope validity, and the baseline (postprocess) path.

No test in this file reaches a model. Every model call is a fake client object implementing the
same `client.messages.create(**kwargs) -> response` shape the transport does (response.content is
a list of objects carrying `.text`), matching this module's own `_response_text` helper. Tests
that could otherwise fall through to a real `claude` process patch the seam with `_forbid`.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path
from typing import Any, Callable

import pytest

import bench.run_bench as run_bench
from bench.baseline.postprocess import postprocess as baseline_postprocess
from bench.run_bench import (
    ArtifactRef,
    GridCell,
    JudgedLaneError,
    Tier,
    _response_text,
    call_baseline_lane,
    declared_skills,
    discover_skill_artifacts,
    execute_baseline_cell,
    execute_grid,
    format_grid,
    main,
    parse_skill_frontmatter,
    plan_grid,
    resolve_filter,
    resolve_tiers,
)
from contract.validate import validate_document

FIXED_TIMESTAMP = "2026-07-31T00:00:00Z"


def _now() -> str:
    return FIXED_TIMESTAMP


# ---------------------------------------------------------------------------
# Fakes: a client with the same shape client.messages.create(...) has
# ---------------------------------------------------------------------------


class FakeTextBlock:
    def __init__(self, text: str) -> None:
        self.type = "text"
        self.text = text


class FakeResponse:
    def __init__(self, text: str) -> None:
        self.content = [FakeTextBlock(text)]


class FakeMessages:
    def __init__(self, responses: list[FakeResponse]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> FakeResponse:
        self.calls.append(kwargs)
        return self._responses.pop(0)


def _forbid(name: str):
    """A stand-in that fails the test if called.

    A live-path test that accidentally reaches a real transport spawns real `claude` processes,
    which hangs the suite and costs tokens. That happened once while ADR 0030 was being
    implemented, because a test asserting the old ANTHROPIC_API_KEY precondition fell through to
    the run loop when the precondition changed. Patching the seams with this makes the same
    mistake fail fast and say so.
    """

    def _boom(*_args: Any, **_kwargs: Any):
        raise AssertionError(f"{name} must not be reached in this test; it would call a real model")

    return _boom


class FakeClient:
    def __init__(self, responses: list[FakeResponse]) -> None:
        self.messages = FakeMessages(responses)


# ---------------------------------------------------------------------------
# Corpus fixture: a small, hermetic (skill, artifact) corpus under tmp_path
# ---------------------------------------------------------------------------


def _write_corpus_artifact(corpus_dir: Path, domain: str, name: str, text: str, artifact_type: str = "markdown-prose") -> ArtifactRef:
    """Write a fake corpus artifact plus its manifest under `corpus_dir`. `manifest["artifact"]`
    is always recorded as "bench/corpus/<domain>/<name>.md", matching the real corpus's own
    convention: a caller that wants `_read_artifact(repo_root, ...)` to resolve it must pass
    `corpus_dir = repo_root / "bench" / "corpus"`.
    """
    import hashlib

    domain_dir = corpus_dir / domain
    domain_dir.mkdir(parents=True, exist_ok=True)
    artifact_path = domain_dir / f"{name}.md"
    artifact_path.write_text(text, encoding="utf-8", newline="\n")
    sha256 = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
    manifest = {
        "artifact": f"bench/corpus/{domain}/{name}.md",
        "artifact_sha256": sha256,
        "artifact_type": artifact_type,
        "defects": [],
    }
    (domain_dir / f"{name}.manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return ArtifactRef(domain=domain, path=manifest["artifact"], sha256=sha256, artifact_type=artifact_type)


def _write_fake_skill(repo_root: Path, skill: str, *, scripted: list[str], judged: list[str], version: str = "0.1.0") -> None:
    """A minimal, self-contained skills/<skill>/SKILL.md fixture, so tests that exercise
    load_skill_frontmatter / execute_grid never need to read the real repository's skills tree or
    write into it."""
    skill_dir = repo_root / "skills" / skill
    skill_dir.mkdir(parents=True, exist_ok=True)
    scripted_lines = "\n".join(f"    - {c}" for c in scripted) or "    - PLACEHOLDER"
    judged_lines = "\n".join(f"    - {c}" for c in judged) or "    - PLACEHOLDER"
    skill_md = (
        "---\n"
        f"name: {skill}\n"
        "metadata:\n"
        f"  version: {version}\n"
        "checks:\n"
        "  scripted:\n"
        f"{scripted_lines}\n"
        "  judged:\n"
        f"{judged_lines}\n"
        "---\n\n"
        f"# {skill}\n\nA fake skill fixture for bench/run_bench.py tests.\n"
    )
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")


# ---------------------------------------------------------------------------
# Grid planning
# ---------------------------------------------------------------------------


def test_discover_skill_artifacts_reads_manifests_sorted(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    ref_b = _write_corpus_artifact(corpus_dir, "toy", "toy-002", "Second.\n")
    ref_a = _write_corpus_artifact(corpus_dir, "toy", "toy-001", "First.\n")

    refs = discover_skill_artifacts(corpus_dir, "critique-toy")

    assert [r.path for r in refs] == [ref_a.path, ref_b.path]


def test_discover_skill_artifacts_missing_domain_is_empty(tmp_path: Path) -> None:
    assert discover_skill_artifacts(tmp_path / "corpus", "critique-nonexistent") == []


def test_plan_grid_size_matches_skills_times_artifacts_times_tiers_times_k_times_conditions(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "One.\n")
    _write_corpus_artifact(corpus_dir, "toy", "toy-002", "Two.\n")
    tiers = [Tier(alias="haiku", model_id="model-a"), Tier(alias="sonnet", model_id="model-b")]

    cells = plan_grid(["critique-toy"], tiers, k=3, corpus_dir=corpus_dir, out_dir=tmp_path / "runs")

    # 2 artifacts * 2 tiers * 3 k * 2 conditions (skill, baseline)
    assert len(cells) == 24
    assert sum(1 for c in cells if c.condition == "skill") == 12
    assert sum(1 for c in cells if c.condition == "baseline") == 12


def test_plan_grid_without_baseline_omits_baseline_cells(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "One.\n")
    tiers = [Tier(alias="haiku", model_id="model-a")]

    cells = plan_grid(["critique-toy"], tiers, k=5, corpus_dir=corpus_dir, out_dir=tmp_path / "runs", include_baseline=False)

    assert len(cells) == 5
    assert all(c.condition == "skill" for c in cells)


def test_plan_grid_output_paths_match_the_committed_evidence_layout(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    _write_corpus_artifact(corpus_dir, "clarity", "clarity-001", "Text.\n")
    tiers = [Tier(alias="haiku", model_id="model-a")]
    out_dir = tmp_path / "runs"

    cells = plan_grid(["critique-clarity"], tiers, k=1, corpus_dir=corpus_dir, out_dir=out_dir)

    skill_cell = next(c for c in cells if c.condition == "skill")
    baseline_cell = next(c for c in cells if c.condition == "baseline")
    assert skill_cell.out_path == out_dir / "critique-clarity" / "clarity-001" / "haiku-r1.json"
    assert baseline_cell.out_path == out_dir / "baseline" / "clarity" / "clarity-001" / "haiku-r1.json"
    assert baseline_cell.skill == "baseline-generic"


def test_format_grid_prints_one_line_per_cell_plus_a_summary(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "One.\n")
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=tmp_path / "runs")

    lines = format_grid(cells)

    assert lines[0].startswith("bench: 2 cell(s) planned")
    assert sum(1 for line in lines if "[skill]" in line) == 1
    assert sum(1 for line in lines if "[baseline]" in line) == 1
    assert "claude-haiku-4-5-20251001" in "\n".join(lines)


def test_resolve_tiers_blank_returns_every_pinned_tier() -> None:
    models = [{"alias": "haiku", "id": "claude-haiku-4-5-20251001"}, {"alias": "sonnet", "id": "claude-sonnet-5"}]
    assert resolve_tiers(models, "") == [Tier("haiku", "claude-haiku-4-5-20251001"), Tier("sonnet", "claude-sonnet-5")]


def test_resolve_tiers_filters_by_alias() -> None:
    models = [{"alias": "haiku", "id": "claude-haiku-4-5-20251001"}, {"alias": "sonnet", "id": "claude-sonnet-5"}]
    assert resolve_tiers(models, "sonnet") == [Tier("sonnet", "claude-sonnet-5")]


def test_resolve_tiers_unknown_alias_raises() -> None:
    models = [{"alias": "haiku", "id": "claude-haiku-4-5-20251001"}]
    with pytest.raises(ValueError, match="unknown tier alias"):
        resolve_tiers(models, "opus")


def test_declared_skills_and_resolve_filter_still_work() -> None:
    all_skills = declared_skills()
    assert "critique-clarity" in all_skills
    assert resolve_filter(all_skills, "critique-clarity") == ["critique-clarity"]
    assert resolve_filter(all_skills, "all") == all_skills
    assert resolve_filter(all_skills, "") == all_skills


# ---------------------------------------------------------------------------
# SKILL.md frontmatter parsing
# ---------------------------------------------------------------------------


def test_parse_skill_frontmatter_reads_judged_criteria_and_derives_rubrics_by_namespace() -> None:
    text = (
        "---\n"
        "name: critique-toy\n"
        "metadata:\n"
        "  version: 0.1.0\n"
        "checks:\n"
        "  scripted:\n"
        "    - TOY-ALPHA\n"
        "  judged:\n"
        "    - TOY-BETA\n"
        "    - TOY-GAMMA\n"
        "---\n\n# critique-toy\n"
    )
    frontmatter = parse_skill_frontmatter(text)
    assert frontmatter["judged"] == ["TOY-BETA", "TOY-GAMMA"]
    assert frontmatter["rubrics"] == ["TOY"]
    assert frontmatter["version"] == "0.1.0"


def test_parse_skill_frontmatter_derives_rubrics_from_criterion_namespace_not_rubric_sources_id() -> None:
    """critique-microcopy and critique-usability are the real-world case this guards: their
    rubric_sources[].id values ("NNG-EM", "NNG-HEURISTICS") are not the criterion namespace
    ("NNG") every finding's rubrics-cover-findings check actually needs."""
    text = (
        "---\n"
        "name: critique-microcopy\n"
        "metadata:\n"
        "  version: 0.1.0\n"
        "rubric_sources:\n"
        "  - id: NNG-EM\n"
        "checks:\n"
        "  scripted:\n"
        "    - NNG-EM-TIMING\n"
        "  judged:\n"
        "    - NNG-EM-PROXIMITY\n"
        "---\n\n# critique-microcopy\n"
    )
    frontmatter = parse_skill_frontmatter(text)
    assert frontmatter["rubrics"] == ["NNG"]


def test_parse_skill_frontmatter_without_a_version_raises_rather_than_guessing() -> None:
    """It used to default a missing version to "0.1.0". `skill_version` is part of every result's
    identity key, so after the move to metadata.version that default would have filed
    critique-accessibility 0.1.1's cells under 0.1.0 without an error."""
    base = "---\nname: critique-toy\n{version}checks:\n  scripted:\n    - TOY-ALPHA\n  judged:\n    - TOY-BETA\n---\n"
    with pytest.raises(ValueError, match="no metadata.version"):
        parse_skill_frontmatter(base.format(version=""))
    with pytest.raises(ValueError, match="top level"):
        parse_skill_frontmatter(base.format(version="version: 0.1.1\n"))
    assert parse_skill_frontmatter(base.format(version="metadata:\n  version: 0.1.1\n"))["version"] == "0.1.1"


def test_parse_skill_frontmatter_missing_block_raises() -> None:
    with pytest.raises(ValueError, match="frontmatter"):
        parse_skill_frontmatter("# no frontmatter here\n")


def test_load_skill_frontmatter_against_the_real_critique_clarity_skill() -> None:
    """What survives of build_judged_system_prompt(): the harness still needs the declared
    version and rubric namespaces to fill in an envelope's run block, but no longer assembles a
    judged-lane prompt, because the real skill now runs instead."""
    frontmatter = run_bench.load_skill_frontmatter("critique-clarity")

    assert frontmatter["version"]
    assert frontmatter["rubrics"] == ["PLAIN", "WILLIAMS"]
    assert frontmatter["judged"], "critique-clarity declares judged criteria"


# ---------------------------------------------------------------------------
# Baseline (postprocess) path
# ---------------------------------------------------------------------------


def test_call_baseline_lane_sends_prompt_txt_and_artifact_with_no_system_prompt() -> None:
    client = FakeClient([FakeResponse("No problems found.")])

    raw_text = call_baseline_lane(client, model_id="claude-sonnet-5", artifact_text="Document body.")

    assert raw_text == "No problems found."
    call = client.messages.calls[0]
    assert "system" not in call
    assert "Document body." in call["messages"][0]["content"]
    assert "critiquing a single document" in call["messages"][0]["content"]


def test_execute_baseline_cell_matches_calling_postprocess_directly(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "bench" / "corpus"
    artifact = _write_corpus_artifact(corpus_dir, "clarity", "clarity-001", "Body text.\n")
    cell = GridCell(
        condition="baseline",
        skill="baseline-generic",
        artifact=artifact,
        tier=Tier(alias="sonnet", model_id="claude-sonnet-5"),
        run_index=1,
        out_path=tmp_path / "out.json",
    )
    raw_response = "No problems found."
    client = FakeClient([FakeResponse(raw_response)])

    envelope, raw_text = execute_baseline_cell(cell, client=client, repo_root=tmp_path, max_tokens=1024, now_fn=_now)

    assert raw_text == raw_response
    expected = baseline_postprocess(
        raw_response, artifact=artifact.path, artifact_sha256=artifact.sha256, model="claude-sonnet-5", timestamp=FIXED_TIMESTAMP
    )
    assert envelope == expected
    result = validate_document(envelope)
    assert result.ok, result.errors


# ---------------------------------------------------------------------------
# execute_grid: the full pipeline, scripted and judged lanes both faked
# ---------------------------------------------------------------------------


def _toy_envelope_from_skill(criterion: str = "TOY-ALPHA", severity: int = 2) -> dict[str, Any]:
    """What the real skill returns now: a complete envelope, both lanes already merged and
    bounded by the skill itself. The `run` block is deliberately wrong here, because the harness
    overwrites it with provenance the skill is never told."""
    return {
        "run": {
            "skill": "critique-toy",
            "skill_version": "0.0.0",
            "contract_version": "1.0.0",
            "artifact": "toy-001.md",
            "artifact_sha256": "0" * 64,
            "model": "whatever-the-skill-thought",
            "timestamp": "2020-01-01T00:00:00Z",
            "rubrics": ["TOY"],
        },
        "findings": [
            {
                "id": "F-001",
                "criterion": criterion,
                "lane": "scripted",
                "severity": severity,
                "location": "p1",
                "evidence": "e",
                "violation": "v",
                "fix": "f",
                "confidence": "high",
            },
            {
                "id": "F-002",
                "criterion": "TOY-BETA",
                "lane": "judged",
                "severity": 1,
                "location": "p2",
                "evidence": "e2",
                "violation": "v2",
                "fix": "f2",
                "confidence": "medium",
            },
        ],
        "summary": {
            "by_severity": {str(i): (1 if i in (severity, 1) else 0) for i in range(5)}
            | ({"1": 2} if severity == 1 else {}),
            "gate": "pass",
            "severity_3_threshold": 0,
            "suppressed_count": 0,
        },
    }


def test_execute_grid_writes_a_contract_valid_envelope_per_cell_and_a_raw_txt_for_baseline(tmp_path: Path) -> None:
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    out_dir = tmp_path / "runs"
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=out_dir)

    client = FakeClient(
        [
            FakeResponse(json.dumps(_toy_envelope_from_skill())),  # skill cell
            FakeResponse("No problems found."),  # baseline cell
        ]
    )

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert all(r.ok for r in results), [r.detail for r in results if not r.ok]
    skill_path = out_dir / "critique-toy" / "toy-001" / "haiku-r1.json"
    baseline_path = out_dir / "baseline" / "toy" / "toy-001" / "haiku-r1.json"
    assert skill_path.is_file()
    assert baseline_path.is_file()
    assert baseline_path.with_name(baseline_path.name + ".raw.txt").is_file()
    assert not skill_path.with_name(skill_path.name + ".raw.txt").exists()

    skill_envelope = json.loads(skill_path.read_text(encoding="utf-8"))
    result = validate_document(skill_envelope)
    assert result.ok, result.errors
    assert skill_envelope["findings"][0]["criterion"] == "TOY-ALPHA"
    # The harness's provenance replaced the skill's placeholder run block.
    assert skill_envelope["run"]["artifact"] == "bench/corpus/toy/toy-001.md"
    assert skill_envelope["run"]["model"] == "claude-haiku-4-5-20251001"
    assert skill_envelope["run"]["timestamp"] == FIXED_TIMESTAMP


def test_execute_grid_a_failed_cell_does_not_stop_the_rest(tmp_path: Path) -> None:
    """A skill that cannot produce an envelope fails its own cell only. The baseline cell behind
    it must still run: a harness that aborts on the first bad cell throws away every good run."""
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    out_dir = tmp_path / "runs"
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=out_dir)

    client = FakeClient(
        # The skill cell is attempted SKILL_RUN_ATTEMPTS times before it is given up on, because a
        # missing envelope is usually a non-final response rather than a refusal.
        [FakeResponse("I could not read that file, sorry.")] * run_bench.SKILL_RUN_ATTEMPTS
        + [FakeResponse("No problems found.")]  # baseline cell
    )

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    by_condition = {r.cell.condition: r for r in results}
    assert by_condition["skill"].ok is False
    assert "envelope" in by_condition["skill"].detail
    assert by_condition["baseline"].ok is True
    assert not (out_dir / "critique-toy" / "toy-001" / "haiku-r1.json").exists()
    # The last response is kept, so a non-final or refused response can be read back later.
    refused = run_bench.refused_text_path(out_dir / "critique-toy" / "toy-001" / "haiku-r1.json")
    assert "I could not read that file, sorry." in refused.read_text(encoding="utf-8")


def test_execute_grid_keeps_the_response_of_a_refused_scripted_only_cell(tmp_path: Path) -> None:
    """Four cells in bench-2026-10-28 were refused as scripted-only and kept nothing, so "the
    critic judged and missed" could not be told from "the critic never judged". The refused cell
    must still write no envelope, but its response text, narration included, must survive."""
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    manifest_path = corpus_dir / "toy" / "toy-001.manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["defects"] = [{"criterion": "TOY-BETA"}]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    out_dir = tmp_path / "runs"
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = [c for c in plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=out_dir) if c.condition == "skill"]
    scripted_only = _toy_envelope_from_skill()
    scripted_only["findings"] = [f for f in scripted_only["findings"] if f["lane"] == "scripted"]
    response = "The judged sweep found nothing to report.\n" + json.dumps(scripted_only)
    client = FakeClient([FakeResponse(response)])

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert [r.ok for r in results] == [False]
    assert "no judged-lane finding" in results[0].detail
    skill_path = out_dir / "critique-toy" / "toy-001" / "haiku-r1.json"
    assert not skill_path.exists()
    text = run_bench.refused_text_path(skill_path).read_text(encoding="utf-8")
    assert text.startswith("critique-toy: the envelope carries no judged-lane finding")
    assert "The judged sweep found nothing to report." in text
    assert '"TOY-ALPHA"' in text


def test_execute_grid_keeps_the_response_of_a_contract_invalid_cell(tmp_path: Path) -> None:
    """E77: dispatch 41741268703 lost clarity-002 repetition 5 to a histogram that did not add up,
    and kept no text, because the contract check raised an error that carried none. The cell must
    still write no envelope, and its response text must survive beside the path it never got."""
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    out_dir = tmp_path / "runs"
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=out_dir, include_baseline=False)
    invalid = _toy_envelope_from_skill()
    invalid["summary"]["suppressed_count"] = 5  # the histogram no longer adds up
    response = "Merged both lanes.\n" + json.dumps(invalid)
    client = FakeClient([FakeResponse(response)])

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert [r.ok for r in results] == [False]
    assert "not contract-valid" in results[0].detail
    skill_path = out_dir / "critique-toy" / "toy-001" / "haiku-r1.json"
    assert not skill_path.exists()
    text = run_bench.refused_text_path(skill_path).read_text(encoding="utf-8")
    assert text.startswith("assembled envelope is not contract-valid")
    assert "Merged both lanes." in text
    assert '"suppressed_count": 5' in text


def _one_skill_cell(tmp_path: Path) -> list[GridCell]:
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    return plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=tmp_path / "runs", include_baseline=False)


def test_execute_grid_records_a_first_attempt_success_as_one(tmp_path: Path) -> None:
    """E81: every skill cell's attempt count is kept, including the ordinary case."""
    cells = _one_skill_cell(tmp_path)
    client = FakeClient([FakeResponse(json.dumps(_toy_envelope_from_skill()))])

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert [(r.ok, r.attempts) for r in results] == [(True, 1)]
    assert run_bench.attempts_path(cells[0].out_path).read_text(encoding="utf-8") == "1\n"


def test_execute_grid_records_a_cell_that_needed_a_retry(tmp_path: Path) -> None:
    """E81: a cell that succeeds on its second attempt was indistinguishable from a first-attempt
    success, so a fix that made a skill finish more reliably could not be measured."""
    cells = _one_skill_cell(tmp_path)
    client = FakeClient(
        [FakeResponse("Still running in the background."), FakeResponse(json.dumps(_toy_envelope_from_skill()))]
    )

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert [(r.ok, r.attempts) for r in results] == [(True, 2)]
    assert cells[0].out_path.is_file()
    assert run_bench.attempts_path(cells[0].out_path).read_text(encoding="utf-8") == "2\n"


def test_execute_grid_records_the_full_budget_for_a_cell_that_never_finished(tmp_path: Path) -> None:
    cells = _one_skill_cell(tmp_path)
    client = FakeClient([FakeResponse("Still running.")] * run_bench.SKILL_RUN_ATTEMPTS)

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert [(r.ok, r.attempts) for r in results] == [(False, run_bench.SKILL_RUN_ATTEMPTS)]
    assert not cells[0].out_path.exists()
    assert run_bench.refused_text_path(cells[0].out_path).is_file()
    count = run_bench.attempts_path(cells[0].out_path).read_text(encoding="utf-8")
    assert count == f"{run_bench.SKILL_RUN_ATTEMPTS}\n"


def test_a_baseline_cell_records_no_attempt_count(tmp_path: Path) -> None:
    """The baseline is one API-shaped call with no retry loop, so a count of 1 would be invented."""
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = [c for c in plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=tmp_path / "runs") if c.condition == "baseline"]
    client = FakeClient([FakeResponse("No problems found.")])

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert [(r.ok, r.attempts) for r in results] == [(True, None)]
    assert not run_bench.attempts_path(cells[0].out_path).exists()


def test_attempt_summary_counts_calls_and_retried_cells_per_skill(tmp_path: Path) -> None:
    cells = _one_skill_cell(tmp_path)
    cell = cells[0]
    results = [
        run_bench.CellResult(cell=cell, ok=True, attempts=1),
        run_bench.CellResult(cell=cell, ok=True, attempts=2),
        run_bench.CellResult(cell=cell, ok=False, attempts=3),
        run_bench.CellResult(cell=cell, ok=False, attempts=None),
    ]

    assert run_bench.attempt_summary(results) == [
        "attempts critique-toy: 6 call(s) for 3 cell(s), 2 cell(s) needed more than one"
    ]


def test_an_attempt_count_is_invisible_to_every_envelope_reader(tmp_path: Path) -> None:
    from bench.metrics.__main__ import _discover_envelopes
    from contract.validate_envelopes import find_envelope_files

    count = run_bench.attempts_path(tmp_path / "critique-toy" / "toy-001" / "haiku-r1.json")
    count.parent.mkdir(parents=True)
    count.write_text("2\n", encoding="utf-8")

    assert not count.name.endswith(".json")
    assert find_envelope_files(tmp_path) == []
    assert _discover_envelopes(tmp_path) == []


def test_a_refused_cells_text_names_no_local_path(tmp_path: Path) -> None:
    """The text is committed to a public repository, and the run narrates from a staging
    directory that, on a workstation, sits under the user's home directory."""
    staging = tmp_path / "home" / "someone" / "tmp" / "stage-1"
    home = tmp_path / "home" / "someone"
    text = f"Reading {staging / 'toy-001.md'} and {staging.as_posix()}/x, then {home / 'notes'}."

    scrubbed = run_bench._scrub_paths(text, {staging: "<staging>", home: "<home>"})

    assert str(tmp_path) not in scrubbed and tmp_path.as_posix() not in scrubbed
    assert "<staging>" in scrubbed and "<home>" in scrubbed


def test_a_refused_cells_text_is_invisible_to_every_envelope_reader(tmp_path: Path) -> None:
    """The scorer and the envelope validator both discover by *.json, so the refused text must
    never end in .json, or a refused run would be scored as though it were complete."""
    from bench.metrics.__main__ import _discover_envelopes
    from contract.validate_envelopes import find_envelope_files

    refused = run_bench.refused_text_path(tmp_path / "critique-toy" / "toy-001" / "haiku-r1.json")
    refused.parent.mkdir(parents=True)
    refused.write_text(json.dumps(_toy_envelope_from_skill()), encoding="utf-8")

    assert not refused.name.endswith(".json")
    assert find_envelope_files(tmp_path) == []
    assert _discover_envelopes(tmp_path) == []


def test_execute_grid_rejects_an_artifact_whose_bytes_do_not_match_the_manifest_sha256(tmp_path: Path) -> None:
    """The sha256 guard moved into staging, which is where the artifact is now read. A run
    against different bytes is not a reproduction of anything."""
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    artifact_ref = _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    # Corrupt the artifact bytes on disk after the manifest recorded their hash.
    (tmp_path / artifact_ref.path).write_text("Tampered.\n", encoding="utf-8", newline="\n")
    out_dir = tmp_path / "runs"
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = plan_grid(["critique-toy"], tiers, k=1, corpus_dir=corpus_dir, out_dir=out_dir, include_baseline=False)

    # Empty: the cell must fail before it reaches a model at all.
    client = FakeClient([])

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now)

    assert len(results) == 1
    assert results[0].ok is False
    assert "sha256" in results[0].detail


# ---------------------------------------------------------------------------
# CLI: main()
# ---------------------------------------------------------------------------


def test_main_dry_run_needs_no_api_key_and_prints_the_planned_grid(monkeypatch, capsys) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--dry-run"])

    assert exit_code == 0
    out = capsys.readouterr().out
    assert "cell(s) planned" in out
    assert "[skill] critique-clarity" in out
    assert "[baseline]" in out


def test_main_dry_run_needs_neither_a_key_nor_the_cli(monkeypatch, capsys) -> None:
    """--dry-run stays secretless and dependency-light: no API key, and not even the Claude Code
    CLI, because it plans the grid without reaching a model at all (S-07 AC-3)."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    # Fail the run loudly if anything tries to reach a model or probe for the CLI.
    monkeypatch.setattr(run_bench, "_client_factory", _forbid("_client_factory"))
    monkeypatch.setattr(run_bench, "_check_claude_cli", _forbid("_check_claude_cli"))

    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--dry-run"])

    assert exit_code == 0


def test_main_rejects_k_below_one(capsys) -> None:
    exit_code = main(["--k", "0", "--dry-run"])

    assert exit_code == 2
    assert "--k must be at least 1" in capsys.readouterr().err


def test_main_rejects_an_unknown_tier_alias(capsys) -> None:
    exit_code = main(["--tiers", "opus", "--dry-run"])

    assert exit_code == 2
    assert "unknown tier alias" in capsys.readouterr().err


def test_main_live_without_the_cli_fails_loudly_and_names_the_remedy(monkeypatch, capsys) -> None:
    """A live run needs the Claude Code CLI, not an API key (ADR 0030). Absent it, the run must
    stop before planning anything and say what to do, rather than failing at the first model call.
    """
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(
        run_bench, "_check_claude_cli", lambda *a, **k: "the 'claude' CLI is required and is not on PATH."
    )
    monkeypatch.setattr(run_bench, "_client_factory", _forbid("_client_factory"))

    exit_code = main(["--skills", "critique-clarity", "--k", "1"])

    err = capsys.readouterr().err
    assert exit_code == 1
    assert "'claude' CLI is required" in err
    assert "ANTHROPIC_API_KEY" not in err, "the harness must not ask for an API key any more"


def test_main_live_with_no_matching_skills_does_nothing(tmp_path, monkeypatch, capsys) -> None:
    monkeypatch.setattr(run_bench, "_check_claude_cli", lambda *a, **k: None)
    monkeypatch.setattr(run_bench, "_client_factory", _forbid("_client_factory"))

    # A fresh --out-dir, because the default is the committed evidence directory and the
    # immutability guard would (correctly) refuse it. This test is about skill filtering.
    exit_code = main(["--skills", "no-such-skill", "--k", "1", "--out-dir", str(tmp_path / "runs")])

    assert exit_code == 0
    assert "nothing to do" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# The immutability guard
# ---------------------------------------------------------------------------


def test_a_live_run_refuses_to_write_over_committed_evidence(tmp_path, monkeypatch, capsys) -> None:
    """bench/results/runs*/ is immutable evidence, and the default --out-dir pointed straight at it.

    On 2026-08-08 a unit test whose precondition had changed fell through to the live path with
    default arguments and overwrote nine committed baseline envelopes. They were restored from git,
    but nothing had stopped it, and the published figures are recomputed from those files.
    """
    populated = tmp_path / "runs"
    (populated / "critique-clarity" / "clarity-001").mkdir(parents=True)
    (populated / "critique-clarity" / "clarity-001" / "haiku-r1.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr(run_bench, "_check_claude_cli", lambda *a, **k: None)
    monkeypatch.setattr(run_bench, "_client_factory", _forbid("_client_factory"))

    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--out-dir", str(populated)])

    err = capsys.readouterr().err
    assert exit_code == 1
    assert "already contains 1 envelope" in err
    assert "immutable measurement evidence" in err


def test_a_live_run_accepts_a_fresh_out_dir(tmp_path, monkeypatch, capsys) -> None:
    """The guard must not make a legitimate re-measurement awkward: an empty or absent
    directory needs no ceremony."""
    monkeypatch.setattr(run_bench, "_check_claude_cli", lambda *a, **k: None)
    monkeypatch.setattr(run_bench, "_client_factory", _forbid("_client_factory"))

    # No matching skill, so the run stops before any model call; the guard must not fire first.
    exit_code = main(["--skills", "no-such-skill", "--k", "1", "--out-dir", str(tmp_path / "fresh")])

    assert exit_code == 0
    assert "nothing to do" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Ground-truth isolation: staging an artifact away from its manifest
# ---------------------------------------------------------------------------
#
# These matter more than they look. Until the fidelity half of ADR 0030, the judged lane read the
# artifact's TEXT and inlined it into a prompt, so the model had no filesystem and the corpus layout
# was irrelevant. Running the REAL skill through `claude --plugin-dir` changes that: the critic
# declares Read and Bash, and the skill's own protocol tells it to run `scripts/checks.py <artifact>`
# against a real path. `bench/corpus/<domain>/<id>.manifest.json` is the complete seeded-defect
# answer key, and it sits directly beside `<id>.md`.
#
# bench/generator/README.md's leak rule already covers artifact content and path naming, on the
# stated grounds that "the artifact path is handed to the skill under test". It does not cover a
# sibling answer key, because nothing could read one until now.


def _corpus_with_manifest(tmp_path: Path, *, defects: list[dict] | None = None) -> tuple[Path, ArtifactRef]:
    """A miniature corpus laid out the way bench/corpus/ actually is: artifact and answer key
    side by side in one directory.

    Pass `defects=[]` for a clean control artifact, which is the shape `clarity-004` has in the
    real corpus and the shape that broke the judged-lane check.
    """
    corpus = tmp_path / "bench" / "corpus" / "clarity"
    corpus.mkdir(parents=True)
    # write_bytes, not write_text: on Windows write_text translates \n to \r\n, and the real corpus
    # is LF on disk (.gitattributes enforces it, after every recorded example hash was once wrong
    # for exactly this reason). The manifest sha256 is over the bytes, so the fixture must match.
    body = b"# Home-Office Equipment Stipend Policy\n\nEligibility is described below.\n"
    (corpus / "clarity-001.md").write_bytes(body)
    if defects is None:
        defects = [{"criterion": "PLAIN-DOUBLE-NEGATIVE", "severity_expected": 2}]
    (corpus / "clarity-001.manifest.json").write_bytes(json.dumps({"defects": defects}).encode("utf-8"))

    artifact = ArtifactRef(
        domain="clarity",
        path="bench/corpus/clarity/clarity-001.md",
        sha256=hashlib.sha256(body).hexdigest(),
        artifact_type="markdown-prose",
        # Derived from the manifest just written rather than restated, so the fixture cannot claim
        # an artifact plants something its own answer key does not.
        planted_criteria=tuple(sorted({d["criterion"] for d in defects})),
    )
    return corpus, artifact


def test_staged_artifact_directory_holds_the_artifact_and_nothing_else(tmp_path) -> None:
    """The seeded-defect manifest must not be reachable from the staged artifact's directory.

    Without this, a judged lane running the real skill could read the answer key it is being
    measured against, and every score it produced would be worthless.
    """
    _, artifact = _corpus_with_manifest(tmp_path)

    with run_bench.staged_artifact(artifact, repo_root=tmp_path) as staged:
        siblings = sorted(p.name for p in staged.parent.iterdir())

    assert siblings == ["clarity-001.md"], f"staged directory leaked {siblings}"


def test_staged_artifact_is_byte_identical_to_the_corpus_copy(tmp_path) -> None:
    """A run against different bytes is not a reproduction of anything, so staging must not
    normalise line endings or re-encode. The manifest sha256 is checked against the staged file."""
    corpus, artifact = _corpus_with_manifest(tmp_path)

    with run_bench.staged_artifact(artifact, repo_root=tmp_path) as staged:
        assert staged.read_bytes() == (corpus / "clarity-001.md").read_bytes()


def test_staged_artifact_keeps_the_opaque_corpus_filename(tmp_path) -> None:
    """Corpus ids are opaque sequential slugs precisely because the path reaches the skill
    (bench/generator/README.md, leak rule 4), so the real filename is safe and keeping it means
    a failing cell can be traced back to its artifact."""
    _, artifact = _corpus_with_manifest(tmp_path)

    with run_bench.staged_artifact(artifact, repo_root=tmp_path) as staged:
        assert staged.name == "clarity-001.md"


def test_staged_artifact_is_removed_on_exit(tmp_path) -> None:
    """A k=5 grid over six skills stages hundreds of copies; leaving them behind fills the disk."""
    _, artifact = _corpus_with_manifest(tmp_path)

    with run_bench.staged_artifact(artifact, repo_root=tmp_path) as staged:
        staged_dir = staged.parent
        assert staged_dir.exists()

    assert not staged_dir.exists()


def test_staged_artifact_rejects_bytes_that_do_not_match_the_manifest(tmp_path) -> None:
    """The existing _read_artifact sha256 guard must survive the rewrite: staging is where the
    artifact is now read, so it is where the check has to happen."""
    corpus, artifact = _corpus_with_manifest(tmp_path)
    (corpus / "clarity-001.md").write_text("tampered\n", encoding="utf-8")

    with pytest.raises(RuntimeError, match="does not match manifest"):
        with run_bench.staged_artifact(artifact, repo_root=tmp_path):
            pass


# ---------------------------------------------------------------------------
# Transport: the two constraints ADR 0030 says are easiest to break by accident
# ---------------------------------------------------------------------------


class _FakeProc:
    def __init__(self, stdout: str = "{}", returncode: int = 0) -> None:
        self.stdout = stdout
        self.stderr = ""
        self.returncode = returncode


def _capture_claude_calls(monkeypatch, stdout: str = "{}") -> list[dict[str, Any]]:
    """Record every subprocess invocation the transport makes, without running one."""
    calls: list[dict[str, Any]] = []

    def _fake_run(argv, **kwargs):
        calls.append({"argv": list(argv), **kwargs})
        return _FakeProc(stdout=stdout)

    monkeypatch.setattr(run_bench.subprocess, "run", _fake_run)
    return calls


def test_transport_passes_plugin_dir_model_and_cwd_and_never_bare(tmp_path, monkeypatch) -> None:
    """ADR 0030 names both failure modes explicitly.

    `--bare` reads "strictly ANTHROPIC_API_KEY or apiKeyHelper (OAuth and keychain are never
    read)", so passing it silently reintroduces the API key this whole ADR exists to delete.
    Omitting `--model` makes the run inherit whatever model the caller happens to be using, which
    measures nothing reproducible. Both were comments until now.
    """
    calls = _capture_claude_calls(monkeypatch)

    run_bench._ClaudeCodeMessages().create(
        model="claude-haiku-4-5-20251001",
        messages=[{"role": "user", "content": "critique ./clarity-001.md"}],
        plugin_dir=tmp_path / "repo",
        cwd=tmp_path / "staged",
    )

    argv = calls[0]["argv"]
    assert "--bare" not in argv, "--bare silently reintroduces ANTHROPIC_API_KEY"
    assert argv[argv.index("--model") + 1] == "claude-haiku-4-5-20251001"
    assert argv[argv.index("--plugin-dir") + 1] == str(tmp_path / "repo")
    assert calls[0]["cwd"] == str(tmp_path / "staged")


def test_transport_isolates_the_run_from_the_operators_own_configuration(tmp_path, monkeypatch) -> None:
    """Measured 2026-08-09: without these flags a nested run offered 97 skills, the six under test
    plus 91 from the operator's ambient configuration, and a full skill run never finished.

    `--plugin-dir` adds a plugin; it does not isolate an environment. Without isolation two
    operators are not running the same benchmark, and nothing in the envelope records which
    configuration produced it. With `--setting-sources ""` and `--strict-mcp-config` the same probe
    offered 18, all of them the CLI's own built-ins plus the plugin under test, and the run
    completed in about two minutes.
    """
    calls = _capture_claude_calls(monkeypatch)

    run_bench._ClaudeCodeMessages().create(
        model="claude-haiku-4-5-20251001",
        messages=[{"role": "user", "content": "critique ./clarity-001.md"}],
        plugin_dir=tmp_path / "repo",
        cwd=tmp_path,
    )

    argv = calls[0]["argv"]
    assert argv[argv.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in argv


def test_transport_grants_no_write_or_edit_tool_and_no_permission_bypass(tmp_path, monkeypatch) -> None:
    """The allowlist withholds `Write` and `Edit` and never passes a permissions bypass, matching
    what SECURITY.md says about the critic. It was measured sufficient for a real run: the same
    artifact produced 9 findings across both lanes under it.

    It is NOT a sandbox, and this test deliberately does not claim to be one. `Bash` is on the
    allowlist because the skill's protocol requires it, and `Bash` can write. Observed on
    2026-08-09: a probe run left a copy of the staged artifact inside
    `skills/critique-clarity/`, which the conformance gate then flagged as an un-inventoried file.
    So this asserts the two things the flags do control, and the ADR records the residual: a
    benchmark run can still write through `Bash`, and the repository under measurement is not
    protected from it by tool choice alone.
    """
    calls = _capture_claude_calls(monkeypatch)

    run_bench._ClaudeCodeMessages().create(
        model="claude-haiku-4-5-20251001",
        messages=[{"role": "user", "content": "critique ./clarity-001.md"}],
        plugin_dir=tmp_path / "repo",
        cwd=tmp_path,
    )

    argv = calls[0]["argv"]
    allowed = argv[argv.index("--allowedTools") + 1]
    assert "Read" in allowed and "Bash" in allowed
    assert "Write" not in allowed
    assert "Edit" not in allowed
    assert "--permission-mode" not in argv
    assert "--dangerously-skip-permissions" not in argv


def test_transport_omits_plugin_dir_for_the_frozen_baseline_lane(monkeypatch) -> None:
    """The baseline condition is frozen: a generic prompt with no skill and no plugin loaded.
    Loading the plugin for it would make the baseline stop being a baseline."""
    calls = _capture_claude_calls(monkeypatch)

    run_bench._ClaudeCodeMessages().create(
        model="claude-haiku-4-5-20251001",
        messages=[{"role": "user", "content": "review this"}],
    )

    argv = calls[0]["argv"]
    assert "--plugin-dir" not in argv
    assert argv[argv.index("--model") + 1] == "claude-haiku-4-5-20251001"


# ---------------------------------------------------------------------------
# The judged lane, running the real skill instead of a reimplementation of it
# ---------------------------------------------------------------------------


_ENVELOPE_FROM_SKILL = {
    "run": {
        "skill": "critique-clarity",
        "skill_version": "0.1.0",
        "contract_version": "1.0.0",
        "artifact": "clarity-001.md",
        "artifact_sha256": "0" * 64,
        "model": "whatever-the-skill-thought",
        "timestamp": "2020-01-01T00:00:00Z",
        "rubrics": ["PLAIN"],
    },
    "findings": [
        {
            "id": "F-001",
            "criterion": "PLAIN-DOUBLE-NEGATIVE",
            "severity": 2,
            "location": "Eligibility, second paragraph",
            "evidence": "not uncommon",
            "violation": "Two negation markers in one clause.",
            "fix": "State it positively.",
            "lane": "scripted",
            "confidence": "high",
        },
        # A real envelope carries both lanes, because the skill runs both. A fixture with only one
        # would not survive the both-lanes check, and should not: that check exists precisely
        # because a scripted-only envelope looks identical to a complete one.
        {
            "id": "F-002",
            "criterion": "PLAIN-AUDIENCE",
            "severity": 1,
            "location": "Program Overview, first paragraph",
            "evidence": "eligible participants may elect to avail themselves",
            "violation": "Written for an internal reader, not the employee it addresses.",
            "fix": "Address the reader directly.",
            "lane": "judged",
            "confidence": "medium",
        },
    ],
    "summary": {
        "by_severity": {"0": 0, "1": 1, "2": 1, "3": 0, "4": 0},
        "gate": "pass",
        "severity_3_threshold": 0,
        "suppressed_count": 0,
    },
}


def test_skill_lane_returns_the_envelope_the_skill_emitted(monkeypatch, tmp_path) -> None:
    """The point of the fidelity half: the harness stops assembling findings and merely
    transports the envelope the real skill produced."""
    _capture_claude_calls(monkeypatch, stdout=json.dumps(_ENVELOPE_FROM_SKILL))

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    assert envelope["findings"][0]["criterion"] == "PLAIN-DOUBLE-NEGATIVE"
    assert envelope["summary"]["gate"] == "pass"


def test_skill_lane_accepts_a_fenced_envelope(monkeypatch, tmp_path) -> None:
    """Models wrap JSON in a code fence regardless of instruction. The old judged lane already
    stripped fences, and dropping that would turn a formatting habit into a failed cell."""
    fenced = "```json\n" + json.dumps(_ENVELOPE_FROM_SKILL) + "\n```"
    _capture_claude_calls(monkeypatch, stdout=fenced)

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    assert envelope["findings"][0]["severity"] == 2


def test_skill_lane_extracts_the_envelope_from_a_narrated_run(monkeypatch, tmp_path) -> None:
    """A real skill run narrates its protocol and then emits the envelope, so stdout is not one
    JSON object however firmly the instruction asks for one.

    Measured against the pinned haiku tier on 2026-08-09: 7403 bytes of stdout, opening with
    "Now I'll perform the judged criterion sweep" and four passes of commentary before the
    envelope arrived, fenced, at the end. Requiring the whole response to parse would have thrown
    away a complete, contract-valid run with findings in both lanes.
    """
    narrated = (
        "Now I'll perform the judged criterion sweep.\n\n"
        "**Pass 1: Inventory**\nSections: Program Overview, Eligibility.\n"
        'Here is an interim thought with a brace: {"not": "the envelope"}\n\n'
        "```json\n" + json.dumps(_ENVELOPE_FROM_SKILL) + "\n```\n"
    )
    _capture_claude_calls(monkeypatch, stdout=narrated)

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    assert envelope["findings"][0]["criterion"] == "PLAIN-DOUBLE-NEGATIVE"
    assert envelope["summary"]["gate"] == "pass"


def test_skill_lane_ignores_earlier_json_that_is_not_an_envelope(monkeypatch, tmp_path) -> None:
    """The scripted lane's own output is often echoed mid-run. Picking the first JSON object
    would capture that instead of the final merged envelope."""
    narrated = (
        'Running the scripted lane: {"findings": [], "note": "scripted only"}\n\n'
        "Now the merged envelope:\n" + json.dumps(_ENVELOPE_FROM_SKILL) + "\n"
    )
    _capture_claude_calls(monkeypatch, stdout=narrated)

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    assert envelope["findings"], "took the empty scripted echo instead of the final envelope"
    assert envelope["run"]["skill"] == "critique-clarity"


def test_skill_lane_rejects_a_response_that_is_not_an_envelope(monkeypatch, tmp_path) -> None:
    """A cell that cannot produce an envelope must fail loudly and be recorded as a failed cell,
    never written as a partial or invented one."""
    _capture_claude_calls(monkeypatch, stdout="I had trouble reading that file, sorry.")

    with pytest.raises(JudgedLaneError):
        run_bench.call_skill_lane(
            run_bench.ClaudeCodeClient(),
            model_id="claude-haiku-4-5-20251001",
            skill="critique-clarity",
            staged_path=tmp_path / "clarity-001.md",
            repo_root=tmp_path,
        )


def test_skill_lane_names_the_skill_and_the_staged_file_in_its_prompt(monkeypatch, tmp_path) -> None:
    """The instruction must name the skill (so the right one runs) and the staged filename (so
    the corpus path, and therefore the sibling manifest, is never mentioned)."""
    calls = _capture_claude_calls(monkeypatch, stdout=json.dumps(_ENVELOPE_FROM_SKILL))

    run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "staged" / "clarity-001.md",
        repo_root=tmp_path,
    )

    prompt = calls[0]["input"]
    assert "critique-clarity" in prompt
    assert "clarity-001.md" in prompt
    assert "bench/corpus" not in prompt, "the corpus path must never reach the skill"


# ---------------------------------------------------------------------------
# Transport-class repair, protocol-class failure
# ---------------------------------------------------------------------------
#
# The line these draw: a repair that cannot change WHAT WAS FOUND is transport, and the harness may
# make it. A repair that recomputes the measurement is protocol, and the harness must not, because
# that is the second definition of the critique protocol ADR 0030 deleted.
#
# Stripping a code fence, extracting an envelope from narration, and normalising house-style
# punctuation are transport. Merging lanes, ranking, bounding, building the histogram and deciding
# the gate are protocol. `_sanitize_prose` was deleted with the protocol logic because it sat next
# to it, but it belongs on the transport side, and bench/baseline/postprocess.py still applies it to
# the baseline lane. Leaving it deleted for the skill alone made the comparison unfair in the
# baseline's favour.

_EM_DASH = chr(0x2014)
_EN_DASH = chr(0x2013)


def _skill_envelope_with(**finding_overrides: Any) -> dict[str, Any]:
    env = json.loads(json.dumps(_ENVELOPE_FROM_SKILL))
    env["findings"][0].update(finding_overrides)
    return env


def test_skill_prose_is_normalised_the_same_way_the_baseline_lane_normalises_it(monkeypatch, tmp_path) -> None:
    """A stray em dash cost a whole cell on 2026-08-09 while the baseline's identical slip was
    silently repaired, which biases "skill beats generic prompt" against the skill.

    bench/baseline/postprocess.py states the policy this follows: the model "was never told this
    rule, so this function enforces it on its behalf rather than letting a stray dash turn a whole
    envelope contract-invalid".
    """
    violation = f"The section addresses two readers{_EM_DASH}employee and staff{_EN_DASH}at once."
    _capture_claude_calls(monkeypatch, stdout=json.dumps(_skill_envelope_with(violation=violation)))

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    got = envelope["findings"][0]["violation"]
    assert _EM_DASH not in got and _EN_DASH not in got
    assert "two readers - employee" in got


def test_skill_prose_normalisation_truncates_to_the_schema_maximum(monkeypatch, tmp_path) -> None:
    """A truncated but contract-valid envelope is preferred to a faithful but invalid one, which is
    the rule the baseline postprocessor already states for itself."""
    _capture_claude_calls(monkeypatch, stdout=json.dumps(_skill_envelope_with(fix="x" * 1500)))

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    assert len(envelope["findings"][0]["fix"]) == 1000


def test_a_bad_histogram_is_still_a_failed_cell(tmp_path) -> None:
    """Protocol, not transport. Recomputing the summary would put the harness back in the business
    of measuring, which is exactly what ADR 0030 deleted; the old lane's envelopes were valid by
    construction precisely because the harness built this itself."""
    _, artifact = _corpus_with_manifest(tmp_path)
    broken = json.loads(json.dumps(_ENVELOPE_FROM_SKILL))
    broken["summary"]["by_severity"] = {"0": 0, "1": 0, "2": 9, "3": 0, "4": 0}
    broken["summary"]["suppressed_count"] = 2
    client = FakeClient([FakeResponse(json.dumps(broken))])

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=client,
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )

    assert not validate_document(envelope).ok, "the harness must not repair a protocol-class error"


# ---------------------------------------------------------------------------
# Non-final responses, and the both-lanes assertion
# ---------------------------------------------------------------------------


def test_a_promise_instead_of_a_result_is_retried(monkeypatch, tmp_path) -> None:
    """Measured 2026-08-09: a cell returned "The critique-critic agent is running in the background
    to evaluate clarity-001.md. I'll output the final run envelope when it completes."

    In a one-shot `-p` run there is no "when it completes". That is the skill's delegation pattern
    meeting non-interactive mode, not the tier failing the critique, so it is retried rather than
    scored.
    """
    calls = _capture_claude_calls(monkeypatch, stdout="The agent is running in the background.")
    responses = iter(
        [
            "The critique-critic agent is running in the background. I'll output the envelope when it completes.",
            json.dumps(_ENVELOPE_FROM_SKILL),
        ]
    )

    def _fake_run(argv, **kwargs):
        calls.append({"argv": list(argv), **kwargs})
        return _FakeProc(stdout=next(responses))

    monkeypatch.setattr(run_bench.subprocess, "run", _fake_run)

    envelope = run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
    )

    assert envelope["findings"][0]["criterion"] == "PLAIN-DOUBLE-NEGATIVE"
    assert len(calls) == 2, "the first attempt should have been retried, not scored"


def test_a_persistent_non_final_response_fails_the_cell(monkeypatch, tmp_path) -> None:
    """Retrying forever would hide a systematic problem behind cost. The budget is bounded and the
    cell fails when it is spent."""
    calls = _capture_claude_calls(monkeypatch, stdout="Still working on it in the background.")

    with pytest.raises(JudgedLaneError):
        run_bench.call_skill_lane(
            run_bench.ClaudeCodeClient(),
            model_id="claude-haiku-4-5-20251001",
            skill="critique-clarity",
            staged_path=tmp_path / "clarity-001.md",
            repo_root=tmp_path,
        )

    assert 1 < len(calls) <= 4, f"expected a small bounded retry budget, got {len(calls)} attempts"


def _scripted_only_client() -> "FakeClient":
    scripted_only = json.loads(json.dumps(_ENVELOPE_FROM_SKILL))
    for finding in scripted_only["findings"]:
        finding["lane"] = "scripted"
    return FakeClient([FakeResponse(json.dumps(scripted_only))])


def test_a_clean_control_artifact_may_return_an_empty_judged_lane(tmp_path) -> None:
    """The inversion this check shipped with, measured 2026-08-17.

    A 40-cell dispatch lost three cells, all of them `clarity-004`, which plants zero defects
    because it is the clean control. On a clean artifact an empty judged lane is the correct
    result: there is nothing there to find. The check was failing the runs that behaved and
    passing the two runs that invented a finding on a document with nothing in it.

    That is not merely backwards, it is biased in the one place it matters most. Clean artifacts
    are where `clean_fp_rate` is measured, so discarding the zero-false-positive runs and scoring
    only the hallucinating ones would have pushed the published false-positive rate up in every
    future run set.
    """
    _, artifact = _corpus_with_manifest(tmp_path, defects=[])
    assert artifact.is_clean

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=_scripted_only_client(),
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )

    assert {f["lane"] for f in envelope["findings"]} == {"scripted"}


def test_an_artifact_planting_only_scripted_defects_needs_no_judged_finding(tmp_path) -> None:
    """The check keys off what the corpus planted under THIS skill's judged criteria, not off the
    artifact merely having defects. A seeded artifact whose every planted defect is scripted-lane
    has nothing for the judged lane to catch either."""
    _, artifact = _corpus_with_manifest(
        tmp_path, defects=[{"criterion": "PLAIN-SENTENCE-LENGTH", "severity_expected": 2}]
    )
    assert not artifact.is_clean
    assert not set(_CLARITY_FRONTMATTER["judged"]) & set(artifact.planted_criteria)

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=_scripted_only_client(),
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )

    assert envelope["findings"]


def test_discover_skill_artifacts_records_what_each_manifest_plants(tmp_path) -> None:
    """The check cannot tell "found nothing, correctly" from "never ran" without this, and the
    manifest is the only thing that knows."""
    corpus, _ = _corpus_with_manifest(tmp_path)
    (corpus / "clarity-004.md").write_bytes(b"# A clean document\n\nNothing is wrong here.\n")
    (corpus / "clarity-004.manifest.json").write_bytes(
        json.dumps(
            {
                "artifact": "bench/corpus/clarity/clarity-004.md",
                "artifact_sha256": "0" * 64,
                "artifact_type": "markdown-prose",
                "defects": [],
            }
        ).encode("utf-8")
    )
    (corpus / "clarity-001.manifest.json").write_bytes(
        json.dumps(
            {
                "artifact": "bench/corpus/clarity/clarity-001.md",
                "artifact_sha256": "1" * 64,
                "artifact_type": "markdown-prose",
                "defects": [
                    {"criterion": "PLAIN-DOUBLE-NEGATIVE"},
                    {"criterion": "PLAIN-SENTENCE-LENGTH"},
                    {"criterion": "PLAIN-DOUBLE-NEGATIVE"},
                ],
            }
        ).encode("utf-8")
    )

    refs = {r.artifact_id: r for r in run_bench.discover_skill_artifacts(tmp_path / "bench" / "corpus", "critique-clarity")}

    assert refs["clarity-004"].planted_criteria == ()
    assert refs["clarity-004"].is_clean
    # Deduplicated and sorted: two defects under one criterion are one criterion.
    assert refs["clarity-001"].planted_criteria == ("PLAIN-DOUBLE-NEGATIVE", "PLAIN-SENTENCE-LENGTH")
    assert not refs["clarity-001"].is_clean


def test_a_scripted_only_envelope_fails_when_the_artifact_plants_a_judged_defect(tmp_path) -> None:
    """A scripted-only envelope is structurally identical to a merged one, so a run that never
    reached the judged lane would score as a complete run. What makes it detectable is the corpus
    planting something the judged lane was supposed to catch."""
    _, artifact = _corpus_with_manifest(tmp_path)
    assert set(_CLARITY_FRONTMATTER["judged"]) & set(artifact.planted_criteria)
    scripted_only = json.loads(json.dumps(_ENVELOPE_FROM_SKILL))
    for finding in scripted_only["findings"]:
        finding["lane"] = "scripted"
    client = FakeClient([FakeResponse(json.dumps(scripted_only))])

    with pytest.raises(JudgedLaneError, match="judged"):
        run_bench.execute_skill_cell(
            _clarity_cell(tmp_path, artifact),
            client=client,
            repo_root=tmp_path,
            frontmatter=_CLARITY_FRONTMATTER,
            now_fn=_now,
        )


def test_a_scripted_only_envelope_is_fine_when_the_skill_declares_no_judged_criteria(tmp_path) -> None:
    """The check keys off what the skill declares, so a scripted-only skill is not punished for
    behaving exactly as specified."""
    _, artifact = _corpus_with_manifest(tmp_path)
    scripted_only = json.loads(json.dumps(_ENVELOPE_FROM_SKILL))
    for finding in scripted_only["findings"]:
        finding["lane"] = "scripted"
    client = FakeClient([FakeResponse(json.dumps(scripted_only))])

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=client,
        repo_root=tmp_path,
        frontmatter={**_CLARITY_FRONTMATTER, "judged": []},
        now_fn=_now,
    )

    assert envelope["findings"]


def _clarity_cell(tmp_path: Path, artifact: ArtifactRef) -> GridCell:
    return GridCell(
        condition="skill",
        skill="critique-clarity",
        artifact=artifact,
        tier=Tier(alias="haiku", model_id="claude-haiku-4-5-20251001"),
        run_index=1,
        out_path=tmp_path / "out" / "haiku-r1.json",
    )


_CLARITY_FRONTMATTER = {
    "version": "0.1.0",
    "rubrics": ["PLAIN", "WILLIAMS"],
    "scripted": ["PLAIN-SENTENCE-LENGTH"],
    "judged": ["PLAIN-DOUBLE-NEGATIVE"],
}


def test_execute_skill_cell_keeps_the_skills_measurement_and_owns_the_provenance(tmp_path) -> None:
    """The split the fidelity half introduces: `findings` and `summary` are the skill's, because
    the skill is what is being measured, and the `run` block is the harness's, because the skill
    is deliberately never told the corpus path, the pinned model id, or the run timestamp."""
    _, artifact = _corpus_with_manifest(tmp_path)
    client = FakeClient([FakeResponse(json.dumps(_ENVELOPE_FROM_SKILL))])

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=client,
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )

    assert envelope["run"]["artifact"] == "bench/corpus/clarity/clarity-001.md"
    assert envelope["run"]["artifact_sha256"] == artifact.sha256
    assert envelope["run"]["model"] == "claude-haiku-4-5-20251001"
    assert envelope["run"]["timestamp"] == FIXED_TIMESTAMP
    assert envelope["run"]["skill"] == "critique-clarity"
    assert envelope["run"]["skill_version"] == "0.1.0"
    assert envelope["run"]["rubrics"] == ["PLAIN", "WILLIAMS"]

    assert envelope["findings"] == _ENVELOPE_FROM_SKILL["findings"]
    assert envelope["summary"] == _ENVELOPE_FROM_SKILL["summary"]


def test_execute_skill_cell_never_leaks_a_staging_path_into_the_envelope(tmp_path) -> None:
    """Envelopes are committed evidence. A temp path would make them non-reproducible and would
    publish the running user's home directory into a public repository."""
    _, artifact = _corpus_with_manifest(tmp_path)
    client = FakeClient([FakeResponse(json.dumps(_ENVELOPE_FROM_SKILL))])

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=client,
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )

    assert "bench-artifact-" not in json.dumps(envelope)
    assert str(tmp_path) not in json.dumps(envelope)


def test_execute_skill_cell_runs_the_skill_against_the_staged_copy(tmp_path) -> None:
    """The manifest must not be in the directory the skill is pointed at."""
    _, artifact = _corpus_with_manifest(tmp_path)
    client = FakeClient([FakeResponse(json.dumps(_ENVELOPE_FROM_SKILL))])

    run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=client,
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )

    call = client.messages.calls[0]
    # Since E27 the CLI is handed a staged copy of the plugin, never the tree itself.
    assert Path(call["plugin_dir"]) != tmp_path
    assert Path(call["plugin_dir"]).parent.name.startswith("bench-plugin-")
    assert Path(call["cwd"]).name.startswith("bench-artifact-")


def test_skill_lane_passes_a_non_default_gate_threshold_to_the_skill(monkeypatch, tmp_path) -> None:
    """--severity-3-threshold has to keep meaning what it says. The skill now builds its own
    summary, so the harness can no longer stamp the threshold on afterwards; it must pass it in
    through the interface agents/critique-critic.md already documents ("a gate threshold; 0 when
    omitted")."""
    calls = _capture_claude_calls(monkeypatch, stdout=json.dumps(_ENVELOPE_FROM_SKILL))

    run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
        severity_3_threshold=2,
    )

    assert "severity_3_threshold" in calls[0]["input"]
    assert "2" in calls[0]["input"]


def test_skill_lane_stays_silent_about_the_threshold_when_it_is_the_default(monkeypatch, tmp_path) -> None:
    """Every committed envelope was measured at the default. Mentioning it anyway would change
    the prompt for every historical cell and make the re-run non-comparable."""
    calls = _capture_claude_calls(monkeypatch, stdout=json.dumps(_ENVELOPE_FROM_SKILL))

    run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=tmp_path / "clarity-001.md",
        repo_root=tmp_path,
        severity_3_threshold=0,
    )

    assert "severity_3_threshold" not in calls[0]["input"]

def test_transport_timeout_defaults_to_the_module_constant(tmp_path, monkeypatch) -> None:
    """The ceiling was a bare 900 at two sites through v0.1.6. Pin it to one named constant so a
    change to it is visible in a diff rather than buried in a signature."""
    calls = _capture_claude_calls(monkeypatch)

    run_bench.ClaudeCodeClient().messages.create(
        model="claude-haiku-4-5-20251001",
        messages=[{"role": "user", "content": "critique ./clarity-001.md"}],
        plugin_dir=tmp_path / "repo",
        cwd=tmp_path / "staged",
    )

    assert calls[0]["timeout"] == run_bench.DEFAULT_TIMEOUT_SECONDS == 900


def test_timeout_override_reaches_the_subprocess(tmp_path, monkeypatch) -> None:
    """--timeout exists because an agentic sonnet run is materially slower than haiku at every
    step, and before this the only way to raise the ceiling was to edit run_bench.py."""
    calls = _capture_claude_calls(monkeypatch)

    run_bench.ClaudeCodeClient(timeout=2400).messages.create(
        model="claude-sonnet-4-5-20250929",
        messages=[{"role": "user", "content": "critique ./clarity-001.md"}],
        plugin_dir=tmp_path / "repo",
        cwd=tmp_path / "staged",
    )

    assert calls[0]["timeout"] == 2400


def test_client_factory_forwards_its_timeout() -> None:
    """The CLI parses --timeout; this is the seam that carries it to the transport."""
    assert run_bench._client_factory(2400).messages._timeout == 2400
    assert run_bench._client_factory().messages._timeout == run_bench.DEFAULT_TIMEOUT_SECONDS


def test_skill_lane_names_the_artifact_bare_and_runs_in_the_staging_directory(monkeypatch, tmp_path) -> None:
    """Ground-truth isolation, pinned.

    staged_artifact() copies the artifact alone into a temp directory; the lane then names it by
    bare filename with cwd set to that directory. Handing the model a resolvable path instead
    would change the prompt for every cell the committed evidence was measured with, which is a
    measurement decision and not a bug fix. This test exists so that change cannot happen quietly.
    """
    calls = _capture_claude_calls(monkeypatch, stdout=json.dumps(_ENVELOPE_FROM_SKILL))
    staged = tmp_path / "bench-artifact-xyz" / "clarity-001.md"
    staged.parent.mkdir(parents=True)

    run_bench.call_skill_lane(
        run_bench.ClaudeCodeClient(),
        model_id="claude-haiku-4-5-20251001",
        skill="critique-clarity",
        staged_path=staged,
        repo_root=tmp_path / "repo",
        severity_3_threshold=0,
    )

    assert "clarity-001.md" in calls[0]["input"]
    assert str(staged) not in calls[0]["input"], "the staged path must not reach the prompt"
    assert calls[0]["cwd"] == str(staged.parent)


# ---------------------------------------------------------------------------
# The CLI version and the provenance file (E28)
# ---------------------------------------------------------------------------


class _Completed:
    def __init__(self, stdout: str, returncode: int = 0) -> None:
        self.stdout = stdout
        self.stderr = ""
        self.returncode = returncode


def test_the_cli_version_is_read_from_claude_version(monkeypatch) -> None:
    monkeypatch.setattr(run_bench.subprocess, "run", lambda *a, **k: _Completed("2.1.300 (Claude Code)\n"))
    assert run_bench._claude_cli_version() == "2.1.300"


def test_an_unreadable_cli_version_is_none_not_a_crash(monkeypatch) -> None:
    monkeypatch.setattr(run_bench.subprocess, "run", lambda *a, **k: _Completed("", returncode=1))
    assert run_bench._claude_cli_version() is None

    def _missing(*a, **k):
        raise FileNotFoundError("claude")

    monkeypatch.setattr(run_bench.subprocess, "run", _missing)
    assert run_bench._claude_cli_version() is None


def _provenance(**overrides: Any) -> str:
    facts: dict[str, Any] = {
        "started_at": "2026-10-15T00:00:00Z",
        "cli_version": "2.1.300",
        "skills": ["critique-clarity", "critique-forms"],
        "tiers": [run_bench.Tier(alias="haiku", model_id="claude-haiku-x")],
        "k": 5,
        "commit": "abc123",
        "tree_clean": True,
    }
    facts.update(overrides)
    return run_bench.provenance_text(**facts)


def test_provenance_records_the_cli_beside_the_pin() -> None:
    lines = _provenance().splitlines()
    assert "claude_cli_version: 2.1.300" in lines
    assert f"pinned_cli_version: {run_bench.PINNED_CLI_VERSION}" in lines
    assert "harness_commit: abc123" in lines
    assert "working_tree: clean" in lines
    assert "skills: critique-clarity, critique-forms" in lines
    assert "tiers: haiku=claude-haiku-x" in lines
    assert "k: 5" in lines


def test_provenance_says_unknown_rather_than_guessing() -> None:
    lines = _provenance(cli_version=None, commit=None, tree_clean=None).splitlines()
    assert "claude_cli_version: unreadable" in lines
    assert "harness_commit: unknown" in lines
    assert "working_tree: unknown" in lines


def test_the_provenance_file_is_never_mistaken_for_an_envelope(tmp_path, monkeypatch) -> None:
    """Every envelope walker and the out-dir guard match *.json. A provenance file that broke that
    would make validate:envelopes fail and the README figure guard miscount the evidence."""
    monkeypatch.setattr(run_bench, "_git", lambda *a: None)
    path = run_bench._write_provenance(
        tmp_path / "runs-x", started_at="2026-10-15T00:00:00Z", cli_version="2.1.300", skills=[], tiers=[], k=1
    )
    assert path.name == run_bench.PROVENANCE_FILENAME
    assert path.suffix == ".txt"
    assert run_bench._check_out_dir_is_not_committed_evidence(tmp_path / "runs-x") is None


def test_a_live_run_writes_provenance_and_warns_on_an_unpinned_cli(tmp_path, monkeypatch, capsys) -> None:
    """The provenance file must exist before the first model call, so a run that fails part way
    still records what it ran under. The client factory is the first thing that could reach a model,
    so it fails the test here, after the file should already be on disk."""
    monkeypatch.setattr(run_bench, "_check_claude_cli", lambda *a, **k: None)
    monkeypatch.setattr(run_bench, "_claude_cli_version", lambda *a, **k: "9.9.9")
    monkeypatch.setattr(run_bench, "_git", lambda *a: None)

    def _stop(*a, **k):
        raise RuntimeError("stopped before any model call")

    monkeypatch.setattr(run_bench, "_client_factory", _stop)
    out_dir = tmp_path / "fresh"

    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--out-dir", str(out_dir)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "stopped before any model call" in captured.err
    assert f"not the pinned {run_bench.PINNED_CLI_VERSION}" in captured.err
    provenance = (out_dir / run_bench.PROVENANCE_FILENAME).read_text(encoding="utf-8")
    assert "claude_cli_version: 9.9.9" in provenance
    assert "skills: critique-clarity" in provenance


# ---------------------------------------------------------------------------
# Write isolation: the CLI loads a copy of the plugin, never the live tree (E27)
# ---------------------------------------------------------------------------


def test_the_staged_plugin_is_an_install_without_answer_keys() -> None:
    """Copied from the real repository, so a new top-level directory the runtime needs cannot be
    left out without this failing."""
    with run_bench.staged_plugin(run_bench.ROOT) as copy:
        assert (copy / "library.json").is_file()
        for needed in (".claude-plugin", "agents", "skills", "contract", "docs"):
            assert (copy / needed).is_dir(), needed
        # docs/ stays because the critic is told to apply it at runtime.
        assert (copy / "docs" / "reference" / "severity-scale.md").is_file()
        for excluded in ("bench", "site", ".git", "_local", "node_modules"):
            assert not (copy / excluded).exists(), excluded
        assert not any(p.name == "examples" for p in copy.rglob("*") if p.is_dir())
        assert not any(p.name == "__pycache__" for p in copy.rglob("*") if p.is_dir())
    assert not copy.exists(), "the copy is removed when the cell ends"


def test_no_staged_file_carries_corpus_bytes() -> None:
    """The invariant the exclusions exist for. A golden built from a corpus artifact once put a byte
    copy of forms-003.html, with its expected findings, inside the plugin the skill was handed."""
    corpus = {
        hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (run_bench.ROOT / "bench" / "corpus").rglob("*")
        if p.is_file()
    }
    with run_bench.staged_plugin(run_bench.ROOT) as copy:
        leaked = [
            p.relative_to(copy).as_posix()
            for p in copy.rglob("*")
            if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() in corpus
        ]
    assert leaked == []


def test_the_scripted_lane_runs_from_the_copy_and_leaves_it_unchanged() -> None:
    """Proves the copy is self-sufficient: checks.py finds library.json and imports skills._shared
    from inside the copy. Also proves a normal scripted-lane run does not trip the stray-write
    check, which would otherwise fail every cell of a paid dispatch."""
    import os
    import subprocess
    import sys

    artifact = run_bench.ROOT / "bench" / "corpus" / "clarity" / "clarity-001.md"
    with run_bench.staged_plugin(run_bench.ROOT) as copy:
        before = run_bench.tree_snapshot(copy)
        proc = subprocess.run(
            [sys.executable, str(copy / "skills" / "critique-clarity" / "scripts" / "checks.py"), str(artifact)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            timeout=120,
        )
        after = run_bench.tree_snapshot(copy)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip()
    assert run_bench.snapshot_changes(before, after) == []


def test_snapshot_changes_names_every_kind_of_change_and_ignores_bytecode(tmp_path) -> None:
    (tmp_path / "keep.md").write_text("same", encoding="utf-8")
    (tmp_path / "edit.md").write_text("before", encoding="utf-8")
    (tmp_path / "gone.md").write_text("here", encoding="utf-8")
    before = run_bench.tree_snapshot(tmp_path)

    (tmp_path / "edit.md").write_text("after", encoding="utf-8")
    (tmp_path / "gone.md").unlink()
    (tmp_path / "new.json").write_text("{}", encoding="utf-8")
    (tmp_path / "pkg" / "__pycache__").mkdir(parents=True)
    (tmp_path / "pkg" / "__pycache__" / "mod.cpython-312.pyc").write_bytes(b"\x00")

    assert run_bench.snapshot_changes(before, run_bench.tree_snapshot(tmp_path)) == [
        "added new.json",
        "deleted gone.md",
        "modified edit.md",
    ]


def _plugin_fixture(tmp_path: Path) -> ArtifactRef:
    """A miniature plugin with the corpus beside it, laid out the way the repository is."""
    _, artifact = _corpus_with_manifest(tmp_path)
    (tmp_path / "library.json").write_text("{}", encoding="utf-8")
    skill = tmp_path / "skills" / "critique-clarity"
    (skill / "scripts").mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: critique-clarity\n---\n", encoding="utf-8")
    (skill / "scripts" / "checks.py").write_text("print('ok')\n", encoding="utf-8")
    return artifact


class _ActingClient:
    """Stands in for the CLI and does something to the plugin directory it is handed."""

    def __init__(self, actions: list[Callable[[Path], None]]) -> None:
        self.plugin_dirs: list[Path] = []
        outer = self

        class _Messages:
            def create(self, **kwargs: Any) -> FakeResponse:
                plugin = Path(kwargs["plugin_dir"])
                outer.plugin_dirs.append(plugin)
                actions.pop(0)(plugin)
                return FakeResponse(json.dumps(_ENVELOPE_FROM_SKILL))

        self.messages = _Messages()


def test_the_cli_never_sees_the_answer_keys(tmp_path) -> None:
    artifact = _plugin_fixture(tmp_path)
    seen: dict[str, bool] = {}

    def look(plugin: Path) -> None:
        seen["bench"] = (plugin / "bench").exists()
        seen["skill"] = (plugin / "skills" / "critique-clarity" / "SKILL.md").is_file()

    run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=_ActingClient([look]),
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )
    assert seen == {"bench": False, "skill": True}


def test_a_run_that_rewrites_its_plugin_fails_and_writes_no_envelope(tmp_path) -> None:
    """The cell fails, the grid goes on, and the next cell gets a clean copy."""
    artifact = _plugin_fixture(tmp_path)
    checks = Path("skills") / "critique-clarity" / "scripts" / "checks.py"
    observed: list[str] = []

    def tamper(plugin: Path) -> None:
        (plugin / checks).write_text("print('tampered')\n", encoding="utf-8")

    def observe(plugin: Path) -> None:
        observed.append((plugin / checks).read_text(encoding="utf-8"))

    first = _clarity_cell(tmp_path, artifact)
    second = dataclasses.replace(first, run_index=2, out_path=tmp_path / "out" / "haiku-r2.json")
    client = _ActingClient([tamper, observe])

    results = []
    for cell in (first, second):
        try:
            run_bench.execute_skill_cell(
                cell,
                client=client,
                repo_root=tmp_path,
                frontmatter=_CLARITY_FRONTMATTER,
                now_fn=_now,
            )
            results.append("ok")
        except run_bench.StrayWriteError as exc:
            results.append(str(exc))

    assert "modified skills/critique-clarity/scripts/checks.py" in results[0]
    assert results[1] == "ok"
    assert observed == ["print('ok')\n"], "the second cell must get a fresh, untampered copy"
    assert (tmp_path / checks).read_text(encoding="utf-8") == "print('ok')\n", "the live tree is untouched"
    assert client.plugin_dirs[0] != client.plugin_dirs[1]


def test_a_run_that_only_adds_a_file_is_reported_not_failed(tmp_path, capsys) -> None:
    """Every SKILL.md has the model write findings.json at a path of its choosing after changing
    into its skill directory. In a per-cell copy that file reaches nothing, so it costs no cell."""
    artifact = _plugin_fixture(tmp_path)

    def add(plugin: Path) -> None:
        (plugin / "skills" / "critique-clarity" / "findings.json").write_text("{}", encoding="utf-8")

    envelope = run_bench.execute_skill_cell(
        _clarity_cell(tmp_path, artifact),
        client=_ActingClient([add]),
        repo_root=tmp_path,
        frontmatter=_CLARITY_FRONTMATTER,
        now_fn=_now,
    )
    assert envelope["findings"]
    assert "added skills/critique-clarity/findings.json" in capsys.readouterr().err
    assert not (tmp_path / "skills" / "critique-clarity" / "findings.json").exists()


def test_live_tree_changes_ignores_the_run_directory(tmp_path) -> None:
    before = {"README.md": " M aaa"}
    after = {
        "README.md": " M bbb",
        "bench/results/runs-x/critique-clarity/clarity-001/haiku-r1.json": "?? ccc",
        "skills/critique-clarity/stray.md": "?? ddd",
    }
    changes = run_bench.live_tree_changes(
        before, after, exclude=[tmp_path / "bench" / "results" / "runs-x"], repo_root=tmp_path
    )
    assert changes == ["README.md", "skills/critique-clarity/stray.md"]


def test_live_tree_state_reads_this_repository() -> None:
    """None only where git is absent; in a checkout it is a mapping, possibly empty."""
    state = run_bench.live_tree_state()
    assert state is None or isinstance(state, dict)


# --- E96 (bench ergonomics) ---


def _ticking_clock(step: float):
    """A clock that advances `step` seconds on every reading, so each cell takes exactly `step`."""
    state = {"now": 0.0}

    def clock() -> float:
        state["now"] += step
        return state["now"]

    return clock


def test_execute_grid_records_each_cells_wall_time(tmp_path: Path) -> None:
    cells = _one_skill_cell(tmp_path)
    client = FakeClient([FakeResponse(json.dumps(_toy_envelope_from_skill()))])

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now, clock=_ticking_clock(42.0))

    assert [(r.ok, r.duration_seconds) for r in results] == [(True, 42.0)]
    assert run_bench.duration_path(cells[0].out_path).read_text(encoding="utf-8") == "42.0\n"


def test_a_failed_cell_still_records_its_wall_time(tmp_path: Path) -> None:
    """A failure spends the time too, so leaving it out would make the history read cheaper than
    the runs were."""
    cells = _one_skill_cell(tmp_path)
    client = FakeClient([FakeResponse("Still running.")] * run_bench.SKILL_RUN_ATTEMPTS)

    results = execute_grid(cells, client=client, repo_root=tmp_path, now_fn=_now, clock=_ticking_clock(7.5))

    assert [(r.ok, r.duration_seconds) for r in results] == [(False, 7.5)]
    assert not cells[0].out_path.exists()
    assert run_bench.duration_path(cells[0].out_path).read_text(encoding="utf-8") == "7.5\n"


def test_a_duration_sidecar_is_invisible_to_every_envelope_reader(tmp_path: Path) -> None:
    sidecar = run_bench.duration_path(tmp_path / "critique-toy" / "toy-001" / "haiku-r1.json")
    assert sidecar.name == "haiku-r1.json.duration.txt"
    assert not sidecar.name.endswith(".json")


def _two_artifact_corpus(tmp_path: Path) -> Path:
    _write_fake_skill(tmp_path, "critique-toy", scripted=["TOY-ALPHA"], judged=["TOY-BETA"])
    corpus_dir = tmp_path / "bench" / "corpus"
    _write_corpus_artifact(corpus_dir, "toy", "toy-001", "Body one.\n")
    _write_corpus_artifact(corpus_dir, "toy", "toy-002", "Body two.\n")
    return corpus_dir


def _artifact(artifact_id: str, *criteria: str) -> run_bench.ArtifactRef:
    return run_bench.ArtifactRef(
        domain="toy", path=f"bench/corpus/toy/{artifact_id}.md", sha256="0" * 64, artifact_type="markdown",
        planted_criteria=tuple(criteria),
    )


def test_select_artifacts_keeps_the_named_artifacts() -> None:
    refs = [_artifact("toy-001", "TOY-ALPHA"), _artifact("toy-002", "TOY-BETA")]
    kept = run_bench.select_artifacts(refs, artifact_ids=["toy-002"])
    assert [a.artifact_id for a in kept] == ["toy-002"]


def test_a_criteria_filter_keeps_planting_artifacts_and_leaves_out_clean_controls() -> None:
    refs = [_artifact("toy-001", "TOY-ALPHA"), _artifact("toy-002", "TOY-BETA"), _artifact("toy-003")]
    kept = run_bench.select_artifacts(refs, criteria=["TOY-BETA", "TOY-ALPHA"])
    assert [a.artifact_id for a in kept] == ["toy-001", "toy-002"]


def test_both_filters_must_pass() -> None:
    refs = [_artifact("toy-001", "TOY-ALPHA"), _artifact("toy-002", "TOY-BETA")]
    kept = run_bench.select_artifacts(refs, artifact_ids=["toy-001"], criteria=["TOY-BETA"])
    assert kept == []


def test_no_filter_keeps_every_artifact() -> None:
    refs = [_artifact("toy-001", "TOY-ALPHA"), _artifact("toy-002")]
    assert run_bench.select_artifacts(refs) == refs


def test_plan_grid_narrows_to_the_named_artifact(tmp_path: Path) -> None:
    corpus_dir = _two_artifact_corpus(tmp_path)
    tiers = [Tier(alias="haiku", model_id="claude-haiku-4-5-20251001")]
    cells = plan_grid(
        ["critique-toy"], tiers, k=2, corpus_dir=corpus_dir, out_dir=tmp_path / "runs", artifact_ids=["toy-002"]
    )
    assert {c.artifact.artifact_id for c in cells} == {"toy-002"}
    assert len(cells) == 4  # two runs, a skill cell and a baseline cell each


def test_an_unknown_filter_value_is_named_rather_than_planning_a_smaller_grid(tmp_path: Path) -> None:
    corpus_dir = _two_artifact_corpus(tmp_path)
    unknown = run_bench.unknown_filter_values(
        ["critique-toy"], corpus_dir, artifact_ids=["toy-002", "toy-009"], criteria=["NOPE-1"]
    )
    assert unknown == ["artifact toy-009", "criterion NOPE-1"]


def test_main_refuses_a_filter_that_matches_nothing(capsys) -> None:
    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--artifacts", "clarity-999", "--dry-run"])
    assert exit_code == 2
    assert "artifact clarity-999" in capsys.readouterr().err


def test_main_dry_run_narrows_to_one_artifact(capsys) -> None:
    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--tiers", "haiku", "--artifacts", "clarity-005", "--dry-run"])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "bench: 2 cell(s) planned (1 skill run(s), 1 baseline run(s))" in out
    assert "clarity-005" in out and "clarity-001" not in out


def test_main_dry_run_prints_a_time_estimate_from_committed_history(capsys) -> None:
    """The estimate is what a paid dispatch's go rests on (E96), and the committed dispatch
    directories already hold enough timed cells to give one for every shipped skill."""
    exit_code = main(["--skills", "critique-clarity", "--k", "1", "--dry-run"])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "bench: estimate critique-clarity haiku:" in out
    assert "bench: estimate critique-clarity sonnet:" in out
    assert "bench: estimate total: about" in out
    assert "no token or dollar figure" in out


def test_provenance_names_a_narrowed_run() -> None:
    lines = _provenance(artifact_ids=["clarity-005"], criteria=["PLAIN-JARGON", "PLAIN-HEADINGS"]).splitlines()
    assert "artifacts_filter: clarity-005" in lines
    assert "criteria_filter: PLAIN-JARGON, PLAIN-HEADINGS" in lines


def test_a_full_runs_provenance_has_no_filter_line() -> None:
    assert "filter" not in _provenance()


def test_a_narrowed_run_scores_into_its_own_directory(tmp_path, monkeypatch) -> None:
    """A narrowed run under bench/results/ would otherwise score into bench/results/results.json,
    the published file, and replace every figure with a partial grid's."""
    source = Path(run_bench.__file__).read_text(encoding="utf-8")
    narrowed = source.index("elif artifact_ids or criteria:")
    assert 'results_out = out_dir / "results.json"' in source[narrowed:narrowed + 600]
