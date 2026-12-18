"""Output-bound budget guard: on every live seeded corpus artifact, every planted defect below
severity 3 fits inside the output bound, lane by lane.

what-it-is:   a corpus-level invariant, run from bench/ because it reads bench/corpus/ manifests
              and runs each skill's own scripted lane on the artifact the manifest describes
what-it-does: for every live bench/corpus/<domain>/*.manifest.json (the toy domain and
              bench/corpus/_frozen/ are out of scope; frozen copies are never regenerated, see
              bench/corpus/_frozen/README.md), runs that domain's skill's scripts/checks.py
              in-process through skills/_shared/merge.py's run_script_checks, the same call the
              merge step makes, and asserts two budgets:
              1. The scripted lane reports at most SCRIPTED_SLOTS_BELOW_SEVERITY_3 findings below
                 severity 3. ADR 0043 gives the scripted lane exactly that many slots, so any more
                 would be suppressed in every envelope, planted or not.
              2. Those scripted findings, plus every planted defect below severity 3 that the
                 scripted lane does not report (the judged lane's share), number at most
                 OUTPUT_BOUND_BELOW_SEVERITY_3.
why:          E80 (output-bound lane slots, ADR 0043) split the five slots below severity 3 into
              three for the scripted lane and the rest for the judged lane. Before the corpus
              re-plan, five artifacts carried four or five scripted findings below severity 3,
              so seven correctly detected planted defects could never appear in an envelope and
              would have scored as misses no skill caused. The budget used to live only in a
              docstring (bench/generator/domains/clarity.py, "Output bound budget"); this test
              is what makes it an invariant. Counting the scripted lane's real output, rather
              than the recipe's plants, also catches an unplanted scripted finding and a plant
              that fires twice, both of which use a slot.
              The judged lane is non-deterministic, so budget 2 counts its planted defects, not
              its findings. An unplanted judged finding can still take a slot; that is the
              headroom the clarity module's comments already keep.
used-by:      `python -m pytest bench -q`
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from skills._shared.artifact import load_artifact
from skills._shared.envelope import OUTPUT_BOUND_BELOW_SEVERITY_3
from skills._shared.merge import run_script_checks

REPO_ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = REPO_ROOT / "bench" / "corpus"

# ADR 0043 (output-bound lane slots). skills/_shared/envelope.py gains this constant when the
# E80 build (PR 194) merges; until then the corpus is held to the ruled figure here.
SCRIPTED_SLOTS_BELOW_SEVERITY_3 = 3

OUT_OF_SCOPE_DOMAINS = {"toy"}

LIVE_MANIFESTS = sorted(
    p
    for p in CORPUS_DIR.glob("*/*.manifest.json")
    if p.parent.name not in OUT_OF_SCOPE_DOMAINS and p.parent.name != "_frozen"
)


def _measure(manifest_path: Path) -> tuple[dict, list]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    artifact = load_artifact(str(REPO_ROOT / manifest["artifact"]), repo_root=REPO_ROOT)
    raw = run_script_checks(f"critique-{manifest['domain']}", artifact, repo_root=REPO_ROOT)
    return manifest, [r for r in raw if r.severity < 3]


def test_every_live_domain_is_measured():
    domains = {p.parent.name for p in LIVE_MANIFESTS}
    assert domains == {"accessibility", "argument", "clarity", "docs", "forms", "microcopy", "usability"}


@pytest.mark.parametrize("manifest_path", LIVE_MANIFESTS, ids=lambda p: p.stem.removesuffix(".manifest"))
def test_scripted_findings_below_severity_3_fit_the_scripted_slots(manifest_path):
    manifest, scripted_below = _measure(manifest_path)
    assert len(scripted_below) <= SCRIPTED_SLOTS_BELOW_SEVERITY_3, (
        f"{manifest['recipe']}: the scripted lane reports {len(scripted_below)} findings below "
        f"severity 3 ({sorted(r.criterion for r in scripted_below)}), but ADR 0043 gives it "
        f"{SCRIPTED_SLOTS_BELOW_SEVERITY_3} slots; move a plant to a recipe with room"
    )


@pytest.mark.parametrize("manifest_path", LIVE_MANIFESTS, ids=lambda p: p.stem.removesuffix(".manifest"))
def test_findings_below_severity_3_fit_the_output_bound(manifest_path):
    manifest, scripted_below = _measure(manifest_path)
    scripted_criteria = {r.criterion for r in scripted_below}
    judged_plants = [
        d for d in manifest["defects"] if d["severity_expected"] < 3 and d["criterion"] not in scripted_criteria
    ]
    total = len(scripted_below) + len(judged_plants)
    assert total <= OUTPUT_BOUND_BELOW_SEVERITY_3, (
        f"{manifest['recipe']}: {len(scripted_below)} scripted findings and {len(judged_plants)} "
        f"judged-lane plants below severity 3 exceed the bound of {OUTPUT_BOUND_BELOW_SEVERITY_3}"
    )
