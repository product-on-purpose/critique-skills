# Enhancement backlog

> Features, fixes, and refinements to existing components (Standard sec 7.1). Each item references
> the target component and describes the change. Proposals to ADD a component live in
> [new-components.md](new-components.md) instead. Items are recorded by hand.

## How to read this file

- **The ID is an intake number, not a priority.** `E7` was recorded seventh. What it costs to defer
  is the `Rank at intake` line and the release tag; re-ranking an item never renumbers it, because
  other documents cite the ID.
- **Always pair an ID with its handle.** Write "E2 (sonnet unblock)", never a bare "E2". Every
  heading below carries a handle for exactly this purpose.
- **Every item cites evidence you can open.** An item whose evidence does not support it is a
  defect in this file, not a judgement call. `Confidence: verified` means someone read the cited
  file and the gap was present on 2026-09-11; `likely` means strong indirect evidence; `speculative`
  means a judgement worth the maintainer seeing, not a finding.
- **Release tags below the v0.1.x line are provisional** until [E1 (the v0.2.0 shape ruling)](#e1---rule-the-v020-shape-pick-one-of-the-four-options)
  is made. They currently follow Option A (receipts first). Picking B or C moves them.
- **Nothing here is a commitment.** The backlog is what is known to be undone. `ROADMAP.md` is what
  the project has said in public it will do, and the two are deliberately not the same document.

## Intake: backlog expansion, 2026-09-11

Every item below entered in one pass on 2026-09-11. Eight scoped audits swept independent evidence
surfaces (the public roadmap and README claims; all 33 ADRs; the benchmark and its measurement debt;
CI, the contract and conformance; the site and the Diataxis tree; the six skills and the criterion
registry; seven session logs plus the external audit and the pre-build planning archive; and a
mechanical code-marker sweep), producing 81 raw candidates. Deduplication across surfaces collapsed
those to 64, of which 60 are enhancements and 4 are new-component proposals. A completeness critic
then re-opened the cited files, spot-checked citations against the repository, and its corrections
are carried inline as `Review note` lines.

Before this pass the project's open work lived in three places with different lifespans: `ROADMAP.md`
(version-scoped intentions), `docs/internal/execution/RC-HANDOVER.md` (frozen at the v0.1.0 tag, and
over half its list had closed without anyone striking it through), and the live maintainer decisions,
which survived five sessions only by being retyped by hand into each continuation prompt. The
GitHub issue tracker held zero issues. This file is the durable home the Standard already specified
and the repository did not have.

---

## E1 - Rule the v0.2.0 shape: pick one of the four options

- **Target:** `ROADMAP.md`, `docs/internal/release-plans`, `_local/_session-logs/2026-09-11_20-18_claude_w8-merge-and-the-fidelity-gate-receipts.md`
- **Change:** Known decision 5, blocked since 2026-08-08. Pick Option A, B, C or D from [the v0.2.0 shape options brief](../release-plans/v0.2.0-shape-options.md); each names its items, exit gate and cost. Done looks like a dated ruling recorded in a committed document (an ADR or a ROADMAP.md edit), not a session log, naming the shape, the release tags it implies for E44, E45, E46, E47, E48, N1, N2 and N3, and the ruling on E11.
- **Why:** 35 days blocked; every L and XL item in this backlog is unordered until it is ruled, the sonnet-fix decision has stayed unmade partly because its payoff is v0.2.0 content of unknown shape, and RELEASE-NOTES.md still says 'Nothing yet' over 35 unreleased bullets.
- **Evidence:** ROADMAP.md:44-70; docs/internal/release-plans/ (only plan_v0.1.0/ present, no plan_v0.2.0/); _local/_session-logs/2026-09-11_20-18_claude_w8-merge-and-the-fidelity-gate-receipts.md:140,183; RELEASE-NOTES.md:5-7
- **Derives from:** The five live maintainer decisions (decision 5); ROADMAP.md 'Then: v0.2.0'
- **Size:** S. **Release:** v0.2.0. **Category:** decision. **Confidence:** verified.
- **Blocks:** E11, E12, E44, E45, E47, E48, N1, N2 and N3 and every v0.2.0 release tag
- **Depends on:** Nothing; E10 informs the choice between A and B but does not gate the ruling
- **RULED 2026-09-11: v0.2.0 is Option A plus Option C** (receipts first, plus the research
  spine). E44 (taxonomy survey) and N1 (critique-deck) move into v0.2.0; N3 (critique-dataviz)
  moves out of any numbered release and is held unscheduled in the backlog, which is what makes
  the exit gate closable. Recorded in
  [the v0.2.0 shape options brief](../release-plans/v0.2.0-shape-options.md).
- **Not discharged by the ruling:** the three riders. E11 (the askit and CodeQL commitments) still
  needs an explicit cut-or-schedule, E12 (re-cut the published exit gate) still needs the edit,
  and E14 (the v0.1.x exit-gate declaration) still comes first.
- **Rank at intake:** 1 of 64. **Status:** RULED 2026-09-11. All three riders have since closed:
  E14 on 2026-09-13, E11 on 2026-09-15 and E12 on 2026-10-14 (corrected 2026-11-29).

## E2 - Unblock sonnet cells: RESOLVED, sonnet was already working

- **Target:** `bench/run_bench.py`, `CHANGELOG.md`, `bench/tests/test_run_bench.py`
- **Change:** PARTIALLY DONE 2026-09-11. `--timeout` shipped: the 900-second ceiling was hardcoded at two sites with no way to raise it for a slower tier, and is now `DEFAULT_TIMEOUT_SECONDS` with a `--timeout` CLI override threaded through `_client_factory`, covered by four new tests. **The path fix was NOT applied, because the recorded diagnosis is wrong.** Remaining: capture a fresh post-v0.1.6 sonnet trace, identify the actual failure, fix it, and complete one sonnet cell through `bench.yml`.
- **Why:** Cheapest item with the largest unblock: the sonnet tier has never produced an envelope through the rewritten harness, and the usability re-measure, consistency v2, the sonnet fidelity gate and any new skill's two-tier measurement all queue behind it.
- **Evidence:** bench/run_bench.py:619; bench/run_bench.py:494 and :586 (timeout: int = 900); bench/run_bench.py:955-999 (_build_arg_parser, no --timeout option); CHANGELOG.md v0.1.6 entry describing the find / -maxdepth 6 -iname hang; bench/tests/test_run_bench.py grep for staged_path.name found no hits; docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md (Amendment, 2026-08-16: hard-coded 900 second ceiling, no CLI flag to raise it)
- **Derives from:** Known decision 3 (the sonnet fix); ADR 0030 (replace the API key in the bench harness); ADR 0031 (fidelity gate acceptance band)
- **Size:** S. **Release:** v0.1.x. **Category:** measurement. **Confidence:** verified.
- **Blocks:** E19, E20 and E26; two-tier k=5 measurement of N1, N2 and N3
- **Depends on:** A fresh sonnet trace, which costs a live run
- **Correction 2026-09-11, with evidence.** The recorded one-line fix (`staged_path.name` to
  `staged_path` at `bench/run_bench.py:619`) targets the **artifact** reference. The 2026-08-16
  trace at `_local/sonnet-tier/sonnet-diagnostic-2026-08-16.txt` shows the artifact resolved
  correctly at +10.0s (`tool_result: ./clarity-001.md`). What the run then spent about 120 of its
  130 seconds on was hunting for the **plugin root**, searching for `Projects` and then
  `*critique-skills*` across two drives, before reading `SKILL.md` from the real repository at
  +129.2s and being killed. The artifact was never the failure.
- **Why the change was not made anyway.** Two reasons. `bench/run_bench.py:615-617` states the
  bare filename is deliberate, and `staged_artifact()` is the actual isolation mechanism.
  More decisively, the artifact name is interpolated into `_SKILL_RUN_INSTRUCTION`, so changing
  it **changes the prompt for every cell the committed evidence was measured with**. The comment
  directly below it makes exactly that argument about `severity_3_threshold`. That is a
  measurement decision needing an ADR, not a bug fix. A test now pins the current behaviour so it
  cannot change quietly.
- **What is actually known.** `agents/critique-critic.md:29-40` requires an absolute `skill_dir`
  and names searching for it as the failure mode, citing this same 2026-08-16 measurement.
  `skills/critique-clarity/SKILL.md:156-160` ("The skill directory is not optional") was the
  v0.1.6 prose fix for it. But `RELEASE-NOTES.md`'s 0.1.6 entry says the expensive tier still
  "hits a second version of the same searching problem, **in a different place**". No trace of
  that post-fix failure exists in the repository, so the current root cause is genuinely
  unidentified and cannot be inferred from the pre-fix trace.
- **RESOLVED 2026-09-13, by running it rather than by changing anything.** One cell,
  `critique-clarity` / `clarity-001` / sonnet (`claude-sonnet-5`, the pinned tier), k=1, against a
  single-artifact scratch corpus. **It completed**, producing a schema-valid envelope (0 errors
  against the frozen contract) with 5 scripted and 3 judged findings.
- **The two numbers that settle the diagnosis.** The scripted count is non-zero, so the skill
  resolved its own `scripts/checks.py` instead of searching for it: the plugin-hunting failure is
  gone. And it took **639 seconds, inside the 900-second ceiling that was already in force**, so
  the `--timeout` flag shipped earlier the same day is **not** what unblocked it. Neither recorded
  cause was the cause.
- **What most likely fixed it:** v0.1.6's change giving the critic subagent its own `skill_dir`
  (`skills/critique-clarity/SKILL.md:156-160`). Sonnet was never re-run after that shipped, so the
  "still cannot complete a cell" claim propagated into `bench/results/README.md`, ADR 0031 and the
  changelog on the authority of a pre-fix trace. **The tier was working for roughly four weeks and
  nobody knew.**
- **Scope, stated at the same length.** One skill, one artifact, one repetition. It says nothing
  about the other five skills, the other three clarity artifacts, or any published figure. The
  envelope is a diagnostic probe, not a measurement, and is not committed into any run set.
- **Follow-on:** `bench/results/README.md` corrected. `RELEASE-NOTES.md`'s 0.1.6 section and ADR
  0031 still carry the old claim and were deliberately left alone as dated records. E19 (fidelity
  gate on sonnet) and E20 (usability sonnet re-measure) are now genuinely unblocked.
- **Rank at intake:** 2 of 64. **Status:** RESOLVED 2026-09-13.

## E3 - Regenerate README/ROADMAP stale receipts (541 envelopes, 907/126 tests) and guard them

- **Target:** `README.md`, `ROADMAP.md`, `CHANGELOG.md`
- **Change:** README.md's badge and body say 502 run envelopes and its Fast-facts table says 902 Python / 111 Node tests; ROADMAP.md:21 says 502. Main already holds 541 valid envelopes and the suites pass 907 and 126. None of the four figures is covered by a generator or check. Done: figures corrected and either generated from the validator/test output or covered by a drift check the way the scoreboard marker already is.
- **Why:** Two badge-level numbers are wrong on main right now in the document that invites readers to 'Decide whether to believe it', with no mechanism to catch the next drift.
- **Evidence:** README.md:16,27,186,301; ROADMAP.md:21; the commit body for 8950878 (`git log -1 --format=%B 8950878`), which is where '541 valid, up from 502' actually appears; it is NOT in CHANGELOG.md; scripts/gen-readme-catalog.mjs (only regenerates the skill-catalog table, not badges or the status table); scripts/check-readme-links.mjs (full read, checks only site-link resolution and door/card label parity); scripts/check-release-versions.mjs:1-40 (checks only semver fields via scripts/lib/version-manifest.mjs); verified by running python -m pytest -q (907 passed) and node --test scripts/tests/*.mjs (126 passed)
- **Derives from:** Stale claim surfaced by comparing README.md/ROADMAP.md against verified current state and CHANGELOG.md
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing; should land before the next release is cut
- **Depends on:** Nothing
- **Review note:** The critic corrected this item's citation. The figures '541 valid, up from 502'
  were originally attributed to `CHANGELOG.md`, which does not contain them; they are in the commit
  body for `8950878`. The underlying finding was independently reproduced (`python -m
  contract.validate_envelopes` returns 541; the suites return 907 and 126).
- **CLOSED 2026-09-14.** All six figures corrected (README badge value, badge alt text, routing
  table, receipts paragraph, Fast-facts row, and `ROADMAP.md`), and **guarded**: new
  `scripts/check-readme-figures.mjs` counts the committed envelopes on disk and fails when any typed
  figure disagrees, wired unconditionally into `scripts/check.mjs` and covered by 8 tests. The test
  counts were refreshed to 911 / 126 and now carry their reproduce commands, matching the
  Conformance row's existing pattern in the same table; they are deliberately NOT guarded, because
  they are knowable only by running the suites and a guard would either duplicate the unit jobs or
  trust a second hand-typed number.
- **Rank at intake:** 3 of 64. **Status:** CLOSED 2026-09-14.

## E4 - Fix the two false claims in the published benchmark-harness explainer

- **Target:** `docs/explanation/the-benchmark-harness.md`, `bench/run_bench.py`, `bench/results/README.md`
- **Change:** docs/explanation/the-benchmark-harness.md, served on the live site, still says the harness has never been run live and that the judged lane is a prompt the harness assembles. Run 31988100372 dispatched through bench.yml on 2026-08-17 with 39 committed envelopes, and run_bench.py's own docstring says it runs the real skill. Done: both passages rewritten against the current harness and CHANGELOG.
- **Why:** The page exists to establish the harness's credibility as a prove-it mechanism and currently contradicts the repository's own commit history on the live site.
- **Evidence:** docs/explanation/the-benchmark-harness.md:107, 156-157; bench/run_bench.py:12-20 module docstring; bench/results/README.md Provenance section (that dispatch has since happened); CHANGELOG.md Unreleased Added first bullet, run 31988100372
- **Derives from:** Verified by cross-reading the doc against run_bench.py's docstring, CHANGELOG.md, and bench/results/README.md
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** Both passages rewritten. The page said the harness had never been run
  live, which two dispatches contradict, and said the judged lane is a prompt the harness assembles,
  which ADR 0030's second half closed. The replacement states what the live runs do NOT establish at
  the same length as what they do, since one skill on one tier is not reproduction.
- **Rank at intake:** 4 of 64. **Status:** CLOSED 2026-09-14.

## E5 - Retire fabricated run metadata across all 31 example and golden envelopes

- **Target:** `skills/critique-accessibility/examples/golden-01..05.json`, `skills/critique-argument/examples/golden-01..03.json`, `skills/critique-clarity/examples/golden-01..04.json`
- **Change:** RC-HANDOVER tracks six examples/*/envelope.json files; the skills audit read all 25 skills/*/examples/golden-*.json plus the 3 toy fixtures and found 17 declaring claude-sonnet-4-5-20250929 (not a pinned tier) and the rest carrying hand-authored timestamps, while examples/README.md:17-30 tells the reader no judged call was ever made live. Two halves: (a) regenerate the 8-11 scripted-only files now by re-running each skill's scripts/checks.py (free, deterministic, model stays 'none'); (b) define an illustrative-run sentinel (schema-legal today, modelId is free-form) and relabel the 17 judged-lane files, then add a check that no run.model outside the pinned tiers or the sentinel exists under skills/ or examples/. Also correct RC-HANDOVER.md:116's '29 fixtures' to 25.
- **Why:** This is the file set most likely to be checked first against the receipts pitch, the tracked count undercounts the real set by 25 files, and the machine-readable fields contradict the adjacent prose disclosure.
- **Evidence:** skills/critique-accessibility/examples/golden-01..05.json; skills/critique-argument/examples/golden-01..03.json; skills/critique-clarity/examples/golden-01..04.json; skills/critique-docs/examples/golden-01..04.json; skills/critique-microcopy/examples/golden-01..03.json; skills/critique-usability/examples/golden-01..03.json; skills/_template-fixture/critique-toy/examples/golden-01..03.json; examples/clarity/envelope.json; docs/internal/decisions/0023-v0.1.0-measurement-basis-two-pinned-tiers-k5.md:44-45; docs/internal/execution/RC-HANDOVER.md:127-130; docs/internal/execution/RC-HANDOVER.md:116; examples/README.md:17-30; contract/critique-contract.schema.json:489-495
- **Derives from:** RC-HANDOVER.md 'Carry to v0.2' item 'Label or regenerate golden-envelope run metadata'; ROADMAP.md v0.2.0 E7's honest-provenance principle
- **Size:** M. **Release:** v0.2.0. **Category:** contract. **Confidence:** verified.
- **Blocks:** Nothing downstream; load-bearing for the receipts argument
- **Depends on:** Half (a) nothing; half (b) the sentinel decision, which is part of this item
- **CLOSED 2026-10-14.** An inventory of every JSON file under `skills/` and `examples/` found 35
  embedded run envelopes, not 31: 13 already carried a correct `run.model` of `none`, and the
  other 22 carried the fabricated `claude-sonnet-4-5-20250929`. Of those 22, 7 had no judged-lane
  finding (2 scripted-only, 5 with zero findings at all) and were corrected to `none`; the other
  15 carry at least one judged-lane finding and were relabeled to the sentinel `illustrative`,
  ruled on the maintainer's delegation to mean "hand-authored for illustration, never a measured
  model run." Every file got a single-line, byte-level edit to its `model` value only; no finding,
  timestamp, or other field changed, so no golden needed regeneration via `scripts/checks.py`. The
  sentinel is documented in three places: `contract/critique-contract.schema.json`'s `run.model`
  property description and `examples`, `docs/reference/critique-contract.md`, and
  `examples/README.md`'s honesty-labeling section. The enforcing check is
  `contract/tests/test_run_model_provenance.py`, which walks every JSON file under both
  directories, reads the pinned tiers from `bench/results/measurement-manifest.json` rather than
  hard-coding them, and fails naming each offending file; it also asserts the walker finds a
  non-trivial number of envelopes and that a synthetic bad value is caught, so neither check can
  go vacuous silently. `examples/recipes/revision-loop.md` already used a different, narrower
  sentinel, `authored-illustration`, for one illustrative excerpt inside a markdown recipe; that
  file is prose, not one of the 35 envelopes the check covers, and was left as is rather than
  reopened under this item. Correcting RC-HANDOVER.md:116's fixture count was in this item's
  original scope and was not done here; it remains open.
- **Rank at intake:** 5 of 64. **Status:** closed 2026-10-14.

## E6 - Add per-entry run_set and a lane dimension to results.schema.json (v1.2.0)

- **Target:** `bench/results/results.schema.json`, `bench/metrics/__main__.py`, `bench/results/README.md`
- **Change:** results.schema.json carries one file-level run_set and an entry object with additionalProperties false; today's results.json already pools two run sets distinguishable only by skill_version, and the judged/scripted cuts in bench/results/README.md and verdicts.md are hand-derived outside the schema. Done: a minor schema bump with optional per-entry run_set and a lane enum, build_results stamping both, and report.py drift-checking the lane columns like every other number.
- **Why:** RC-HANDOVER confirmed-open defect and a named v0.2.0 measurement-debt item; CHANGELOG.md:71 records bench.variance already having to reverse-engineer grouping from filenames because the field does not exist.
- **Evidence:** bench/results/results.schema.json:7-35 file-level run_set, :39-131 entry required fields; bench/metrics/__main__.py:122,201,225,235-237 single run_set threaded through build_results and the --run-set flag; bench/results/README.md:742-759 Judged-lane figures are derived, and :837-843 results.json cannot say which run set an entry came from; ROADMAP.md:58 (measurement debt bullet 1); CHANGELOG.md:71 ('the run_set and lane schema debt ROADMAP.md already lists')
- **Derives from:** ROADMAP.md v0.2.0 E4, sub-E1; RC-HANDOVER confirmed-open item
- **Size:** M. **Release:** v0.2.0. **Category:** contract. **Confidence:** verified.
- **Blocks:** Publishing judged and scripted cuts as committed, drift-checked numbers
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** `results_version` 1.2.0. Every entry now carries `run_set` and `lane`,
  and an entry is identified by (skill, skill_version, model, domain, run_set, lane) where it used
  to be the first four. The committed file goes from 26 entries to 78: three lanes per cell.
- **The safety property, checked rather than hoped for.** All 26 `overall`-lane entries are
  **byte-identical** to the pre-1.2.0 file, compared by identity rather than position, and both
  published tables report **no drift**. The schema gained two dimensions and the file tripled
  without one published number moving.
- **Two invariants are now asserted** in `bench/metrics/tests/test_cli.py` against the committed
  file: judged claims plus scripted claims equal overall claims in every cell, and the
  ground-truth denominator is identical across lanes, since a lane filter that moved it would mean
  the filter had reached the manifest.
- **What the lane split immediately showed.** On `critique-clarity` / haiku the scripted lane
  scores 0.853 precision against the judged lane's 0.11, pooling to the published 0.382. The
  deterministic lane carries the precision and the judged lane is where the weak axis actually is.
  That was previously obtainable only by monkeypatching the scorer per a documented recipe; it is
  now a field.
- **Consumers updated, not left to drift.** `bench/report.py` filters both of its readers to the
  overall lane, and `bench/variance.py`'s committed-results index does the same: without it, three
  entries share every identity field but `lane` and the decomposition silently compares repetition
  pools against whichever lane sorted last. Both treat a missing `lane` as `overall`, so they keep
  working against pre-1.2.0 files.
- **The last clause of "Done" was not met until 2026-10-14.** "report.py drift-checking the lane
  columns like every other number" did not happen at closure: both readers filtered the lane
  entries out, so no generator rendered them and no check covered them. Worse, nothing ran
  `bench.report --check` against the committed files at all. `bench.report table` now renders a
  per-lane table, and two tests in `bench/tests/test_report.py` run the check for the results block
  and the scoreboard in CI. The hand-typed judged table matched the lane entries in 12 of 12 rows.
- **Rank at intake:** 6 of 64. **Status:** CLOSED 2026-09-14; lane-column drift check 2026-10-14.

## E7 - Move bench/results/runs/steering/ out of the runs* glob

- **Target:** `bench/results/runs/steering/clarity-001`, `bench/results/README.md`, `bench/README.md`
- **Change:** The steering probe set sits inside the scored grid directory; only a manual rm -rf step in the reproduction recipe keeps it out, and bench/results/README.md's own Known issues section names the fix it never applied (a separate top-level directory for probe run sets). Done: the directory relocated, the recipe and layout doc updated, validate_envelopes and report still passing.
- **Why:** RC-HANDOVER confirmed-open defect with a documented consequence: scoring runs/ directly inflates critique-clarity/sonnet from 20 scored runs to 22 and 40 consistency pairs to 51.
- **Evidence:** bench/results/runs/steering/clarity-001/ (steer-r1.json, steer-r2.json on disk); bench/results/README.md:828-832; bench/README.md:56-58 Layout section
- **Derives from:** RC-HANDOVER confirmed-open item on steering skewing scoring, extended to the fix the project's own doc names
- **Size:** S. **Release:** v0.1.x. **Category:** measurement. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing (independent of E6; both close the same footgun)
- **CLOSED 2026-09-14.** The probe set moved to `bench/results/probes/steering/`, outside the
  `runs*` glob that both the scorer and the validator discover by, which is the fix this repository's
  own Known-issues entry proposed for itself. `contract/validate_envelopes.py` was widened to
  `runs*` **and** `probes*` in the same change, so the probes kept their schema check while losing
  their ability to contaminate a scored cell. 541 envelopes still validate.
- **Proven, not asserted.** Scoring `bench/results/runs` in place now produces all 24 p3 entries
  **byte-identical** to the committed `results.json`, compared by (skill, version, model, domain)
  rather than by position. The reproduction recipe lost its copy-the-tree-and-delete step as a
  result, which was the actual fragility: an exclusion somebody had to remember.
- **One thing the change forced.** `scripts/check-readme-figures.mjs` counted `runs*` only, so the
  move dropped its count to 539 against a published 541. The guard now discovers the same two
  prefixes the validator does, because a guard and the validator holding different notions of "an
  envelope" is the two-sources-of-truth defect that guard exists to prevent.
- **Rank at intake:** 7 of 64. **Status:** CLOSED 2026-09-14.

## E8 - Retire methodology.md's stale 0.7 consistency-target placeholder

- **Target:** `docs/explanation/methodology.md`, `docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md`, `docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md`
- **Change:** docs/explanation/methodology.md Section 8 and Section 13 still say the 0.7 target is a placeholder awaiting baseline data. ADR 0022 (consistency floor: overall lane-min core) set the empirical 0.309 floor on 2026-07-31 and both ADR 0022 and ADR 0026 flagged this update as owed. Done: both passages replaced with the 0.309 floor, its ADR, and a pointer to the consistency-v2 item.
- **Why:** Three surfaces found it independently; the page actively misstates a resolved, load-bearing release gate as unresolved five weeks after it was set.
- **Evidence:** docs/explanation/methodology.md:281 placeholder language, :372 no empirical basis yet; docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md:97; docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md:116; bench/results/README.md and verdicts.md repeatedly citing floor 0.309, ADR 0022 as the live gate
- **Derives from:** ADR 0022, ADR 0026, ROADMAP.md v0.2.0 E5
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** Both passages replaced with the measured 0.309 floor and its ADR. The
  rewrite keeps the original guess on the record and says it was right in direction and badly wrong
  in magnitude, and narrows what is still open to the real remaining gap: the floor was calibrated
  once on one run set.
- **Rank at intake:** 8 of 64. **Status:** CLOSED 2026-09-14.

## E9 - Delete the stale validate_envelopes known-issue from bench/results/README.md

- **Target:** `bench/results/README.md`, `contract/validate_envelopes.py`, `.github/workflows/ci.yml`
- **Change:** The Known issues section still says contract/validate_envelopes.py's glob is one level too shallow and the schema job is not exercising the envelopes. The glob was fixed in commit 1b7beb3 (2026-08-01), the validator reports 541 files valid, and ci.yml's schema job calls it. Done: the bullet removed or marked resolved with the commit.
- **Why:** A skeptical reader checking this specific claim finds the primary results document wrong about its own validator; one-paragraph fix.
- **Evidence:** bench/results/README.md:821-827; contract/validate_envelopes.py current source (RUNS_DIR, discover_run_roots, RUN_ROOT_GLOB); git show 1b7beb3 -- contract/validate_envelopes.py; python -m contract.validate_envelopes output 541 file(s) valid; .github/workflows/ci.yml:143-166 schema job
- **Derives from:** Verified by direct command execution plus git history
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** Marked resolved rather than deleted, so the surrounding claims still read
  against the state they were written in. **A second bullet in the same section closed with it**: the
  path-drift defect, where `bench.report table` built the results path out of `run_set` and named a
  directory that has never existed while its sibling `bench.report scoreboard` hardcoded the correct
  one. Two generators in one module disagreeing about where their own source lives. Fixed and both
  blocks regenerated; the drift check confirmed it.
- **Rank at intake:** 9 of 64. **Status:** CLOSED 2026-09-14.

## E10 - Rule how BYOR is measured under the measured-only exclusion

- **Target:** `ROADMAP.md`, `docs/explanation/methodology.md`, `docs/internal/skill-template.md`
- **Change:** ROADMAP.md:113 says any skill that cannot be measured against ground truth does not ship, and the v0.2.0 exit gate requires every new component measured to the v0.1.0 bar; BYOR criteria are supplied at run time and cannot be seeded into a criterion-ID-keyed corpus. No ADR, spec or roadmap passage says whether BYOR counts as a component under that clause. Done: a recorded ruling (measured how, or exempt why) before BYOR opens.
- **Why:** Needed to size Option B honestly; without it BYOR either violates the project's own stated rule or requires a rule amendment nobody has made.
- **Evidence:** ROADMAP.md 'Deliberately not doing' section ('Any skill that cannot be measured'); ROADMAP.md v0.2.0 exit-gate line ('every new component in this version built and measured to the same bar as v0.1.0'); docs/explanation/methodology.md section 3 (Bring Your Own Rubric); docs/internal/skill-template.md 'Corpus-module obligation' section; grep of docs/internal/decisions/*.md for byor (0013, 0016, plus the S-02/S-04/S-05 specs, none addressing measurement)
- **Derives from:** Tension between ROADMAP.md's v0.2.0 exit gate, its BYOR E3, and its 'Deliberately not doing' section
- **Size:** M. **Release:** v0.3.0 (was v0.2.0). **Category:** decision. **Confidence:** speculative.
- **Blocks:** E45; the honesty of Option B
- **Depends on:** Nothing; it is itself a prerequisite decision
- **Rank at intake:** 10 of 64. **Status:** ruled 2026-10-24 (recorded 2026-09-11); see ADR 0039 (BYOR measured by parity).
- **Ruled 2026-10-15 by the maintainer:** moves to v0.3.0 at the v0.2.0 cut. The v0.2.0 exit gate,
  re-cut on 2026-09-14, never named this item, and the release does not wait on it.
- **Ruled 2026-10-23 and 2026-10-24 by the maintainer: BYOR is measured by parity.** The flagship's
  own judged criteria are rewritten as a user-supplied rubric and scored against the native path on
  the same corpus. The flagship is `critique-microcopy`, and the published figure carries a fixed
  caveat that a user's rubric is unmeasured. The measured-only rule is unchanged.
  [ADR 0039 (BYOR measured by parity)](../decisions/0039-byor-measured-by-parity.md) records the
  ruling and closes this item.

## E11 - Rule on the two v0.2.0 commitments that vanished: askit-* authoring and CodeQL

- **Target:** `_local/_session-logs/2026-08/2026-08-04_08-27_claude-opus-5_critique-skills-v0.1.0-build-and-release.md`, `_local/initial-plan/02-roadmap.md`, `_local/initial-plan/04-ci-plan.md`
- **Change:** The local plan made every new v0.2.0 component buildable through an agent-skills-toolkit askit-* authoring skill (E9 of _local/initial-plan/02-roadmap.md, with its own exit-gate clause) and scheduled CodeQL for v0.2 in both 04-ci-plan.md and S-07 (CI pipeline spec) Non-Goals. Neither appears in the public ROADMAP.md and no record cuts them. Done: a recorded adopt-or-drop ruling for each, plus a one-pass sweep of the local plans for any other v0.2.0-v0.4.0 line item that failed the same transition.
- **Why:** Whichever shape wins, new components start being authored immediately; once built by hand or without a CodeQL workflow, both commitments become impossible to honor retroactively.
- **Evidence:** _local/_session-logs/2026-08/2026-08-04_08-27_claude-opus-5_critique-skills-v0.1.0-build-and-release.md:57,116-127,163-169; _local/initial-plan/02-roadmap.md:48-58; _local/initial-plan/04-ci-plan.md (Secrets and supply chain section, 'CodeQL adoption follows the family pattern in v0.2'); _local/initial-plan/specs/S-07_ci-pipeline/spec.md:36 (Non-Goals: 'CodeQL (v0.2)'); ROADMAP.md:44-70 (no mention of either item); no hits for 'askit' or 'codeql' anywhere in ROADMAP.md or CHANGELOG.md
- **Derives from:** 2026-08-04 session log decision 'agent-skills-toolkit dogfooding deferred to v0.2' + local roadmap E9 + S-07 spec Non-Goals
- **Size:** S. **Release:** v0.2.0. **Category:** decision. **Confidence:** verified.
- **Blocks:** E12; a defensible v0.2.0 exit-gate declaration
- **Depends on:** E1
- **RULED 2026-09-15: adopt both**, on the maintainer's delegation, after the advisor was asked for
  the final call on the CodeQL half.
- **Ruling 1, `askit-*` authoring: ADOPT, scoped to two skills, in fallback mode.** The question that
  looked like the blocker is not one. `askit-build-skill` is a 45-line SKILL.md plus a generic
  authoring guide and craft rubric, aimed at Bronze conformance and description quality;
  `docs/internal/skill-template.md` is **803 lines** covering `rubric_sources`, the lane manifest,
  criterion tables, severity anchors, and the `scripts/checks.py` wiring that `skill-selftest.py`
  cross-checks against `SKILL.md`. **They are layers, not rivals**, so adopting the mandate
  displaces nothing that makes a critique skill a critique skill.
- **Scope: `askit-build-skill` and `askit-evaluate`, not all six named in the clause.**
  `askit-build-skill` is the one that gates, because once `critique-forms` is hand-built the
  dogfooding commitment cannot be honored retroactively. `askit-evaluate` is on the forms path
  anyway: the plan records that the trigger eval sets have never been run through a grader, and
  forms adds joint-routing cases across all seven skills. `askit-build-samples`, `askit-migrate`,
  `askit-release` and `askit-decision`/`askit-backlog` are deferred to their own item.
- **Mode: fallback, and the ruling says so because the plan requires recording it.** The toolkit is
  **not installed at user scope**; the marketplace cache holds only `pm-skills`. The 2026-08-02 plan
  anticipated this and permits reading `SKILL.md` directly from the sibling checkout, while stating
  that this mode cannot surface packaging or trigger-matching defects. Confirmed twice, by cache
  listing and by a full grep.
- **Two friction findings already exist and had not been filed.** Last session built the 61-item
  backlog with ten custom agents while `askit-backlog` sat unused, and wrote ADR 0034 by hand rather
  than through `askit-decision`. **The mandate has been broken every time since it was written, and
  nobody noticed**, which is itself the most useful datum about the authoring half: it has not yet
  made itself worth reaching for, even inside the family that wrote it. Both are being filed to the
  toolkit's own backlog, as the clause requires.
- **What the ruling is actually buying.** The validator half of the toolkit is adopted, load-bearing
  and proven. The authoring half has **zero uses, ever**, in this repository. `critique-forms` is its
  first real test, and the ruling treats it as one: build through the skill, file the friction, and
  see whether the toolkit absorbs it. Friction that piles up unanswered is an answer too.
- **Ruling 2, CodeQL: ADOPT, and shipped in this same change** as `.github/workflows/codeql.yml`.
  Three of four siblings run CodeQL and this one did not, while carrying **the largest code surface
  in the family**: roughly 33,000 lines of Python and 5,500 of Node, including the generators that
  emit the deployed site's HTML. GitHub's built-in scanning was confirmed `not-configured`, so a
  committed workflow is the path.
- **A correction to the record, because the earlier framing of this ruling was wrong.** It was
  reported that scanning Python would be a first for the family. It would not: **`writing-style-catalog`
  already scans `javascript-typescript` and `python` in a matrix**, over 8,514 lines of Python. This
  repository is following that sibling's shape, not extending the pattern. `pm-skills` and
  `agent-skills-toolkit` scan JavaScript only, which is right for them; `pm-skills` has zero Python.
- **Honest expectation, recorded so no one oversells it later.** CodeQL is built for code handling
  untrusted input at runtime. This code runs at build time on maintainer-controlled inputs, so the
  expected yield is low and some of it will be noise from the corpus and generated fixtures. **The
  case for adopting is structural, not a predicted finding**: the one repository in the family
  without static analysis should not be the one with ten times the code.
- **Deliberately outside the gate.** `codeql.yml` is a separate workflow, so `ci-ok`'s `needs:` is
  unchanged, the `# doc-check` guard does not see it, `AGENTS.md`'s nine-jobs claim stays true, and
  it must never become a required status check. Verified rather than inferred: `npm run gen --check`
  still reports 11 `ci.yml` commands and `ci-ok` gating all 9 jobs after the file landed.
- **The sweep clause, run, and it found a third one.** The local plans were swept for other
  v0.2.0-to-v0.4.0 commitments that failed the same transition. The v0.3.0 items (revision loop, gate
  hardening, cross-library composition) and the Gold-tier and criterion-pruning tracks all survived
  into `ROADMAP.md`. **`Standing tracks` -> `Standards watch` did not**: the local plan commits to
  adopting new Standard minors within one release, `ROADMAP.md` says nothing about it, and the
  commitment is currently unhonored. Recorded as E62 (Standards-watch commitment and the 0.12 pin).
- **Rank at intake:** 11 of 64. **Status:** RULED 2026-09-15; ROADMAP wording is E12's job.

## E12 - Re-cut the v0.2.0 exit gate to match the shape ruling

- **Target:** `ROADMAP.md`
- **Change:** ROADMAP.md:70 transitively requires all three second-wave skills, including the XL dataviz item, before v0.2.0 can close. Done: the exit-gate sentence and the v0.2.0/v0.3.0/v0.4.0+ item lists rewritten to the ruled shape, with the overtaken-item note pattern ROADMAP.md:66 already uses.
- **Why:** Without it the document silently commits to the all-eight-items scope regardless of what was ruled.
- **Evidence:** ROADMAP.md:70 (the exit gate sentence); ROADMAP.md:48-64 (the 8 items it spans); ROADMAP.md:66 (the overtaken-item note pattern)
- **Derives from:** Sub-task hanging off known decision 5
- **Size:** S. **Release:** v0.2.0. **Category:** docs. **Confidence:** likely.
- **Blocks:** Any tagging of v0.2.0
- **Depends on:** E1 and E11. **Both discharged as of 2026-09-15**, E1 ruled 2026-09-11 and E11
  ruled today, so this item is startable. It is absent from the README's ready-now list on
  purpose: that list is derived literally from items whose `Depends on` reads Nothing, and
  loosening the rule to mean "dependencies satisfied" would change what the list asserts without
  saying so.
- **DRAFTED 2026-09-30** with E13 as one draft pull request, at the maintainer's request, for the
  maintainer to edit. The draft carries the 2026-09-14 amendment (forms in, survey out, dataviz
  unscheduled), not the 2026-09-11 shape, and moves each overtaken item to where the ruling put it.
- **CLOSED 2026-10-14.** The maintainer ruled the draft's four questions (Standards-watch line
  added, headings renamed with their old anchors kept, internal gate items kept, Astro history
  trimmed) and approved merging once they were applied. PR 57 merged with them.
- **Rank at intake:** 12 of 64. **Status:** closed 2026-10-14.

## E13 - Update ROADMAP.md's v0.1.x section: two of four verification items are met

- **Target:** `ROADMAP.md`, `docs/internal/release-plans/plan_v0.1.0/S-07_ci-pipeline/spec.md`, `CHANGELOG.md`
- **Change:** The 'Next: v0.1.x' list shows all four verification items as open. CI runtime is measured at 34 seconds and the first live bench.yml dispatch happened (CHANGELOG says it discharged that commitment). Done: those two struck through with dates in the pattern ROADMAP.md:70 already uses, the other two (E15 and E16) left visibly open.
- **Why:** Sub-task of known decision 4: the section that should settle whether the exit gate is honestly met currently reads 4 of 4 open when it is 2 of 4.
- **Evidence:** ROADMAP.md:27-40; ROADMAP.md:33-35 (the four items, none marked complete); ROADMAP.md:70 (the strikethrough pattern used for the site item); docs/internal/release-plans/plan_v0.1.0/S-07_ci-pipeline/spec.md:22-40 (AC-1, AC-4, AC-6 unchecked with reasoning); CHANGELOG.md [Unreleased] 'Added' entry (fidelity-gate run 31988100372, 'discharging the ROADMAP.md v0.1.x commitment to a live run')
- **Derives from:** ROADMAP.md 'Next: v0.1.x' section; S-07 (CI pipeline spec) AC-1 / AC-4
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** An honest v0.1.x exit-gate declaration (decision 4), which per ROADMAP.md:9 gates v0.2.0 opening
- **Depends on:** Nothing
- **DRAFTED 2026-09-30** with E12 as one draft pull request. By the time of drafting, all four
  items were met, not two: AC-1 and AC-6 on 2026-09-14 and AC-4 on 2026-09-15. The fourth, the
  live dispatch, ran and answered its question in the negative, and the draft says so.
- **CLOSED 2026-10-14** with E12, in PR 57.
- **Rank at intake:** 13 of 64. **Status:** closed 2026-10-14.

## E14 - Rule whether a site-guard defect resets the v0.1.x exit-gate clock

- **Target:** `.memsearch/memory/2026-08-26.md`, `_local/_session-logs/2026-09-11_20-18_claude_w8-merge-and-the-fidelity-gate-receipts.md`, `ROADMAP.md`
- **Change:** The gate reads 'two consecutive weeks with no open contract or check defect'; the edit-link guard bug (found and fixed 2026-08-22) is a check defect in the broad reading and not in the narrow one, which moves the earliest opening between 2026-08-31 and 2026-09-05. The 2026-09-11 declaration takes the narrow reading without saying so. Done: one sentence in ROADMAP.md defining 'check defect' as contract and plugin gates, or the broad reading with the later date.
- **Why:** Sub-task of known decision 4: the declaration rests on an unstated interpretive choice in a repo whose standard is to state such choices.
- **Evidence:** .memsearch/memory/2026-08-26.md:8-9 (the question raised and escalated); _local/_session-logs/2026-09-11_20-18_claude_w8-merge-and-the-fidelity-gate-receipts.md:140,183 (the declaration, silent on the question); ROADMAP.md:40 ('two consecutive weeks with no open contract or check defect', still undefined)
- **Derives from:** 2026-08-26 session, decision #2 in a nine-item decision walkthrough
- **Size:** S. **Release:** v0.1.x. **Category:** decision. **Confidence:** likely.
- **Blocks:** Nothing further; the declaration it gated is made.
- **Depends on:** Nothing
- **CLOSED 2026-09-13** by [ADR 0034 (the v0.1.x exit gate is met, and what it does not say)](../decisions/0034-v0.1.x-exit-gate-declaration.md).
  Ruled: **a site-guard defect does count** as a check defect and does reset the clock. The gate
  says "check defect" without qualification and a site guard is a check. Ruled while the answer
  was still free, since every candidate clock start clears two weeks: 2026-08-16 (28 days),
  2026-08-22, the site-guard defect (22 days), and 2026-08-25, when `main` first had branch
  protection at all (19 days). The gate requires 14.
- **What the same ADR declined to declare:** that v0.1.x is finished. E15 and E16, two of the four
  verification items the version is named for, have never been run. The clause measures quiet;
  it does not measure completion.
- **Rank at intake:** 14 of 64. **Status:** CLOSED 2026-09-13.

## E15 - Exercise the tag-guard's negative path from a scratch clone (S-07 AC-4)

- **Target:** `ROADMAP.md`, `CHANGELOG.md`, `docs/internal/execution/P6-report.md`
- **Change:** release.yml's version guard has run live on six tagged releases (positive path only); the only mismatched-tag test is local (GITHUB_REF_NAME=v9.9.9 in P4-report). S-07 (CI pipeline spec) AC-4 (tag-guard from a scratch clone) is still unchecked. Done: one scratch clone, one deliberately mismatched tag, the guard failing on live infrastructure, and the AC checked with the run URL.
- **Why:** Three surfaces independently flagged it as the cheaper of the two open v0.1.x verification items; one scratch-repo test closes it.
- **Evidence:** ROADMAP.md:34; CHANGELOG.md:292 (release.yml tag-triggered, version-guarded); docs/internal/execution/P6-report.md:358 ('release.yml runs it on a throwaway checkout'); docs/internal/execution/P4-report.md:141-143 (only a local mismatch test, not a live one); _local/initial-plan/specs/S-07_ci-pipeline/spec.md:22,56,59; .memsearch/memory/2026-08-25.md:33-37
- **Derives from:** ROADMAP.md v0.1.x E2; S-07 (CI pipeline spec) AC-4
- **Size:** S. **Release:** v0.1.x. **Category:** ci. **Confidence:** likely.
- **Blocks:** Declaring the v0.1.x exit gate fully met with all four sub-items closed
- **Depends on:** Nothing
- **PARTIALLY DONE 2026-09-14.** The guard logic is verified in a scratch clone against five tags,
  including the criterion's exact scenario: `library.json` forced to `0.9.9` against tag `v0.1.6`
  exits 1 and names the offending file while passing the other two manifests. `release.yml` has no
  `continue-on-error`, so a non-zero step fails the job.
- **Still open, and it is a permissions problem rather than a technical one.** The criterion says
  `release.yml` on a test tag, and that workflow is tag-triggered, so the honest test needs a
  pushed tag against a real runner. The recorded preference is a scratch GitHub repository rather
  than a stray tag and a red release run in this public history. The available `gh` token carries
  `repo` but **not `delete_repo`**, so a scratch repository could be created and not cleaned up.
  Unblocking this needs either a token with `delete_repo` or a decision to accept the cleanup by
  hand.
- **CLOSED 2026-09-15.** Run
  [34932832402](https://github.com/product-on-purpose/critique-skills/actions/runs/34932832402).
  Tag `v9.9.9` pushed against manifests reading `0.1.6`: the guard step **failed**, and both the
  RELEASE-NOTES extract and the Create-GitHub-release steps were **skipped**. No release was
  created; the tag was deleted from the remote immediately after.
- **The `delete_repo` blocker was self-inflicted and is withdrawn.** It came from reading "in a
  scratch clone" as "in a scratch repository", carried forward from an earlier session's
  preference for keeping deliberate red runs out of public history. A pushed tag makes GitHub
  check out a clean clone on a runner, so the criterion was satisfiable all along, in this
  repository, with the token already in hand. No token change is needed and none should be made
  for this.
- **What it added, since it was nearly skipped.** Six unit tests already covered the guard's logic
  and `release.yml` had already succeeded on five real tags. Neither covered the negative path on
  real infrastructure. **The guard had never been observed blocking anything**, which is the same
  shape as the `ci-ok` job that would have passed green without `if: always()`, the vacuous Gold
  G1 and G3, and the absent section 7.1 check.
- **Rank at intake:** 15 of 64. **Status:** CLOSED 2026-09-15.

## E16 - Run the live planted-failure checks on GitHub Actions (S-07 AC-1)

- **Target:** `ROADMAP.md`, `docs/internal/execution/P4-report.md`, `CHANGELOG.md`
- **Change:** Each CI job that should fail on bad input needs to actually fail on GitHub infrastructure; the only evidence is seven planted failures failing locally (P4-report) and a 2026-08-25 review counting 1 of 9 categories tested live. Done: a throwaway branch per remaining job category, each run failing on Actions, the AC checked with run URLs.
- **Why:** Three surfaces flagged it; it is the one v0.1.x verification item with no evidence of ever running on real infrastructure, and it directly gates decision 4.
- **Evidence:** ROADMAP.md:33; docs/internal/execution/P4-report.md:134 ('all seven planted failures failed locally and reverted'); CHANGELOG.md (no entry mentioning a live planted-failure run); _local/initial-plan/specs/S-07_ci-pipeline/spec.md:22,56,59; .memsearch/memory/2026-08-25.md:33-37 (1-of-9 and not-started status)
- **Derives from:** ROADMAP.md v0.1.x E1; S-07 (CI pipeline spec) AC-1
- **Size:** M. **Release:** v0.1.x. **Category:** ci. **Confidence:** likely.
- **Blocks:** Declaring the v0.1.x exit gate fully met with all four sub-items closed
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** Both halves of AC-1 run. Locally, a failure planted in each category
  reproduced with that job's own command, tree asserted clean between cases. Live, each plant was
  pushed as its own commit and run on GitHub-hosted infrastructure through PR 42: **8 of 8
  categories saw the job they were aimed at go red, plus a green 15-job control**. Run URLs are in
  the S-07 spec's AC evidence. `ci-ok` failed in all eight reds and passed in the green control,
  which is also the first live evidence that ADR 0033's aggregate gate gates rather than reports.
- **The honest gap:** `audit` was not planted. Failing `npm audit --audit-level=high` needs a real
  vulnerable dependency in a public repository. One of nine categories rests on inspection.
- **Rank at intake:** 16 of 64. **Status:** CLOSED 2026-09-14.

## E17 - Write RELEASE-NOTES.md's Unreleased section and pick the release that absorbs it

- **Target:** `RELEASE-NOTES.md`, `CHANGELOG.md`
- **Change:** RELEASE-NOTES.md says 'Nothing yet' while CHANGELOG.md [Unreleased] carries roughly 35 bullets (fidelity gate's first live result, aggregate CI gate, README Concept C, the site going live). Done: curated notes written and a decision on whether they ship as v0.1.7 or as part of v0.2.0.
- **Why:** Sub-task of decision 4: 'Nothing yet' is verifiably false today and no release can be cut without it.
- **Evidence:** RELEASE-NOTES.md:5-7 ('## Unreleased' followed by 'Nothing yet.'); CHANGELOG.md's [Unreleased] section (approximately 35 bullets, most recent commit 8950878)
- **Derives from:** Stale claim surfaced by comparing RELEASE-NOTES.md against CHANGELOG.md
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Cutting the next release
- **Depends on:** A decision on which release absorbs the content (decisions 4 and 5)
- **Rank at intake:** 17 of 64. **Status:** backlog (recorded 2026-09-11).
- **Recurred, recorded 2026-11-29.** The content this item named shipped in later releases, but the
  same gap is open again: `RELEASE-NOTES.md` says "Nothing yet." under Unreleased, while
  `CHANGELOG.md`'s Unreleased section holds E54, E83's phases and the E84 fix. The item stays open as
  a standing release step: write the curated notes before the next tag.

## E18 - Fix QUICKSTART.md's stale v0.1.0 marketplace-pin claim

- **Target:** `QUICKSTART.md`, `README.md`, `badge/text`
- **Change:** QUICKSTART.md's first install step says the marketplace pins critique-skills to the v0.1.0 tag; it pins v0.1.6 (registry 1.65.0, commit 30ec617). Done: the sentence corrected, ideally to a form that does not hard-code the patch number.
- **Why:** A new user following the getting-started doc literally is told the wrong version is installed in its first paragraph.
- **Evidence:** QUICKSTART.md:11 ('the product-on-purpose marketplace pins critique-skills to the v0.1.0 release tag'); README.md:9 (badge/text confirming v0.1.6 is the pinned release)
- **Derives from:** Stale claim surfaced by comparing QUICKSTART.md against the verified current state
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** Rewritten so it cannot go stale again: the note no longer names a patch
  version at all, and points at the README badge for the current release, since which tag is pinned
  is a property of the marketplace registry rather than of this document.
- **Rank at intake:** 18 of 64. **Status:** CLOSED 2026-09-14.

## E19 - Run the fidelity gate on the sonnet tier

- **Target:** `docs/internal/decisions/0031-fidelity-gate-acceptance-band.md`, `docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md`, `CHANGELOG.md`
- **Change:** ADR 0031 (fidelity gate acceptance band) has only ever validated haiku; sonnet, one of the two pinned tiers the published v0.1.0 numbers rest on, has never produced an envelope through the rewritten harness. Done: a bench.yml dispatch on sonnet across the skill grid, envelopes committed under a runs-dispatch-* root, the acceptance band re-evaluated on that tier.
- **Why:** Half the published measurement basis is currently unreproducible through the shipped harness; this is the first dispatch that changes that.
- **Evidence:** docs/internal/decisions/0031-fidelity-gate-acceptance-band.md; docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md (Amendment, 2026-08-16); CHANGELOG.md:10 ('sonnet, which still cannot complete a cell'); bench/results/runs-dispatch-31988100372/ (haiku envelopes only)
- **Derives from:** ADR 0031 (fidelity gate acceptance band); the 'blocks' field of the sonnet-fix candidates from the bench and adr surfaces
- **Size:** S. **Release:** v0.2.0. **Category:** measurement. **Confidence:** verified.
- **Blocks:** E20 and E26; the 'every listed skill measured' exit-gate clause on the sonnet tier
- **Depends on:** E2; CLAUDE_CODE_OAUTH_TOKEN current; wall-clock for 900s-class runs
- **Review note:** The critic found this item's v0.2.0 tag is a version label, not a real dependency: once E2 (sonnet unblock) lands, nothing else gates it. Treat it as ready the moment E2 is done.
- **DISPATCHED 2026-09-14**, GitHub Actions run
  [34917562578](https://github.com/product-on-purpose/critique-skills/actions/runs/34917562578):
  `critique-clarity`, sonnet tier, k=5, 40 cells (20 skill, 20 baseline). Run through `bench.yml`
  rather than locally, deliberately: the fidelity gate's whole claim is a reproduction on
  infrastructure the maintainer does not control end to end, and a laptop run would not be that.
  The workflow pushes its envelopes to a fresh `bench-results/*` branch for review as a diff; it
  never writes to `main`.
- **Remaining when it lands:** review the branch, commit the envelopes, and re-evaluate ADR 0031's
  acceptance band on the sonnet tier. Expect roughly four hours of wall clock; the one sonnet cell
  measured on 2026-09-13 took 639 seconds.
- **Precedent worth knowing:** the 2026-08-17 haiku dispatch is recorded as a workflow FAILURE that
  still produced 39 usable envelopes, because one cell failed and the job reported that. A red run
  here does not necessarily mean no evidence.
- **DISPATCH LANDED 2026-09-15: 40 of 40 cells written**, no failed step, on branch
  `bench-results/34917562578`. Full coverage, where the 2026-08-17 haiku dispatch managed 39 of 40.
  **The sonnet tier now has complete k=5 coverage for `critique-clarity` for the first time.**
- **Remaining, and it is the next session's first task:** review the branch as a diff, commit the
  envelopes, rescore, and re-evaluate ADR 0031's acceptance band on this tier. Nothing here is
  blocked; it is unstarted.
- **DONE 2026-09-24, and the gate FAILED by its own rule.** Envelopes reviewed, schema-checked and
  committed as `bench/results/runs-dispatch-34917562578/`; the workflow's rewritten `results.json`
  was not taken. `recall_location` 0.920 sits exactly on its band's upper bound; `precision_location`
  0.541 is outside [0.403, 0.466] by 0.075 on a band 0.063 wide, which ADR 0031 rules a failure.
  Most of the move is the judged lane no longer emitting `instances`, and the baseline arm moved
  outside its own precision band too. Full reading in ADR 0031, section "The gate ran on sonnet,
  2026-09-15". Follow-ups are maintainer rulings, filed as E64 (ADR 0030 after the sonnet gate) and
  E65 (clarity's critic and `instances`).
- **Rank at intake:** 19 of 64. **Status:** CLOSED 2026-09-24; gate evaluated, verdict failure.

## E20 - Re-measure critique-usability's Sonnet cell

- **Target:** `ROADMAP.md`, `README.md`, `CHANGELOG.md`
- **Change:** The one precision cell that does not qualify against baseline on its own tier (0.169). Done: the cell re-run through the shipped harness on sonnet and the scoreboard, verdicts and the Known-limitations bullet updated either way.
- **Why:** Named twice in ROADMAP.md as the one unresolved ship qualification; it is one cell once E2 lands.
- **Evidence:** ROADMAP.md:58 (measurement debt bullet 6); README.md:24 (scoreboard row: usability precision 0.169 sonnet); CHANGELOG.md:10 ('sonnet, which still cannot complete a cell'); ROADMAP.md:122
- **Derives from:** ROADMAP.md v0.2.0 E4, sub-E6; retires the 'non-qualifying Sonnet cell' known limitation
- **Size:** S. **Release:** v0.2.0. **Category:** measurement. **Confidence:** verified.
- **Blocks:** Declaring critique-usability unconditionally shipped rather than 'qualified through Haiku'
- **Depends on:** E2 and E19
- **DISPATCHED 2026-09-14**, GitHub Actions run
  [34917728793](https://github.com/product-on-purpose/critique-skills/actions/runs/34917728793):
  `critique-usability`, sonnet tier, k=5, 40 cells. This is the cell that does not qualify against
  baseline on its own tier (location precision 0.169 against 0.181), and which the README's
  Known-limitations bullet and `verdicts.md` both describe.
- **Remaining when it lands:** review the branch, commit the envelopes, rescore, and update the
  scoreboard, `verdicts.md` and the Known-limitations bullet **either way**. A re-measure that
  confirms the cell still does not qualify is as publishable as one that clears it, and the item is
  not done until whichever result it is has been written down.
- **DISPATCH LANDED 2026-09-15: 40 of 40 cells written**, no failed step, on branch
  `bench-results/34917728793`.
- **Remaining:** review the branch, commit the envelopes, rescore, and update the scoreboard,
  `verdicts.md` and the Known-limitations bullet **either way**. A re-measure confirming the cell
  still does not qualify is as publishable as one clearing it, and this item is not done until
  whichever result it is has been written down.
- **RECORDED 2026-09-24: still does not qualify.** Envelopes committed as
  `bench/results/runs-dispatch-34917728793/`. Location precision 0.169 against a re-run baseline of
  0.194, location recall 0.800 against 0.857: within its own run set the skill trails on both, by gaps
  smaller than either arm's repetition spread. Written into `bench/results/README.md` section 2 and a
  dated note in `verdicts.md`. The scoreboard is unchanged because the re-run feeds no published number
  (E63 is why).
- **Remaining, and it is the maintainer's:** the `ROADMAP.md` Known-limitations bullet. Its current
  text says the sonnet tier "wins recall narrowly at a precision cost", which the re-measure no longer
  supports. Proposed wording: "`critique-usability`'s non-qualifying Sonnet cell. Its Haiku tier beats
  baseline outright. Its Sonnet tier did not qualify at v0.1.0 (recall +0.028, precision -0.012), and a
  2026-09-15 re-measure through the shipped harness confirmed it, trailing a re-run baseline on both
  location metrics by margins inside run-to-run spread. The skill ships qualified through Haiku, not
  unconditionally."
- **ROADMAP wording applied 2026-09-25**, on the maintainer's delegation: the Known-limitations
  bullet now records the re-measure. That bullet is a factual claim about a measurement, not an exit
  gate or a promise, which is why it moved while E12 and E13 did not.
- **Rank at intake:** 20 of 64. **Status:** CLOSED 2026-09-25.

## E21 - Backfill the missing fidelity-dispatch cell clarity-001/haiku-r1.json

- **Target:** `bench/results/runs-dispatch-31988100372/critique-clarity/clarity-001`, `bench/results/README.md`, `CHANGELOG.md`
- **Change:** The 2026-08-17 dispatch committed 39 of 40 envelopes; critique-clarity/clarity-001/ holds haiku-r2 through r5 only. ADR 0031 rebuilt its band over the reduced coverage. Done: one bench.yml dispatch scoped to the missing cell and the band re-evaluated at 20 of 20.
- **Why:** Cheapest improvement to the fidelity gate's statistical power; closes a gap the project has already explained around twice.
- **Evidence:** bench/results/runs-dispatch-31988100372/critique-clarity/clarity-001/ directory listing (haiku-r2..r5.json present, haiku-r1.json absent); bench/results/README.md Provenance section, 39 envelopes not the 40 the grid intended; CHANGELOG.md Added entry, coverage came in at 19 of 20 skill cells
- **Derives from:** The fidelity dispatch set being 19 of 20 with clarity-001/haiku-r1.json absent
- **Size:** S. **Release:** v0.1.x. **Category:** measurement. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** GitHub Actions secret CLAUDE_CODE_OAUTH_TOKEN being current, per docs/explanation/the-benchmark-harness.md
- **ATTEMPTED 2026-09-14, and deliberately not completed as written.** The cell was run and it
  succeeded: `critique-clarity` / `clarity-001` / haiku / r1, schema-valid. It was **not committed**,
  and the reason is the point of this entry.
- **Backfilling it would have laundered provenance.** The target directory is
  `bench/results/runs-dispatch-31988100372/`, whose name asserts that its contents came from GitHub
  Actions run `31988100372` on 2026-08-17. This envelope came from a laptop on 2026-09-14, through a
  harness that has changed since (`--timeout` landed the same day). Dropping it in beside 39
  envelopes of different origin would make the directory assert something false about one of its
  twenty files, in the one repository whose entire argument is that a number can be traced to what
  produced it.
- **The premise is also weaker than it looks.** ADR 0031 did not paper over the gap: it rebuilt its
  acceptance band over exactly the coverage obtained, which the ADR names as its own specified
  remedy. The band is therefore already honest at 19 of 20. A month-late cell from a different
  harness would not make it more so.
- **The honest version of this item, if it is wanted:** a fresh `bench.yml` dispatch of
  `critique-clarity` on haiku at k=5, committed as its own run set with its own run id, giving 20 of
  20 from one provenance. That is roughly 40 cells rather than one, and it is a new measurement
  rather than a repair. **Recommend closing this item as not-worth-doing** and keeping ADR 0031's
  rebuilt band, unless a full-coverage haiku re-run is wanted for its own sake.
- **CLOSED 2026-09-15 as not worth doing**, on the maintainer's delegation of the ruling. The
  reasoning recorded above stands unchanged and is the reason: the cell was run and it succeeded,
  and committing it into `runs-dispatch-31988100372/` would have made that directory assert GitHub
  Actions provenance on 2026-08-17 for a file produced on a laptop a month later through a changed
  harness. ADR 0031 rebuilt its acceptance band over exactly the coverage obtained, which the ADR
  names as its own specified remedy, so the gate is already honest at 19 of 20.
- **What closing this does not close.** If full haiku coverage is ever wanted for its own sake, the
  honest version is a fresh `bench.yml` dispatch of `critique-clarity` on haiku at k=5, committed as
  its own run set under its own run id. That is roughly 40 cells and a new measurement rather than
  a repair, so it would be a new item and not this one.
- **Rank at intake:** 21 of 64. **Status:** CLOSED 2026-09-15.


## E22 - Turn on severity_expected scoring

- **Target:** `bench/metrics/claims.py`, `bench/metrics/match.py`, `bench/generator/api.py`
- **Change:** Every planted defect in every corpus manifest already carries severity_expected (the 7 manifests without it are clean controls with no defects) and Claim already carries .severity. What is missing is that match.match_claims_to_defects returns two index sets and discards which claim matched which defect. Done: match.py also returns paired indices, score.py adds a severity-agreement aggregate, results.schema.json gains the field, report.py gains the column, with tests.
- **Why:** Named v0.2.0 measurement debt whose data has sat in every manifest since v0.1.0; the change is one function's return shape plus plumbing.
- **Evidence:** bench/metrics/claims.py:14-19 Claim.severity; bench/metrics/match.py:33-89 especially line 47 return signature; bench/generator/api.py:55,85,241-244 severity_expected validated 1-4; grep of severity_expected across bench/corpus manifests and bench/generator/domains, present in every domain; bench/README.md:194-196; ROADMAP.md:58 (measurement debt bullet 5); bench/corpus/accessibility/accessibility-001.manifest.json
- **Derives from:** ROADMAP.md v0.2.0 E4, sub-E5
- **Size:** M. **Release:** v0.2.0. **Category:** measurement. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing, self-contained within bench/metrics
- **CLOSED 2026-10-14.** `results_version` 1.3.0 adds `severity_agreement` (exact agreement on
  criterion-level matched pairs), via a new `match.match_pairs` that keeps the pairing
  `match_claims_to_defects` discarded. Rescored all three run sets and merged the field by identity
  key; no other field of the 90 entries moved, and `variance.json` still verifies. Two design
  choices, ruled on the maintainer's delegation: criterion-level rather than location-level
  pairs, because severity is a rubric judgment and the baseline has no rubric; and exact agreement
  rather than within-one, because the scale has four steps. **Read the judged lane:** the
  generator plants scripted defects at `checks.py`'s own anchor severity, so scripted agreement is
  1.000 in all 16 cells by design.
- **Rank at intake:** 22 of 64. **Status:** closed 2026-10-14.

## E23 - Write methodology.md's location-level metrics section

- **Target:** `ROADMAP.md`, `docs/explanation/methodology.md`, `bench/results/results.schema.json`
- **Change:** Section 8's Evaluation subsection never defines recall_location or precision_location although results.schema.json v1.1.0 and every published table have carried them since the 2026-07-31 rescore, and location-level is the metric the README scoreboard reports. Done: the section written with the definitions, the resolver behavior per artifact type, and the relationship to criterion-level.
- **Why:** The methodology's explanation of the metric the scoreboard leads with is load-bearing for anyone trying to verify the numbers.
- **Evidence:** ROADMAP.md:58 (measurement debt bullet 2); docs/explanation/methodology.md Section 8 lines 262-291 with no recall_location or precision_location mention; bench/results/results.schema.json (v1.1.0 location fields)
- **Derives from:** ROADMAP.md v0.2.0 E4, sub-E2
- **Size:** M. **Release:** v0.2.0. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-10-15.** `docs/explanation/methodology.md` Section 8 now defines the claim, recall,
  precision and `clean_fp_rate`. It also states the one condition that separates criterion-level
  from location-level matching, says why the location-level cut exists and what each cut is for,
  and summarizes the tolerance rule per artifact type. It links to `bench/README.md` as the
  normative source. The same change corrects the precision bullet, which said genuine unplanted
  findings count in a skill's favor. They count against it, as `bench/README.md` and the scorer
  have always had it.
- **Rank at intake:** 23 of 64. **Status:** closed 2026-10-15.
- **Ruled 2026-10-15 by the maintainer:** lands before the v0.2.0 release is cut. `ROADMAP.md`'s
  v0.2.0 item 1 says this debt is "closed here rather than carried further", and keeping that
  promise costs no paid run.

## E24 - Add an automated evidence-quotes-not-characterizes check

- **Target:** `ROADMAP.md`, `docs/reference/critique-contract.md`
- **Change:** The contract requires a finding's evidence field to quote or measure from the artifact rather than characterize it; nothing enforces it. Done: a validator rule (or contract/validate.py check) with tests, run in CI over golden examples and committed envelopes.
- **Why:** An unenforced contract property drifting silently is the failure class the 0.1.6 release notes admit to; named v0.2.0 measurement debt.
- **Evidence:** ROADMAP.md:58 (measurement debt bullet 4); docs/reference/critique-contract.md (defines the evidence field but no cited automated check for this property)
- **Derives from:** ROADMAP.md v0.2.0 E4, sub-E4
- **Size:** M. **Release:** v0.2.0. **Category:** contract. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-10-14.** `contract/evidence.py` classifies a finding's evidence as a quotation, a
  measurement, or a characterization, with tests in `contract/tests/test_evidence.py` run by the
  `unit-python` CI job. Scope was ruled on the maintainer's delegation: enforced and failing for
  every authored fixture (every golden fixture under `skills/**/examples/golden-*.json`, including
  `skills/_template-fixture/`, and every `examples/<domain>/envelope.json` whose artifact
  resolves), since those are written by this project; reported only, never gating, for committed
  benchmark envelopes under `bench/results/runs*/`, since those are measured model output rather
  than an authored claim. The enforcement test ran clean on first landing: all 120 evidence sites
  across every enforced fixture classified as a quotation or a measurement, so the allowlist of
  known breaches is empty. The report CLI (`python -m contract.evidence report <dir>`), run over
  the two committed benchmark run sets, measured a quotation-or-measurement pass rate of 0.982
  overall on `bench/results/runs` (judged 0.985 of 2148, scripted 0.959 of 293) and 0.972 overall
  on `bench/results/runs-dispatch-37091134037` (judged 0.959 of 634, scripted 0.997 of 319), the
  first published figures for this property.
- **Rank at intake:** 24 of 64. **Status:** closed 2026-10-14.

## E25 - Rewrite verdicts.md as one current-state document

- **Target:** `bench/results/verdicts.md`, `ROADMAP.md`
- **Change:** bench/results/verdicts.md (484 lines) is a 2026-07-31 original, a same-day location-level re-examination inserted into it, and a 2026-08-01 post-calibration amendment prepended, each marked to be read in sequence; the document itself admits the layering debt. Done: one current-state verdict per skill, referencing the ADRs for the history instead of re-deriving it.
- **Why:** A reader reconstructs any skill's current status by mentally applying three patches; named v0.2.0 measurement debt.
- **Evidence:** bench/results/verdicts.md full read: lines 1-35 three-layer preamble and the layering debt is real admission; bench/results/verdicts.md:33 (the amendment note); lines 207-317 the inserted location-level re-examination section; lines 85-206 the post-calibration amendment; bench/results/verdicts.md:36,55,85,207,319,358,390 (layered section headers); ROADMAP.md:58 (measurement debt bullet 3)
- **Derives from:** ROADMAP.md v0.2.0 E4, sub-E3
- **Size:** L. **Release:** v0.2.0. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing (a consolidation, not a re-measurement); ideally after E20 so the usability verdict is final
- **CLOSED 2026-10-15.** `bench/results/verdicts.md` now holds one current-state verdict per skill,
  for all seven shipped skills, each with the gate it shipped under, the figures from
  `results.json`, its weakest point, what would flip it, and the dated harness re-measurements as
  caveats. History is cited to the ADRs rather than re-derived. The layered record it replaced is
  recoverable at commit `a852b52`, and the file says so. No verdict moved. The four anchors other
  pages link to are kept.
- **Rank at intake:** 25 of 64. **Status:** closed 2026-10-15.

## E26 - Calibrate a per-lane consistency threshold (v2)

- **Target:** `ROADMAP.md`, `README.md`
- **Change:** The 0.309 floor is a provisional number measured once on one run set and the README's NOTE callout leads with it. Done: a calibrated per-lane threshold published with its method, replacing the floor in README, methodology, verdicts and the Known-limitations bullet.
- **Why:** A public floor number with an unpublished, single-measurement method is a gap in the receipts argument; it cannot be calibrated honestly until both tiers run.
- **Evidence:** ROADMAP.md:60; README.md:12 (the NOTE callout leading with 0.309); ROADMAP.md:120 (Known limitations: 'The 0.309 consistency floor')
- **Derives from:** ROADMAP.md v0.2.0 E5; retires the '0.309 consistency floor' known limitation
- **Size:** L. **Release:** v0.2.0. **Category:** measurement. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing. Was E2 and E19 (sonnet dispatches actually completing); E2 closed
  2026-09-13 and E19 closed 2026-09-24 with its envelopes committed.
- **UNBLOCKED 2026-09-24.** Worth knowing before starting: on the sonnet clarity re-run the judged
  lane's consistency is 0.277 against 0.418 committed, and the scripted lane's rose from 0.768 to
  0.907, so the two lanes moved in opposite directions between run sets.
- **BLOCKED on E19, 2026-09-14.** Calibrating a per-lane threshold needs sonnet-tier consistency
  data from a single provenance, which is exactly what run 34917562578 is producing. Nothing else
  gates it.
- **Newly cheaper than it was.** `results_version` 1.2.0 (E6) now emits a `judged` and a `scripted`
  entry per cell alongside `overall`, so per-lane consistency is a field to read rather than a
  scorer to re-run. The first thing the lane split showed is directly relevant: on
  `critique-clarity` / haiku the scripted lane scores 0.853 precision against the judged lane's
  0.11. A single pooled floor across two lanes that behave that differently is the thing v2 exists
  to replace.
- **UNBLOCKED 2026-09-15.** E19's dispatch landed at 40 of 40, so the sonnet-tier consistency data
  this item needs now exists on `bench-results/34917562578` and only needs committing.
- **CLOSED 2026-10-15 by
  [ADR 0038 (consistency threshold v2)](../decisions/0038-consistency-threshold-v2-per-tier-floors.md).**
  The maintainer ruled the recommended option on all three decisions. The overall-lane floor is set
  per tier: 0.450 on sonnet, the lowest current-harness figure among the core skills
  (`critique-clarity`, run `34917562578`), and 0.309 on haiku, carried from ADR 0022 until the core
  skills have current-harness haiku data. The scripted lane's expected value is 1.000, reported and
  not gated until E73 lands. The judged lane is a diagnostic with no threshold. The sonnet floor is
  not in any published `results.json`, which makes E63 the item that restores the rule it breaks.
- **Rank at intake:** 26 of 64. **Status:** closed 2026-10-15.

## E27 - Isolate the bench harness from the working tree it measures

- **Target:** `docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md`, `bench/run_bench.py`, `working-tree-copy/staging-of-the-plugin-itself`
- **Change:** ADR 0030 (replace the API key in the bench harness) records a probe run leaving a copy of the staged artifact inside skills/critique-clarity/, caught only because the conformance gate flagged an un-inventoried file; run_bench.py still points --plugin-dir at the live tree. Done: runs execute against a copy of the plugin (or a git worktree) and a post-run cleanliness assertion fails the run on any stray write.
- **Why:** It has already happened once; a stray write from a live dispatch could corrupt corpus fixtures or git state, the evidence chain the credibility rests on.
- **Evidence:** docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md:279-289; bench/run_bench.py (no working-tree-copy/staging-of-the-plugin-itself mechanism, only staged_artifact() for the corpus file)
- **Derives from:** ADR 0030 (replace the API key in the bench harness)
- **Size:** M. **Release:** v0.2.0. **Category:** measurement. **Confidence:** verified.
- **Blocks:** A fully-trusted live bench.yml dispatch on sonnet or any delegating tier
- **Depends on:** Nothing
- **CLOSED 2026-10-15.** `staged_plugin()` in `bench/run_bench.py` gives every skill cell a fresh
  copy of the plugin, and the CLI loads the copy instead of the live tree. The copy leaves out
  `bench/`, every `examples` directory, version control, local state and build output, and keeps
  `docs/` because the critic reads it. The copy is hashed before and after each cell: a modified or
  deleted file fails the cell and writes no envelope, and an added file is reported and discarded.
  Git's view of the live tree is read before and after the grid, and any change outside `--out-dir`
  fails the run before scoring. The work found a second leak: since 2026-10-14
  `skills/critique-forms/examples/artifacts/golden-05.html` had been a byte copy of the corpus
  artifact `forms-003.html`, with its expected findings beside it, inside the plugin directory. No
  committed measurement ran `critique-forms` in that window. A test now fails if any staged file is
  byte-identical to a corpus file.
- **First live run through the copy, 2026-10-15:** a local probe ran one `critique-clarity` cell on
  haiku at k=1 against `clarity-001`, at harness commit `ae047a2`. It made one model call and
  wrote one valid envelope with 10 findings, five scripted and five judged, including the planted
  `PLAIN-MAIN-IDEA-FIRST`. The plugin copy and the live tree were both unchanged afterwards. The
  copy, its two snapshots and its cleanup took about 3.5 seconds of a 4 minute 45 second cell. The
  probe ran under Claude Code 2.1.301, one patch above the pin, so it shows that the staged copy
  loads and runs. It does not exercise the dispatch path at 2.1.300.
- **Rank at intake:** 27 of 64. **Status:** closed 2026-10-15.
- **Ruled 2026-10-15 by the maintainer:** lands before the v0.2.0 release is cut, for the reason
  recorded on E23. `ROADMAP.md` names this item and E28 (CLI version pin) in one bullet, so E28
  lands with it.
- **Ruled 2026-10-15 by the maintainer, on the stray-write policy:** a modified or deleted file in
  the copy fails the cell, and an added file is reported and discarded. This replaces "fails the
  run on any stray write" in the Change line above. Every `SKILL.md` tells the model to write
  `findings.json` after changing into its skill directory, so an added file is expected behavior,
  and an added file in a throwaway copy reaches nothing.
- **Ruled 2026-10-15 by the maintainer, on `golden-05`:** the shipped golden stays as it is. The
  corpus and its answer keys are already public in the repository, so the only risk was a model
  reading them during a benchmark run, and the copy now leaves out every `examples` directory.

## E28 - Pin or record the Claude Code CLI version bench.yml installs

- **Target:** `.github/workflows/bench.yml`, `anthropic-ai/claude-code`, `docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md`
- **Change:** bench.yml runs npm install -g @anthropic-ai/claude-code unpinned, and no envelope run block records a CLI or harness version, so two dispatches months apart could run under different CLI builds with nothing in the committed evidence to tell them apart. Done: a pinned version in bench.yml, and either a harness_version field in the run block (contract minor bump) or the CLI version recorded in the run-set provenance note.
- **Why:** ADR 0030's reproducibility argument for the CLI-bundled skills namespace rests on the CLI being pinned, and the first real dispatch has already happened without it; every further dispatch is an incomplete receipt.
- **Evidence:** .github/workflows/bench.yml:74 (`npm install -g @anthropic-ai/claude-code`, no version); docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md lines ~268-272 ("a property of the pinned runtime"); contract/critique-contract.schema.json `run` object fields (no CLI/harness-version field); docs/internal/release-plans/plan_v0.1.0/S-07_ci-pipeline/spec.md:87 (NFR: "Workflows pin action versions by SHA")
- **Derives from:** ADR 0030 (replace the API key in the bench harness) and S-07 (CI pipeline spec) Non-Functional Requirements
- **Size:** S. **Release:** v0.2.0 (was v0.1.x). **Category:** ci. **Confidence:** verified.
- **Blocks:** Nothing directly; weakens reproducibility of every future dispatch
- **Depends on:** Nothing
- **CLOSED 2026-10-15.** `bench.yml` installs `@anthropic-ai/claude-code@2.1.300`, and
  `bench/run_bench.py` carries the same version as `PINNED_CLI_VERSION`. Three tests in
  `bench/tests/test_bench_workflow.py` fail if the install is unpinned, duplicated, or different from
  the constant. A live run prints the CLI version it finds and warns on a mismatch. It also writes
  `harness-provenance.txt` into its `--out-dir` before the first model call, with the CLI version,
  the pin, the Python version, the harness commit, the working-tree state, the skills, the tiers and
  k. This took the "provenance note" option rather than a contract bump: a `.txt` is invisible to
  every envelope walker. The eight dispatch directories committed before the pin have their CLI
  versions inferred from npm publish times in `bench/results/README.md`, with the inference stated.
  2.1.300 is the version the four 2026-10-14 runs most probably used.
- **Rank at intake:** 28 of 64. **Status:** closed 2026-10-15.
- **Moved to v0.2.0 on 2026-10-15.** The maintainer ruled that the v0.2.0 measurement debt lands
  before the cut (see E23). `ROADMAP.md`'s v0.2.0 item 1 names this pin in the same bullet as E27
  (harness isolation), and v0.1.x is closed, so the item moves with E27.

## E29 - Make release.yml's re-run suite match what it claims to run

- **Target:** `.github/workflows/release.yml`, `AGENTS.md`, `scripts/gen-plugin-manifest.mjs`
- **Change:** release.yml re-runs 7 of ci.yml's 9 gating jobs, never smoke (fresh-install crash class) or build-site, while its header comment and AGENTS.md:186 claim full parity and the drift job's coverage check scopes itself to ci.yml only. Done: either add the two steps (smoke no-deps before pip install) or narrow both comments and record why the release gate excludes them.
- **Why:** A release is pending with 35 unreleased bullets and the release gate cannot catch the exact failure class (a fresh install crashing while 784 tests passed) that motivated smoke.py; nothing would ever alarm on the gap widening.
- **Evidence:** .github/workflows/release.yml (7 steps, no smoke.py or check-site.mjs call, header comment lines 3-5); AGENTS.md:186; AGENTS.md:79-89 (9-row CI table); scripts/gen-plugin-manifest.mjs:108-111 (checkAgentsDocCoverage docstring, scoped to ci.yml only); docs/internal/decisions/0033-aggregate-ci-gate.md:30
- **Derives from:** S-07 (CI pipeline spec) Requirements section and ADR 0033 (aggregate CI gate)
- **Size:** S. **Release:** v0.1.x. **Category:** ci. **Confidence:** verified.
- **Blocks:** Nothing directly; leaves the release gate weaker than the PR gate
- **Depends on:** Nothing
- **Rank at intake:** 29 of 64. **Status:** CLOSED 2026-10-29, ruled on the maintainer's delegation.
- **Ruling: add the steps, not narrow the comments, except for build-site.** `release.yml` now runs
  `smoke` (both assertions, the first before any `pip install`) and the site-tree audit, so it re-runs
  every `ci.yml` command except `build-site`'s. A release publishes no site, and `deploy-pages.yml`
  already builds and guards it from `main` with that job's recipe. The header comment and `AGENTS.md`
  say so. The drift job now fails if the gap reopens: `scripts/lib/release-parity.mjs` requires
  `release.yml` to run every `# doc-check` command outside the jobs it excludes by name with a reason,
  and `scripts/tests/release-parity.test.mjs` holds it.

## E30 - Fix two gaps in skill-template.md before the next skill is built from it

- **Target:** `docs/internal/skill-template.md`, `evals/joint-routing.eval.json`, `CHANGELOG.md`
- **Change:** The template's directory shape omits the skills/critique-<domain>/README.md every shipped skill carries to satisfy the G8 folder-readme rule (so a from-template build trips the family gate at step 13), and its 13-step checklist never mentions evals/joint-routing.eval.json although test_the_fixture_covers_every_skill fails CI the moment a seventh skill directory exists, and the fix needs new contested cases plus edits to the six existing descriptions and a manual k>=3 hand-scoring run. Done: both added to the template, with the cross-skill cost stated.
- **Why:** These surface as a gate failure and a confusing CI failure the first day work on critique-deck begins; two paragraphs now save a debugging session then.
- **Evidence:** docs/internal/skill-template.md:15-16, 34-48, 783-786 (step 13, npm run check / family gate); docs/internal/skill-template.md:760-786 (no mention of evals/joint-routing.eval.json anywhere); CHANGELOG.md's 'Two documentation findings surfaced, both invisible at the gate's default level' entry (G8 folder-readme rule); skills/critique-clarity/README.md and its five siblings, present on disk; scripts/tests/test_joint_routing_eval.py (test_the_fixture_covers_every_skill and test_contested_pairs_name_each_other_in_their_descriptions); evals/README.md:20-21, 35-38; ROADMAP.md line 52 (critique-deck named first)
- **Derives from:** docs/internal/skill-template.md's own directory-shape section and checklist, stale against the gate and tests they must satisfy
- **Size:** S. **Release:** v0.1.x. **Category:** skills. **Confidence:** verified.
- **Blocks:** A clean from-template build of N1 (critique-deck)
- **Depends on:** Nothing
- **DONE 2026-09-25, and it found three more gaps than it named.** Both named gaps are fixed: the
  folder `README.md` is in the directory shape and the checklist, and joint routing is a checklist
  step stating its cost to the other six skills (new contested cases, boundary clauses in existing
  descriptions, a hand-scored run on both tiers). The three found while fixing them were worse:
  **the template had not been edited since 2026-07-31**, so its pass 4 still said to rank and bound
  by hand (the assembler landed in v0.1.5 and was absent from the directory shape too), its
  delegation stanza still omitted the skill directory (the v0.1.6 fix for the month in which no
  delegated sonnet run completed), and `scripts/tests/test_delegation_contract.py` pins the skill
  count at 6 and fails on a seventh skill exactly as the joint-routing test does. A skill copied from
  the old text would have reintroduced two fixed defects. Also corrected: the six shipped skill
  READMEs' inventories, which omitted `merge.py`.
- **Rank at intake:** 30 of 64. **Status:** CLOSED 2026-09-25.

## E31 - Add criterion-table completeness to skill-selftest.py

- **Target:** `docs/internal/skill-template.md`, `scripts/skill-selftest.py`, `scripts/gen-site.mjs`
- **Change:** skill-template.md:404-405 rules that every ID in checks.scripted or checks.judged has exactly one row in the references table; skill-selftest.py's table check only verifies an Operationalization column exists and carries no quotes. The rule holds today (96 IDs, zero duplicates, hand-verified) by author diligence only; gen-site.mjs:507-508 guards cross-skill duplicates but not completeness. Done: the self-test cross-references table IDs against the declared lane lists.
- **Why:** The next criterion edit (a seventh skill, or the pruning pass) can silently add or drop a row with no CI signal.
- **Evidence:** docs/internal/skill-template.md:404-405 and 713-728; scripts/skill-selftest.py (check_paraphrase_heuristic function, ~lines 750-806, no ID cross-reference present); scripts/gen-site.mjs:507-508 (duplicate-ID guard only)
- **Derives from:** docs/internal/skill-template.md's own stated criterion-table completeness rule, currently unenforced
- **Size:** S. **Release:** v0.1.x. **Category:** skills. **Confidence:** verified.
- **Blocks:** Nothing today; protects the registry at the next skill or pruning pass
- **Depends on:** Nothing
- **CLOSED 2026-10-29**, ruled on the maintainer's delegation. `check_criterion_table_completeness`
  in `scripts/skill-selftest.py` cross-references `checks.scripted`/`checks.judged` against every
  `references/*.md` criterion-table row, under three new rules:
  `criterion-table-row-missing`, `criterion-table-row-duplicate`, and
  `criterion-table-row-undeclared`. All 7 registered skills pass unchanged (125 declared IDs, zero
  drift found).
- **Rank at intake:** 31 of 64. **Status:** CLOSED 2026-10-29.

## E32 - Close S-03 AC-3: flip the checkbox and add a corpus-composition CI check

- **Target:** `docs/internal/release-plans/plan_v0.1.0/S-03_bench-harness/spec.md`, `docs/internal/execution/P2-report.md`, `bench/generator/verify.py`
- **Change:** S-03 (bench harness spec) AC-3 (corpus composition: >=20 artifacts, >=3 per core domain, >=1 clean per core domain) is still unchecked although P2-report's CORPUS row and a live recount (23 artifacts, 4/3/4/4/4/4) clear it; and the corpus CI job only checks sha256 reproducibility, so deleting artifacts or adding a domain without a clean example would pass every job. Done: one test asserting the thresholds, wired into the corpus job, and the AC checked with a citation.
- **Why:** The composition guarantees are true only because nobody has touched them since a one-time manual audit; the paperwork half is minutes and the check half is one test.
- **Evidence:** docs/internal/release-plans/plan_v0.1.0/S-03_bench-harness/spec.md:22,26-29,74; docs/internal/execution/P2-report.md CORPUS row; bench/generator/verify.py ('Regenerate and compare every sha256'); bench/generator/__main__.py `_cmd_verify`; .github/workflows/ci.yml corpus job; live recount: bench/corpus/{accessibility,argument,clarity,docs,microcopy,usability}/*.manifest.json = 4,3,4,4,4,4 = 23 total; grep across bench/ and scripts/ for AC-3's numeric thresholds returns no hits
- **Derives from:** S-03 (bench harness spec) AC-3
- **Size:** S. **Release:** v0.1.x. **Category:** ci. **Confidence:** verified.
- **Blocks:** Nothing; latent regression risk
- **Depends on:** Nothing
- **Rank at intake:** 32 of 64. **Status:** backlog (recorded 2026-09-11).
- **CLOSED 2026-10-29**, ruled on the maintainer's delegation. The checkbox is flipped. The corpus
  now holds 7 skill domains (accessibility, argument, clarity, docs, forms, microcopy, usability),
  28 artifacts, 5/3/4/4/4/4/4, one clean artifact each. Every AC-3 threshold clears with margin.
  `verify_composition` in `bench/generator/verify.py` now checks this. It is wired into
  `python -m bench.generator verify --corpus bench/corpus`, the existing corpus CI job, so no new
  job was added. It enforces, on every run: >=20 artifacts total, >=3 per domain, >=1 clean per
  domain. The check applies this to every domain backing an active skill, not only to the original
  three S-05-labeled "core" domains. S-05's spec line 71 gives every skill's domain the identical
  per-skill floor, and P2-report.md's own note already says the flat bar holds for all six launch
  domains, not only the three core ones. `toy` is excluded, since it is a harness fixture and never
  a shipped skill. Six new tests in `bench/generator/tests/test_verify.py` cover it.

## E33 - Correct ROADMAP's Gold-tier bullet (3 of 4 done) and decide the tier declaration

- **Target:** `ROADMAP.md`, `scripts/check.mjs`, `.agent-skills-toolkit/scripts/tier-report.mjs`
- **Change:** ROADMAP.md:81 bundles chain/hook evaluation, folder-README and docs-frontmatter completion, and source docblocks as pending v0.3.0 groundwork. A live run of the pinned toolkit (node scripts/check.mjs --strict; tier-report --json) shows zero blockers to Advanced/Gold: G4, G5, G7, G8, G9, G10 pass on real content; only G1 (hook documentation) and G3 (library regression/eval coverage) pass vacuously because the repo declares no hooks and no chain contract. The roadmap surface's 'complete folder-README/frontmatter/docblocks' candidate is superseded by this. Done: the bullet narrowed to chain/hook coverage, and a recorded decision on whether and when library.json declares tier: advanced (CHANGELOG calls it 'a separate decision' that nothing tracks), noting agents/ must never get a folder README per RELEASE-NOTES 0.1.2.
- **Why:** An inaccurate roadmap risks redoing finished conformance work, and the tier-declaration decision is free-standing with nobody queuing it.
- **Evidence:** ROADMAP.md:81 (v0.3.0 bullet); live run: `node scripts/check.mjs --strict` -> "Tier: Convergent (no blockers detected)"; `node .agent-skills-toolkit/scripts/tier-report.mjs "$(pwd)" --json` -> {"tier":"convergent","satisfies":["universal","convergent"],"blocked":{},"declaredTier":"convergent"}; .agent-skills-toolkit/docs/reference/gold-checks.md (G1-G10 table with conditional flags); CHANGELOG.md [Unreleased] 'Changed' entry; library.json:6 (tier: convergent); .agent-skills-toolkit/scripts/check.mjs:31 (--strict bypasses applyStandardDowngrade); RELEASE-NOTES.md 0.1.2 entry ('The subagent nobody wrote' - agents/ must not get a folder README)
- **Derives from:** ROADMAP.md v0.3.0 section and CHANGELOG.md [Unreleased] 'Changed' entry
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing; clarifies real v0.3.0 scope
- **Depends on:** Nothing for the correction; the tier declaration is a maintainer call
- **Review note:** Retagged from v0.2.0 to v0.1.x by the critic: the correction half depends on nothing, and every other zero-dependency doc fix is v0.1.x.
- **Rank at intake:** 33 of 64. **Status:** backlog (recorded 2026-09-11).
- **Correction half done 2026-10-23,** when the v0.3.0 exit gate was set. The Gold-tier bullet, now
  under v0.4.0+, names only chain and hook coverage (G1 and G3), and says the folder READMEs, docs
  frontmatter and source docblocks already pass the strict gate. A strict run that day still reported
  "Tier: Convergent (no blockers detected)". The tier-declaration half is still open.
- **CLOSED 2026-10-30.** The maintainer ruled the tier-declaration half on the triage's
  recommendation: `library.json` keeps `tier: convergent`. Gold's G1 (hook documentation) and G3
  (chain eval coverage) pass only vacuously, because the plugin declares no hooks and no chain
  contract, and declaring Advanced on vacuous passes would claim more than the plugin shows. Revisit
  when N4 (the revision-loop chain) ships its chain contract and G3 evaluates real edges.
- **Revisit condition met 2026-11-13.** N4 merged, G3 now evaluates seven real edges, and E55
  (chain and hook evaluation coverage) closed. G1 still passes only because no hooks exist, which
  is a true statement about the plugin rather than a gap.
- **Ruled 2026-11-13: keep `tier: convergent`.** The maintainer chose to keep the declared tier
  after the revisit condition was met, although the tier report shows no Gold check blocked. The
  ruling sets no new revisit condition, so a later move to `tier: advanced` is a fresh maintainer
  decision.

## E34 - Close the SKIP_DIRS carry-forward note - fixed upstream and already adopted

- **Target:** `.agent-skills-toolkit/scripts/lib/fs-utils.mjs`, `CHANGELOG.md`, `.github/workflows/ci.yml`
- **Change:** RC-HANDOVER and the P6/P7 reports carry a 'file an upstream issue' item for agent-skills-toolkit's SKIP_DIRS missing Python cache dirs. The pinned TOOLKIT_REF (cafe6b69) already includes __pycache__ and .pytest_cache via the toolkit's PR #189, which CHANGELOG names as adopted. Done: the note marked closed with the commit; this dispositions one of RC-HANDOVER's four not-re-verified items.
- **Why:** Filing an issue for an already-fixed defect wastes a maintainer session; the note itself is what is stale.
- **Evidence:** .agent-skills-toolkit/scripts/lib/fs-utils.mjs:20-30 (SKIP_DIRS includes __pycache__, .pytest_cache); .agent-skills-toolkit git log showing commit 9439699 ('fix: grade plugins against their own tree, not this toolkit's', #189) pre-dating the pinned cafe6b69 checkout; CHANGELOG.md [Unreleased] 'Changed' entry naming PR #189 and the TOOLKIT_REF bump; .github/workflows/ci.yml and release.yml env.TOOLKIT_REF
- **Derives from:** docs/internal/execution/RC-HANDOVER.md 'Carry to v0.2' list
- **Size:** S. **Release:** v0.1.x. **Category:** hygiene. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 34 of 64. **Status:** CLOSED 2026-10-29. No issue was filed. The toolkit's
  PR #189 (commit `9439699`) added both directories, the pinned `TOOLKIT_REF` descends from it, and
  `docs/internal/execution/RC-HANDOVER.md`'s carry-forward bullet now says so.

## E35 - Run plugin-dev:plugin-validator and plugin-dev:skill-reviewer, or record why not

- **Target:** `docs/internal/execution/RC-HANDOVER.md`, `docs/internal/execution/P7-report.md`, `CHANGELOG.md`
- **Change:** Both external validators were named in release plan phase B5 and RC-HANDOVER as 'never run against this release'; a grep of every CHANGELOG entry through v0.1.6 confirms neither has run six releases later. Done: run both against the next release candidate and record findings, or a one-line decision that they are not worth running and why. This confirms one of RC-HANDOVER's not-re-verified items as still open.
- **Why:** Release-engineering hygiene explicitly named in the plan; a deliberate decision beats letting it age across every subsequent release.
- **Evidence:** docs/internal/execution/RC-HANDOVER.md:121-122; docs/internal/execution/P7-report.md:133-134; `grep -n 'plugin-validator\|skill-reviewer' CHANGELOG.md` returns no matches
- **Derives from:** Release plan implementation phase B5, docs/internal/release-plans/plan_v0.1.0/implementation/IMPL-B-skills-to-rc.md
- **Size:** S. **Release:** v0.3.0 (was v0.2.0). **Category:** ci. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Ruled 2026-10-15 by the maintainer:** moves to v0.3.0 at the v0.2.0 cut. The v0.2.0 exit gate,
  re-cut on 2026-09-14, never named this item, and the release does not wait on it.
- **CLOSED 2026-10-23.** Both validators ran against `main` at `4c31c59`, as read-only Sonnet
  subagents, and `claude plugin validate .` ran beside them. The plugin loads cleanly. Of 14
  findings, none was both mechanical and outside a `SKILL.md`, so none was applied. Five are listed
  for their skills' next versions and one for the critic subagent's. Two are left for the
  maintainer: the empty `keywords` and the missing icon. The other six need no change. Every finding and its disposition is in
  `docs/internal/execution/E35-validator-run.md`.
- **R2, R3, R4, V1 and V2 fixed in E73's build (2026-10-26), per D6 of
  [E73's spec](../release-plans/_unassigned/E73_merge-runs-scripted-lane/spec.md).** critique-clarity's
  scope list now names `critique-forms`; critique-microcopy's frontmatter lane lists are now in
  ascending ID order; critique-docs's one `docs/reference/severity-scale.md` citation now matches
  the six siblings' plain-path form (R4 and V1 together); the critic's `run.model` wording no
  longer says "pinned". `docs/internal/execution/E35-validator-run.md` records each updated
  disposition. **R1 (critique-docs's description) still waits** for its own change, measured by the
  trigger evals rather than the bench.
- **Rank at intake:** 35 of 64. **Status:** closed 2026-10-23.

## E36 - Confirm or deprecate the reserved selector field per ADR 0012's own RC question

- **Target:** `docs/internal/decisions/0012-location-grammar-freetext-plus-reserved-selector.md`, `docs/internal/release-plans/plan_v0.1.0/S-02_critique-contract/spec.md`, `bench/results/runs`
- **Change:** ADR 0012 (location grammar: free text plus reserved selector) deferred the field's fate to RC with one question: did any launch skill find selector insufficient or unnecessary? No ADR or handover entry answers it, and no committed skill example or bench envelope populates it. Done: a dated answer appended to ADR 0012 and, if unnecessary, the field deprecated (not deleted) in contract 1.1.
- **Why:** A self-described RC checkpoint left permanently unanswered undercuts the 'frozen finding contract' claim, and the v0.1.x exit gate is about to be declared.
- **Evidence:** docs/internal/decisions/0012-location-grammar-freetext-plus-reserved-selector.md:44; docs/internal/release-plans/plan_v0.1.0/S-02_critique-contract/spec.md:98; grep for selector across skills/*/examples/*.json and bench/results/runs* returned zero matches with real content
- **Derives from:** ADR 0012 (location grammar: free text plus reserved selector)
- **Size:** S. **Release:** v0.1.x. **Category:** contract. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing for the answer; the deprecation ships with N4's contract 1.1.0 (added
  2026-10-30)
- **Rank at intake:** 36 of 64. **Status:** backlog (recorded 2026-09-11).
- **Ruled 2026-10-30: unnecessary, so deprecated in contract 1.1.0.** No shipped skill writes
  `selector`, and no committed envelope, golden example or bench run contains it. The dated answer is
  appended to ADR 0012, and [ADR 0042 (contract 1.1.0)](../decisions/0042-contract-1-1-0-iteration-revision-brief-selector.md)
  records the deprecation with the other two 1.1.0 changes. **The answer half is done. The
  deprecation is not built:** it ships in contract 1.1.0, which N4's build produces, so this item
  now depends on N4.
- **Closed 2026-11-29 (status corrected).** The deprecation was built in PR 130 (contract 1.1.0) and
  released in v0.3.0 on 2026-11-13, so both halves are done.

## E37 - Run the TOULMIN-HEDGE-DENSITY false-positive check ADR 0017 named, and fix TOULMIN.md's future tense

- **Target:** `docs/internal/decisions/0017-argument-lane-split-scripted-assists-as-criteria.md`, `skills/critique-argument/references/TOULMIN.md`, `bench/results/README.md`
- **Change:** ADR 0017 (critique-argument lane split: scripted assists as criteria) said the first thing P3 should look at is a false positive on cautious clean prose. P3 ran a month ago, but references/TOULMIN.md's Thresholds section still says P3 is where they get their first evidence, and bench/results/README.md publishes only an aggregate clean-artifact figure. Done: the criterion checked against a deliberately hedge-heavy clean artifact, the result recorded, TOULMIN.md updated to past tense with the numbers.
- **Why:** A named, self-identified risk on a shipped skill's only fully-scripted criterion, cheap to check.
- **Evidence:** docs/internal/decisions/0017-argument-lane-split-scripted-assists-as-criteria.md (Consequences, 'the failure it should look for is a false positive on a clean corpus artifact'); skills/critique-argument/references/TOULMIN.md:91-95; bench/results/README.md:287-292
- **Derives from:** ADR 0017 (critique-argument lane split: scripted assists as criteria)
- **Size:** S. **Release:** v0.1.x. **Category:** skills. **Confidence:** likely.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 37 of 64. **Status:** backlog (recorded 2026-09-11).
- **CLOSED 2026-10-29**, ruled on the maintainer's delegation. Ran the check ADR 0017 named,
  against two hand-built, well-formed arguments (a signposted claim, specific grounds, a warrant, a
  qualifier, a rebuttal), neither carrying a planted defect. The first hedges heavily throughout,
  since almost every claim in it genuinely rests on an unproven projection; `checks.py` fires
  TOULMIN-HEDGE-DENSITY at severity 3 (5 of 6 sentences, ratio 0.83). The second hedges only its
  three genuinely uncertain claims and states the rest as settled fact; `checks.py` still fires
  TOULMIN-HEDGE-DENSITY, at severity 2 (3 of 8 sentences, ratio 0.38), just above the 0.35 fire
  line. Both are real false positives, confirming the risk ADR 0017's Consequences section named
  rather than merely restating it; the second matches that section's own wording most closely
  ("a threshold set too low would fire on the artifacts most careful about their own qualifiers").
  Per this item's own instruction, `checks.py` is unchanged; a recalibration decision belongs to a
  later effort, not this one. Both fixtures and results are held in
  `skills/critique-argument/scripts/tests/test_checks_argument.py`. `references/TOULMIN.md`'s
  Thresholds section now says, in the past tense, that the bands are uncalibrated and what the
  fixture check read. It is kept to two neutral sentences because the critic reads that file at
  run time, and no threshold, lexicon or reported wording changes. Whether to recalibrate is filed
  as E75 (hedge-density recalibration), because moving a threshold changes what a shipped skill
  reports. A corpus-level measurement of this criterion's false-positive rate is still open.

## E38 - Measure critique-accessibility's location fix on id-poor markup

- **Target:** `docs/internal/decisions/0028-post-calibration-verdict-accessibility-clears-ac-6.md`, `bench/results/README.md`, `ROADMAP.md`
- **Change:** ADR 0028 (post-calibration verdict: critique-accessibility clears AC-6) names its weakest assumption: the corpus is unusually id-rich and how much of the 0.176-to-0.988 gain survives on markup without ids is unmeasured; it handed 'measure the id-poor case before v0.2' to the orchestrator. No id-poor artifact exists in bench/corpus/accessibility/ and ROADMAP's measurement-debt list omits it. Done: one id-poor accessibility artifact added to the corpus and the location metrics re-run on it.
- **Why:** This is the result that discharged v0.1.0's only release-blocking benchmark failure; if the gain is a corpus artifact, real-world location accuracy is unknown.
- **Evidence:** docs/internal/decisions/0028-post-calibration-verdict-accessibility-clears-ac-6.md:129; bench/results/README.md:704-709 (Limitations); ROADMAP.md:58 (measurement-debt list omits this item)
- **Derives from:** ADR 0028 (post-calibration verdict: critique-accessibility 0.1.1 clears AC-6)
- **Size:** S. **Release:** unscheduled (was v0.3.0, which shipped on 2026-11-13 without it).
  **Category:** measurement. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 38 of 64. **Status:** backlog (recorded 2026-09-11).
- **Ruled 2026-10-15 by the maintainer:** moves to v0.3.0 at the v0.2.0 cut. The v0.2.0 exit gate,
  re-cut on 2026-09-14, never named this item, and the release does not wait on it.
- **Tracked as:** issue #151 (filed 2026-11-29).

## E39 - Record the CLAUDE_CODE_OAUTH_TOKEN retention decision and a rotation procedure

- **Target:** `_local/_session-logs/2026-08/2026-08-09_21-10_claude-opus-5_adr-0030-fidelity-and-two-releases.md`, `.memsearch/memory/2026-08-15.md`, `.github/workflows/bench.yml`
- **Change:** The keep-or-remove call was raised in the 2026-08-08/09 session logs, settled ('retain, required for gate and live dispatch') only in a compressed memsearch summary of an unwrapped 2026-08-15 session, and never recorded durably. Separately ADR 0030 describes the token as a long-lived personal-subscription credential with rotation summarized in one clause and no runbook. Done: an ADR amendment recording the retention decision, its reasoning, and a short rotation/revocation procedure. The retention half is likely; the procedure half is the ci-contract surface's speculative extension.
- **Why:** The token is load-bearing (bench.yml's only live-run credential) and the project's discipline is that every load-bearing fact lives in one authored place.
- **Evidence:** _local/_session-logs/2026-08/2026-08-09_21-10_claude-opus-5_adr-0030-fidelity-and-two-releases.md:163,322 (raised, left open); .memsearch/memory/2026-08-15.md:454 (the only record that it was actually decided); .github/workflows/bench.yml:78 (the secret is still live and load-bearing); docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md lines ~157-159; CHANGELOG.md [Unreleased] 'Added' entry naming run 31988100372
- **Derives from:** 2026-08-08 session log 'Decide whether to keep the CLAUDE_CODE_OAUTH_TOKEN repository secret'; ADR 0030 (replace the API key in the bench harness)
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** likely.
- **Blocks:** Nothing operationally
- **Depends on:** Nothing
- **Rank at intake:** 39 of 64. **Status:** CLOSED 2026-10-30 (recorded 2026-09-11). The maintainer
  ruled on the triage's recommendation: the token is retained. ADR 0030 gains an amendment recording
  the decision, the token's documented one-year lifetime, and a rotation procedure. The
  documentation describes no way to revoke a `setup-token` credential, and deleting the secret does
  not revoke it, so the amendment says so rather than inventing a procedure.

## E40 - Look at a Mermaid diagram in light and dark on the live site

- **Target:** `CHANGELOG.md`, `docs/explanation/architecture.md`, `docs/explanation/architecture-detail.md`
- **Change:** CHANGELOG's 'site is live' entry says explicitly that Mermaid rendering in both themes was not checked and is not claimed; two published explanation pages each carry a mermaid fence and no automated check renders Mermaid. Done: both diagrams viewed in both themes, the CHANGELOG caveat closed with a dated note.
- **Why:** A self-acknowledged unclosed loop in the shipped record, three weeks old, closable in minutes.
- **Evidence:** CHANGELOG.md:34; docs/explanation/architecture.md (1 mermaid fence); docs/explanation/architecture-detail.md (1 mermaid fence); site/astro.config.mjs:36-48 (astro-mermaid integration)
- **Derives from:** CHANGELOG.md [Unreleased] bullet describing something unfinished
- **Size:** S. **Release:** v0.1.x. **Category:** site. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 40 of 64. **Status:** CLOSED 2026-10-29. Both diagrams were viewed on the live
  site in both themes, through Playwright with `prefers-color-scheme` emulated, and screenshotted.
  Both are legible in light and dark: in dark, clusters render gray and nodes keep their light
  `classDef` fills with dark text. The check found one defect, filed as E74 (Mermaid label
  clipping): in `architecture.md`'s diagram, 11 of 20 labels are clipped in both themes.
  `architecture-detail.md`'s diagram clips 0 of 14. Both pages' "502 run envelopes" were stale and
  now read 1,477, and `architecture-detail.md`'s prose count of 23 corpus artifacts now reads 28.

## E41 - Remove bench/README.md's stale '.gitattributes does not exist yet' prerequisite

- **Target:** `bench/README.md`
- **Change:** bench/README.md:116 tells the reader .gitattributes does not exist and must be created before the first corpus commit; it has existed since 2026-08-04. Done: the sentence removed.
- **Why:** False setup guidance in the harness doc; one-line fix with no dependencies.
- **Evidence:** bench/README.md:116; verified .gitattributes exists at repo root (1640 bytes, dated 2026-08-04)
- **Derives from:** bench/README.md Prerequisites section (v0.1.0 planning phase, now obsolete)
- **Size:** S. **Release:** v0.1.x. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-09-14.** The section now dates both prerequisites as made rather than pending, and
  says why they are kept: they are load-bearing for corpus reproducibility, so a reader restoring
  this setup elsewhere still needs them.
- **Rank at intake:** 41 of 64. **Status:** CLOSED 2026-09-14.

## E42 - Reconcile 'frozen with a JSON Schema' against 'freezes at v1.0'

- **Target:** `ROADMAP.md`, `README.md`
- **Change:** ROADMAP.md:21 says the contract is already frozen, ROADMAP.md:102 says the schema and registry freeze at v1.0, and README.md:12 calls them stable commitments; together they do not say whether a breaking contract change before v1.0 is a minor release or a v2 event. Done: one sentence in ROADMAP.md defining pre-v1.0 contract-change policy, with README aligned.
- **Why:** Three documents describe the same commitment at three strengths, and the difference matters to anyone building against the contract before v1.0.
- **Evidence:** ROADMAP.md:21 ('frozen with a JSON Schema and validator'); ROADMAP.md:102 ('At v1.0, the finding schema and the criterion ID registry freeze'); README.md:12 ('stable commitments')
- **Derives from:** Wording ambiguity surfaced by cross-referencing ROADMAP.md's two uses of frozen/freeze against README.md
- **Size:** S. **Release:** unscheduled. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 42 of 64. **Status:** backlog (recorded 2026-09-11).

## E43 - Create a v1.0 readiness tracker for the four declaration criteria

- **Target:** `ROADMAP.md`, `README.md`, `errors/0`
- **Change:** ROADMAP.md:97-100 names four v1.0 criteria (per-skill benchmark cycle plus telemetry pruning; survey slate fully triaged; Silver stable across two consecutive minors; one external consumer gating in CI) and no artifact tracks any of them. Done: one table (in ROADMAP.md or docs/internal/) with a row per criterion, per skill where applicable; the conformance row can be filled today (Convergent, 0/0 at v0.1.6), the others fill as E44, E48 and E56 land.
- **Why:** Without a home, v1.0 declaration would require re-deriving all four states from scratch; the conformance row is startable now at near-zero cost.
- **Evidence:** ROADMAP.md:97; ROADMAP.md:98; ROADMAP.md:99; ROADMAP.md:100 ('a repository or workflow not owned by this project'); README.md:299 (current tier: convergent (Silver), 0 errors/0 warnings)
- **Derives from:** ROADMAP.md v1.0.0 declaration criteria 1-3 (three roadmap candidates merged)
- **Size:** S. **Release:** v1.0.0. **Category:** docs. **Confidence:** verified.
- **Blocks:** Declaring v1.0.0 without re-derivation
- **Depends on:** Nothing to create; rows depend on E44, E48 and E56
- **Rank at intake:** 43 of 64. **Status:** done 2026-11-12. The tracker is
  `docs/internal/v1-readiness.md`, with one row per condition. Rows 1, 2 and 4 read "Not met" and
  name E48, E44 and E56 as what closes them. Row 3 was ruled met on 2026-11-13: the v0.1 and v0.2
  minor releases count, and the gate graded both tags Convergent.

## E44 - Run the taxonomy survey and triage the Gemini audit's slate through it

- **Target:** `ROADMAP.md`, `docs/internal/research`, `_local/audit/2026-08-18_audit_gemini-pro-research_Review`
- **Change:** ROADMAP.md v0.2.0 E1 commits to a research pass with a Two-Part Gate verdict per candidate, published at docs/internal/research/critique-framework-survey.md; the directory does not exist. The 2026-08-20 session directed that the Gemini audit's slate (four architectural recommendations: slash commands revisited, Critique-Diff, MCP exposure, a CI Action; five candidate skills) be treated as survey input, and none has a recorded verdict. Done: the survey published with every candidate, including that slate, shipped/deferred/rejected with a reason, feeding E43 row 2.
- **Why:** It sequences the skill wave, the v0.4.0+ domain waves and the v1.0 triage criterion, and its absence has left external recommendations with no institutional verdict for a month. The 2026-09-11 ruling brought it into v0.2.0.
- **Evidence:** ROADMAP.md:48; docs/internal/research/ (confirmed absent in repo); _local/audit/2026-08-18_audit_gemini-pro-research_Review Critique Skills GitHub Repo.md:138-172 (the four Part 1 recommendations) and :179-238 (the five candidate skills); _local/_session-logs/2026-08/2026-08-20_22-10_claude_readme-drafts-and-audit-review.md:99-103 ('treat the Gemini audit as survey input rather than a plan'); ROADMAP.md:44-114
- **Derives from:** ROADMAP.md v0.2.0 E1 (Taxonomy survey regeneration); the 2026-08-20 audit-review decision
- **Size:** L. **Release:** unscheduled. **Category:** research. **Confidence:** verified.
- **Ruling 2026-09-11, superseded:** v0.2.0 was ruled Option A plus Option C, which brought the
  survey into v0.2.0.
- **DEFERRED 2026-09-14 by the maintainer.** Moved out of v0.2.0 and out of any numbered release.
  **This drops the survey clause from the v0.2.0 exit gate**, which is the substantive consequence:
  the gate no longer requires `docs/internal/research/critique-framework-survey.md` to exist.
  Nothing technical blocks the survey; it is deferred by choice, and it still gates the wider
  domain waves and the v1.0 candidate-triage criterion whenever it is taken up.
- **Blocks:** Sequencing of N2 and N3; E58; E43 row 2
- **Depends on:** E1
- **Rank at intake:** 44 of 64. **Status:** backlog (recorded 2026-09-11).

## E45 - Build BYOR on one named flagship skill

- **Target:** `contract/critique-contract.schema.json`, `docs/reference/criterion-ids.md`, `docs/explanation/methodology.md`
- **Change:** The contract, BYOR-* namespace, merge layer and frontmatter validator already handle a byor finding with zero code change; the invocation surface does not exist: critique-critic's contract is closed to four parameters, checks.py is hard-wired, no SKILL.md mentions byor, no golden or recipe demonstrates it, and no flagship is named. Done: a rubric-intake format, an extended subagent contract, one skill's SKILL.md and checks path accepting it, a golden example and an examples/recipes/ entry, documented as the pattern every later skill follows.
- **Why:** The only v0.2/v0.3 candidate that changes what a user can do with the library; its true cost (invocation layer, not contract layer) is now known and should not be re-derived.
- **Evidence:** contract/critique-contract.schema.json:87-93,111-125,418-424; docs/reference/criterion-ids.md:57,64; docs/explanation/methodology.md section 3 (Bring Your Own Rubric, Status: Provisional); scripts/skill-selftest.py:87; skills/_shared/tests/test_findings.py:65-76; skills/_shared/merge.py:130-145; agents/critique-critic.md:28-33; docs/internal/skill-template.md lines 250-257 and :256 ('byor - ... not used by any v0.1 skill'); examples/README.md and examples/recipes/ (no byor recipe); grep of all six skills/critique-*/SKILL.md for 'byor' (zero matches); ROADMAP.md:56
- **Derives from:** ROADMAP.md v0.2.0 E3 (BYOR mode); live decision 5
- **Size:** L. **Release:** v0.4.0+. **Category:** skills. **Confidence:** verified.
- **Blocks:** Every later skill's BYOR support
- **Depends on:** E1 and E10; a named flagship skill
- **Rank at intake:** 45 of 64. **Status:** backlog (recorded 2026-09-11).
- **E10 ruled, and the flagship named, 2026-10-24:** `critique-microcopy`, measured by parity under
  [ADR 0039 (BYOR measured by parity)](../decisions/0039-byor-measured-by-parity.md). This item's
  spec sets the parity pass band and the rewrite rule, and it decides whether to add judged-defect
  recipes to the microcopy corpus. The parity run needs its own approval.
- **Moved out of v0.3.0, 2026-11-03:** the maintainer scoped this item to a bare-bones proof of
  concept on an unmerged branch, which cannot meet a gate condition worded as a measured feature,
  so the condition left the v0.3.0 exit gate and the release became v0.4.0+. The Change and Done
  text above describes the full build, which is what v0.4.0+ would still have to deliver.
- **Tracked as:** issue #152 (filed 2026-11-29).

## E46 - Sync the samples-corpus THREAD_PROFILES placeholders from pm-skills

- **Target:** `_local/initial-plan/samples-corpus/THREAD_PROFILES.md`, `_local/initial-plan/samples-corpus/README.md`, `ROADMAP.md`
- **Change:** The samples-corpus plan's only authored source marks user_base, real_competitors and character_naming_convention as sync-required for the Brainshelf and Workbench threads and says they must be copied verbatim from pm-skills before the first sample is authored, never invented. Nothing has touched it since 2026-08-02. Done: a fresh read of pm-skills' current THREAD_PROFILES.md and the three fields filled.
- **Why:** It is the one concrete gap between 'plan' and 'buildable' for E47, small enough to close whenever a pm-skills session is open.
- **Evidence:** _local/initial-plan/samples-corpus/THREAD_PROFILES.md:13,63,70-71,99,106-107 (the sync-required markers and the instruction not to invent them); _local/initial-plan/samples-corpus/README.md:6-7 (dated 2026-08-02, status 'scheduled v0.2 roadmap E7'); ROADMAP.md:64
- **Derives from:** ROADMAP.md v0.2.0 E7 (samples corpus)
- **Size:** S. **Release:** v0.4.0+. **Category:** research. **Confidence:** verified.
- **Blocks:** E47 (the first Brainshelf or Workbench sample)
- **Depends on:** A fresh read of pm-skills' current THREAD_PROFILES.md
- **Rank at intake:** 46 of 64. **Status:** backlog (recorded 2026-09-11).

## E47 - Build the samples corpus

- **Target:** `ROADMAP.md`, `examples/recipes/revision-loop.md`, `_local/initial-plan/samples-corpus/README.md`
- **Change:** Worked narrative samples across a small set of running example threads, each scenario-to-disposition, with machine-validated envelopes in CI and provenance labeled illustrative, never entering bench/ and never carrying manifests. The fabricated-metadata fix (E5) is split out and lands first; the sentinel it defines is what the samples' provenance labels reuse. Done: the samples published on the site with the sentinel-labeled envelopes validating in CI.
- **Why:** The site now exists to host it, which was the original ordering argument; the 2026-09-11 ruling leaves it as v0.4.0+ content.
- **Evidence:** ROADMAP.md:64; examples/recipes/revision-loop.md (shows the pattern of clearly labeling authored vs. real content); _local/initial-plan/samples-corpus/README.md:6-7; _local/initial-plan/samples-corpus/SAMPLE_CREATION.md
- **Derives from:** ROADMAP.md v0.2.0 E7 (samples corpus)
- **Size:** L. **Release:** v0.4.0+. **Category:** docs. **Confidence:** likely.
- **Blocks:** Nothing
- **Depends on:** E1 and E5 (sentinel), 46
- **Rank at intake:** 47 of 64. **Status:** backlog (recorded 2026-09-11).
- **Tracked as:** issue #153 (filed 2026-11-29).

## E48 - Begin disposition telemetry (acceptance rate per criterion)

- **Target:** `ROADMAP.md`, `docs/reference/criterion-ids.md`
- **Change:** No human acceptance data exists anywhere; every published number comes from the seeded-defect benchmark. ROADMAP commits to acceptance-rate-per-criterion data from real dispositions feeding the first pruning pass, and the v1.0 criterion requires every skill to survive that pass. Note the 'deprecate, never delete' rule at docs/reference/criterion-ids.md:41 has no schema field or tooling yet, which the pruning pass will need. Done: a disposition-log collection path, an aggregation script, and the first published acceptance table. Absorbs RC-HANDOVER's 'human acceptance data' not-re-verified item.
- **Why:** The only path that closes the 'No human acceptance data yet' limitation, and it needs usage volume no session count can buy, so starting late costs calendar time.
- **Evidence:** ROADMAP.md:62; ROADMAP.md:124 (Known limitations: 'No human acceptance data yet'); docs/reference/criterion-ids.md:41
- **Derives from:** ROADMAP.md v0.2.0 E6; retires the 'No human acceptance data yet' known limitation
- **Size:** L. **Release:** v0.4.0+ (moved from v0.3.0 on 2026-11-13). **Category:** measurement. **Confidence:** verified.
- **Blocks:** The v1.0 per-skill pruning criterion (E43 row 1)
- **Depends on:** E1; real usage volume
- **Rank at intake:** 48 of 64. **Status:** backlog (recorded 2026-09-11).
- **Spec:** [E48's spec (disposition telemetry)](../release-plans/_unassigned/E48_disposition-telemetry/spec.md),
  ruled 2026-10-30, not built.
- **Tracked as:** issue #154 (filed 2026-11-29).

## E49 - Write one real tutorial for the empty Diataxis Tutorials quadrant

- **Target:** `docs/tutorials/README.md`, `site/src/content/docs/tutorials/index.md`, `docs/how-to`
- **Change:** docs/tutorials/README.md says 'None yet' and points at QUICKSTART.md; the site renders that verbatim at /tutorials/ while the other three quadrants carry 279, 296 and 908 lines. ROADMAP never lists a tutorial. Done: one end-to-end tutorial (install, run one skill on a provided artifact, read the envelope, disposition a finding) published through gen-site.
- **Why:** The 50-page site is visibly incomplete the moment a reader clicks Tutorials and finds an apology.
- **Evidence:** docs/tutorials/README.md:1-17; site/src/content/docs/tutorials/index.md; docs/how-to/*.md, docs/reference/*.md, docs/explanation/*.md (line counts compared); ROADMAP.md (grepped for 'tutorial', no match)
- **Derives from:** Diataxis coverage assessment: the thinnest quadrant
- **Size:** M. **Release:** unscheduled (was v0.3.0, which shipped on 2026-11-13 without it).
  **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing. It waited on the maintainer's ruling on the interactive specimen format,
  and that ruling was made on 2026-11-04 (Option A), as
  [E83's plan](../release-plans/_unassigned/E83_best-in-class-examples/plan.md) records under D7.
  Corrected 2026-11-29; until then this field still called the ruling open.
- **Rank at intake:** 52 of 64. **Status:** done 2026-12-31, as part of E129 (a plain first
  use). The tutorial is `docs/tutorials/fix-one-page.md`. It leaves the envelope and the log out on purpose.
- **Ruled 2026-10-15 by the maintainer:** moves to v0.3.0 at the v0.2.0 cut. The v0.2.0 exit gate,
  re-cut on 2026-09-14, never named this item, and the release does not wait on it.

## E50 - List critique-skills in agent-plugins' convergence table

- **Target:** `.memsearch/memory/2026-08-22.md`, `.memsearch/memory/2026-08-23.md`, `.memsearch/memory/2026-08-25.md`
- **Change:** Identified 2026-08-22 and re-deferred on 08-23, 08-25 and 08-26 because it requires editing the agent-plugins registry repo without authorization; it appears in no committed document here. The deliverable is this project's marketplace presentation, so it is kept; the edit happens in the sibling repo. Done: the row added, or an explicit decline recorded here.
- **Why:** Re-surfaced four times without a ruling; each re-surfacing cost a maintainer question.
- **Evidence:** .memsearch/memory/2026-08-22.md:49; .memsearch/memory/2026-08-23.md:12; .memsearch/memory/2026-08-25.md:38; .memsearch/memory/2026-08-26.md:7
- **Derives from:** 2026-08-22 session, identified as one of W8's remaining items
- **Size:** S. **Release:** v0.1.x. **Category:** distribution. **Confidence:** likely.
- **Blocks:** Nothing functional
- **Depends on:** Maintainer authorization to edit the agent-plugins repository
- **Rank at intake:** 53 of 64. **Status:** backlog (recorded 2026-09-11).

## E51 - Give the precision and corpus-provenance limitations a retirement path or an explicit 'accepted'

- **Target:** `ROADMAP.md`
- **Change:** ROADMAP's Known limitations names precision as the weak axis across the board and the corpus as agent-generated, and no version item anywhere addresses either beyond one usability cell. Whether each deserves a plan or stays a disclosed permanent limitation is a maintainer call. Done: one sentence per limitation in ROADMAP.md saying which.
- **Why:** A document whose stated purpose is to say what is not done currently names two structural gaps with no stated position on whether they ever close.
- **Evidence:** ROADMAP.md:122 ('Precision is the weak axis across the board'); ROADMAP.md:125 ('The benchmark corpus is agent-generated'); ROADMAP.md:48-89 (full v0.2.0 through v0.4.0+ item list, containing no precision-broad or corpus-provenance item)
- **Derives from:** Gaps surfaced by cross-referencing the Known limitations section against the full item list (two roadmap candidates merged)
- **Size:** S. **Release:** unscheduled. **Category:** decision. **Confidence:** speculative.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 54 of 64. **Status:** backlog (recorded 2026-09-11).

## E52 - Decide who performs 'revise' in the automated revision loop before building it

- **Target:** `ROADMAP.md`, `examples/recipes/revision-loop.md`
- **Change:** ROADMAP.md:111 says nothing rewrites an artifact on its own authority; the v0.3.0 item asks for an invokable critique-disposition-revise-re-critique chain; in the recipe, a human authors v2. Done: an ADR ruling whether the chain pauses for a human revise step or something else, and how that squares with the auto-fix exclusion.
- **Why:** A boundary question better settled in an ADR than discovered mid-implementation; kept as a decision, not a proposal to relax the exclusion.
- **Evidence:** ROADMAP.md:107-108 (Deliberately not doing: auto-fix exclusion); examples/recipes/revision-loop.md ('The revised v2 memo is authored for this recipe'); ROADMAP.md:78
- **Derives from:** Pre-implementation gap in ROADMAP.md v0.3.0 E1 cross-referenced against Deliberately not doing
- **Size:** S. **Release:** v0.3.0. **Category:** decision. **Confidence:** speculative.
- **Blocks:** N4
- **Depends on:** Nothing
- **Rank at intake:** 55 of 64. **Status:** ruled 2026-10-25 (recorded 2026-09-11); see ADR 0040 (the revision loop pauses with a
  revision brief).
- **Ruled 2026-10-25 by the maintainer: the chain pauses at revise and hands over a revision brief.**
  A person, or a tool the person runs, writes the next version, and the library never writes the
  artifact. The auto-fix exclusion and methodology section 10 stand unchanged. The iteration count
  becomes an optional disposition-log field, and the brief stays outside the contract until E54
  consumes it.
  [ADR 0040 (the revision loop pauses with a revision brief)](../decisions/0040-revision-loop-pauses-with-a-revision-brief.md)
  records the ruling and closes this item.

## E53 - Harden --gate as a documented per-skill CI recipe for consumers

- **Target:** `ROADMAP.md`, `docs/how-to/gate-in-ci.md`, `examples/recipes/gate-in-ci.md`
- **Change:** One how-to and one recipe exist; ROADMAP is explicit that exercised-and-documented exit codes across every shipped skill, for consumer repositories, is not yet met. Done: exit codes exercised per skill with a copy-pasteable consumer workflow.
- **Why:** The precondition for the v1.0 external-consumer criterion: something to hand a candidate consumer.
- **Evidence:** ROADMAP.md:79; docs/how-to/gate-in-ci.md and examples/recipes/gate-in-ci.md (one doc and one recipe, not per-skill)
- **Derives from:** ROADMAP.md v0.3.0 E2 (Gate hardening)
- **Size:** M. **Release:** v0.3.0. **Category:** docs. **Confidence:** likely.
- **Blocks:** E56
- **Depends on:** Nothing
- **CLOSED 2026-10-23.** `contract/tests/test_gate_shipped_skills.py` gates the `expected_envelope`
  of every golden file of every skill `library.json` registers, and each skill reaches exit 0 and
  exit 2 from committed content. Exit 1 is reached per skill by a contract-valid severity-4 variant
  built in the test, because no golden carries severity 4. The test also runs the consumer command
  from outside the checkout. "Exercised" is read as the gate running on each skill's committed
  envelopes with no model call, not on a live run. `docs/how-to/gate-in-ci.md` now says the workflow
  covers any shipped skill and adds a multi-envelope loop, and both gate pages pin `v0.2.0`. The
  v0.3.0 exit-gate condition in `ROADMAP.md` is left for the maintainer to mark met, because that
  reading is theirs to accept. **Accepted 2026-10-30:** the maintainer accepted the reading, and the
  ROADMAP condition is marked met.
- **Rank at intake:** 57 of 64. **Status:** closed 2026-10-23.

## E54 - Ship one documented cross-library composition workflow

- **Target:** `ROADMAP.md`, `README.md`, `examples/recipes`
- **Change:** README asserts the family's think-make-judge chain; no worked example exists in examples/ where a sibling library's output (thinking-framework-skills or pm-skills) is critiqued by this one. Done: one recipe demonstrating it. This is a same-org demonstration and does not count toward the v1.0 external-consumer criterion.
- **Why:** The difference between an asserted positioning claim and a demonstrated one.
- **Evidence:** ROADMAP.md:80; README.md ('The family' section, asserts the think-make-judge chain with no worked cross-library example); examples/recipes/ (revision-loop.md, gate-in-ci.md, critic-delegation.md - none cross-library)
- **Derives from:** ROADMAP.md v0.3.0 E3 (Cross-library composition)
- **Size:** M. **Release:** v0.4.0+ (moved from v0.3.0 on 2026-11-13). **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** N4 (the revision-loop chain) being built (added 2026-10-30). The maintainer ruled
  that the recipe produces a revision brief with N4's brief writer, so E54 is built after N4, and the
  brief joins the contract in [ADR 0042 (contract 1.1.0)](../decisions/0042-contract-1-1-0-iteration-revision-brief-selector.md).
- **Rank at intake:** 58 of 64. **Status:** closed 2026-11-15. The recipe is
  `examples/recipes/cross-library-composition.md`, and its one paid run happened on 2026-11-15. The
  run showed that `critique-clarity` misreads markdown tables (E82) and that the output bound hid
  every judged finding (E80). The maintainer delegated the ruling, and the recipe shipped with both
  defects shown rather than waiting on E82, because the recipe says what the run got wrong and a
  fix needs a version move and a paid re-measure. Re-running the recipe after E82 is fixed is part
  of E83 (best-in-class examples), not of E54.
- **Spec:** [E54's spec (cross-library composition)](../release-plans/_unassigned/E54_cross-library-composition/spec.md),
  ruled 2026-10-30, built 2026-11-15.

## E55 - Build chain and hook evaluation coverage (Gold checks G1 and G3)

- **Target:** `ROADMAP.md`, `.agent-skills-toolkit/docs/reference/gold-checks.md`
- **Change:** The only two Gold checks that do not pass on real content, and they pass vacuously today because the repo declares no hooks and no chain contract. Done: once N4 exists, hook documentation and chain eval coverage that make G1 and G3 earned rather than vacuous, unlocking the tier declaration in E33.
- **Why:** Explicitly sequenced behind the revision-loop chain; scoped now so it is not lost as a separate deliverable.
- **Evidence:** ROADMAP.md:81; .agent-skills-toolkit/docs/reference/gold-checks.md (G1-G10 table with conditional flags)
- **Derives from:** ROADMAP.md v0.3.0 E4 (Gold-tier groundwork), sub-part 1
- **Size:** M. **Release:** v0.4.0+. **Category:** ci. **Confidence:** verified.
- **Blocks:** The tier: advanced declaration (E33, second half)
- **Depends on:** N4
- **Rank at intake:** 59 of 64. **Status:** closed 2026-11-13.
- **Moved 2026-10-21 from v0.3.0 to v0.4.0+**, together with the roadmap's "Gold-tier groundwork"
  bullet, when the v0.3.0 exit gate was set. The coverage needs N4 built first, so as a v0.3.0 gate
  condition it would hold the version open until the chain was built and then evaluated.
- **CLOSED 2026-11-13.** N4 (the revision-loop chain) delivered the G3 half when PR 131 merged on
  2026-11-13. `agents/_chain-permitted.yaml` declares seven real edges, each has an eval set in
  `evals/`, and `skills/_shared/tests/test_revision_loop_evals.py` executes every case in the
  `unit-python` CI job, so the Standard's execution clause holds too, not only the presence half the
  toolkit checks. The G1 half has nothing to earn: G1 is conditional on `hooks/hooks.json`
  existing, and this plugin ships no hooks. Adding a hook only to make G1 non-vacuous would add a
  component no user asked for, so G1 stays not applicable until a hook has a reason to exist. A
  tier report on `main` at `37152eb` returned `"blocked": {}`, meaning no Gold check fails. That
  meets the revisit condition in E33 (correct the Gold-tier groundwork entry), so the
  `tier: advanced` question went back to the maintainer, who ruled the same day to keep
  `tier: convergent` (see E33).

## E56 - Plan the external-consumer path for the v1.0 criterion

- **Target:** `ROADMAP.md`
- **Change:** The fourth v1.0 criterion needs a repository not owned by this project gating in CI on the finding contract; no outreach or adoption tracking exists, and the v0.3.0 cross-library item does not count. Done: a named candidate consumer, the recipe from E53 handed over, and the outcome tracked in E43 row 4.
- **Why:** The one v1.0 criterion that depends on external adoption rather than internal engineering, so it needs a different kind of plan and a longer lead.
- **Evidence:** ROADMAP.md:100 ('a repository or workflow not owned by this project'); ROADMAP.md:80 (cross-library composition is same-family, not independent)
- **Derives from:** ROADMAP.md v1.0.0 declaration criterion 4
- **Size:** M. **Release:** v1.0.0. **Category:** distribution. **Confidence:** speculative.
- **Blocks:** Declaring v1.0.0
- **Depends on:** E53
- **Rank at intake:** 60 of 64. **Status:** backlog (recorded 2026-09-11).

## E57 - Publish the benchmark harness as a standalone asset

- **Target:** `ROADMAP.md`, `bench/run_bench.py`
- **Change:** bench/ is internal with no packaging or docs for third-party use, though a dry run already works with nothing but Python and jsonschema. Done: the generator and grading harness packaged and documented so a third-party skill author can measure their own skill.
- **Why:** Correctly unscheduled until v0.2.0/v0.3.0 telemetry says it is pulling demand; the item most reusable by the sibling libraries.
- **Evidence:** ROADMAP.md:87; python bench/run_bench.py --skills critique-clarity --k 1 --dry-run (runs cleanly on this Windows checkout with no CLI or model)
- **Derives from:** ROADMAP.md v0.4.0+ E1 (Benchmark harness as a standalone asset)
- **Size:** L. **Release:** v0.4.0+. **Category:** distribution. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Telemetry signal from E48 and later
- **Rank at intake:** 61 of 64. **Status:** backlog (recorded 2026-09-11).
- **Tracked as:** issue #155 (filed 2026-11-29).

## E58 - Scope the remaining domain waves once the survey lands

- **Target:** `ROADMAP.md`
- **Change:** Visual design, naming and terminology, and any newcomer the survey surfaces; no candidate list exists because the survey has not run. Done: a scoped list with a Two-Part Gate verdict each, derived from E44.
- **Why:** Placeholder so it is not lost; not scopable before the survey.
- **Evidence:** ROADMAP.md:88
- **Derives from:** ROADMAP.md v0.4.0+ E2 (Remaining domain waves)
- **Size:** XL. **Release:** v0.4.0+. **Category:** research. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** E44
- **Rank at intake:** 62 of 64. **Status:** backlog (recorded 2026-09-11).

## E59 - Verify what the marketplace consumes the homepage field for

- **Target:** `_local/astro/02-decision-log-and-critical-path.md`, `.claude-plugin/plugin.json`, `CHANGELOG.md`
- **Change:** The site's decision log said to verify what the marketplace does with homepage before changing it; library.json and plugin.json now carry the site URL and nothing records the verification. The registry pin predates the change, so the effect is unobserved. Done: one check at the next re-pin and a one-line note.
- **Why:** Low urgency; the next marketplace re-pin is where an unverified assumption becomes visible to users.
- **Evidence:** _local/astro/02-decision-log-and-critical-path.md:94-97 (question 3, and the 'verify... before changing it' instruction); library.json:28; .claude-plugin/plugin.json:9; CHANGELOG.md:40
- **Derives from:** Decision-log-vs-shipped comparison for the Astro site
- **Size:** S. **Release:** unscheduled. **Category:** distribution. **Confidence:** speculative.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** 63 of 64. **Status:** backlog (recorded 2026-09-11).

## E60 - Fix the Mermaid brand line color when the shared family docs preset lands

- **Target:** `site/astro.config.mjs`, `CHANGELOG.md`
- **Change:** site/astro.config.mjs sets lineColor to the brand #5C7CFA but Mermaid renders its default #6366f1 because the theme is default, not base; CHANGELOG records it left unchanged on purpose pending a shared preset for all four family sites. Done: the preset adopted here when it exists, or the theme switched locally if the preset never lands.
- **Why:** Cosmetic and deliberately deferred, but a live wrong setting with no tracking entry in this repo; easy to lose once the preset lands.
- **Evidence:** site/astro.config.mjs:44 (lineColor: '#5C7CFA'); CHANGELOG.md:41 (documents the #6366f1 rendered mismatch and the deferred-preset reasoning)
- **Derives from:** CHANGELOG.md [Unreleased] bullet describing something unfinished
- **Size:** S. **Release:** unscheduled. **Category:** site. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** The shared family docs preset landing (outside this repo)
- **Rank at intake:** 64 of 64. **Status:** backlog (recorded 2026-09-11).
- **Tracked as:** issue #156 (filed 2026-11-29).

## E61 - Rule the site lockfile version spread against the family baseline

- **Target:** `site/package.json`, `site/package-lock.json`
- **Change:** This repository's install resolved `astro` to 7.2.4 and `mermaid` to 11.17.0, against
  the family's committed 7.2.0 / 7.2.1 and 11.16.1. `site/package.json` declares `astro` with a
  caret (`^7.2.0`) and pulls `mermaid` transitively through `astro-mermaid` (`~2.1.0`), so neither
  resolution is pinned and a fresh install can move again. Done: a recorded ruling on whether this
  repo is the family reference or should be brought back to the family versions, and the caret
  replaced with a pin either way so the resolution is reproducible.
- **Why:** The astro spread is patch-level and harmless on its own; the mermaid gap is a real minor
  version. The cost of deferring is not breakage, it is that the site's dependency state is
  currently unpinned and undeclared, so no one can say whether a future divergence is intentional.
- **Evidence:** `site/package.json` (`"astro": "^7.2.0"`, `"astro-mermaid": "~2.1.0"`);
  `site/package-lock.json` (`node_modules/astro` 7.2.4, `node_modules/mermaid` 11.17.0), both
  re-verified 2026-09-11.
- **Derives from:** The five live maintainer decisions (the site lockfile question, blocked since
  2026-08-21). Prior recommendations on the record: leave the resolutions and name this repo the
  family reference (2026-09-11), and pin the caret for reproducibility (2026-08-26).
- **Size:** S. **Release:** v0.1.x. **Category:** site. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Review note:** Added after the audit pass. The intake briefing told every auditor not to report
  the five known live decisions, and three of them (E1, E2, E14) reached the backlog anyway through
  synthesis while this one did not. It is recorded here because the argument for this directory is
  precisely that a decision surviving only in session logs eventually gets dropped.
- **CLOSED 2026-09-15 on the maintainer's delegation, and the premise did not survive the check.**
  There is no family baseline to return to. The five sibling repositories resolve five different
  astro versions and four different mermaid versions: `agent-skills-toolkit` 7.2.9 / 11.16.0,
  `pm-skills` 7.2.4 / 11.16.1, `thinking-framework-skills` 7.3.2 / 11.17.2, `writing-style-catalog`
  7.2.2 / 11.16.0, and this repository 7.2.4 / 11.17.0 before the change below. The
  reference-or-conform question this item asks has no answer, because the thing it would conform to
  does not exist.
- **The reproducibility half was already solved before the item was written.**
  `site/package-lock.json` is committed, and every job that installs the site uses `npm ci`, which
  installs the lock exactly and refuses outright when the manifest disagrees with it:
  `ci.yml` build-site, `ci.yml` smoke, and `deploy-pages.yml`. The hard pin this item proposed would
  have added nothing the lockfile was not already providing.
- **What the check found instead, which is why this item turned out to matter.** `npm audit
  --audit-level=high` inside `site/` exited 1 on four advisories: **astro `<7.2.8`, severity
  critical**, plus high-severity advisories in `js-yaml`, `sharp` and `svgo`. The `audit` CI job
  runs that same command at the repository root, where it finds zero, and it carried **no
  `site`-scoped step at all**, so nothing had ever audited the tree that actually gets deployed to
  GitHub Pages. Blessing the observed 7.2.4 as the declared floor, which is what this item was on
  its way to doing, would have pinned the manifest to a version carrying a critical advisory.
- **Resolved by fixing the versions rather than by recording the spread.** `astro` moved to
  `~7.2.10`, which stays on the 7.2 line the site was built and tested against; `sharp` to
  `^0.35.4`; and `js-yaml` (`^4.3.2`) and `svgo` (`^4.1.0`) joined the `overrides` block this file
  already uses for `mermaid` and `devalue`, both being transitive. The tilde is the answer to the
  item's pin clause: the declared floor and the lock now read the same version, which is the
  property the caret was breaking.
- **And the gate that missed it now exists.** `ci.yml`'s `audit` job gained a second step running
  `npm audit --audit-level=high --prefix site`, marked `# doc-check` and documented in `AGENTS.md`
  as S-07 (CI pipeline spec) AC-5 requires. It was **proven to gate before being trusted**: exit 1
  against the pre-change lockfile, exit 0 after. This is the fourth unfired gate this repository
  has found in itself across two sessions, after `ci-ok` without `if: always()`, Gold checks G1 and
  G3 passing vacuously, and the Standard's section 7.1 having no check module.
- **Verification:** `npm ci` in `site/` exit 0 from a removed `node_modules`; `npm run build` built
  **50 pages**, matching what is deployed; `node scripts/check-site.mjs` passed 4 of 4 guards;
  `npm run gen -- --check` reports `AGENTS.md` documenting all 11 `ci.yml` commands and `ci-ok`
  gating all 9 jobs.
- **Rank at intake:** unranked (added 2026-09-11, after the 64-item pass). **Status:** CLOSED 2026-09-15.


## E62 - Rule the Standards-watch commitment, and the 0.12 pin it is measured against

- **Target:** `ROADMAP.md`, `library.json`, `.github/workflows/ci.yml` (`TOOLKIT_REF`)
- **Change:** The local plan's `Standing tracks` section commits to a Standards watch: a pinned
  `standard` version in `library.json`, and **adopting new Standard minors within one release**.
  `ROADMAP.md` carries no mention of it, and no record cuts it, so it failed the local-plan to
  public-ROADMAP transition the same way `askit-*` authoring and CodeQL did (E11). Done: an
  adopt-or-drop ruling on the commitment, and if adopted, a decision on the two pins below.
- **Why:** Unlike the other two vanished commitments, **this one is measurably unhonored right now.**
  `library.json` declares `"standard": "0.12"`; the toolkit's `STANDARD.md` is at **0.16**, four
  minor versions ahead. `ci.yml` pins `TOOLKIT_REF` at a commit from **2026-08-07, which is 168
  commits and five weeks behind** the toolkit's head. The conformance badge reads Convergent, 0
  errors, 0 warnings, and that is accurate about Standard 0.12; **any rule the Standard has gained
  since is one this repository has never been checked against.**
- **The pin is not obviously a defect, which is why this needs a ruling and not a fix.** `ci.yml`'s
  own comment says the ref is pinned "for reproducibility; bump deliberately to adopt toolkit
  changes", so a stale pin is the intended mechanism working. What is missing is any record of
  whether five weeks and four minors is the intended distance or drift nobody tracked. Those are
  different situations with the same appearance, and only the maintainer can say which this is.
- **Evidence:** `_local/initial-plan/02-roadmap.md` `## Standing tracks` (the Standards-watch
  bullet); `ROADMAP.md` (0 hits for "standards watch" or "Standard minor");
  `library.json` (`"standard": "0.12"`); `agent-skills-toolkit/STANDARD.md` (`version 0.16`);
  `.github/workflows/ci.yml:38` (`TOOLKIT_REF: cafe6b69...`, a 2026-08-07 commit); toolkit head
  `4982300` of 2026-09-08, 168 commits ahead.
- **Derives from:** E11's sweep clause, run 2026-09-15. It is the third vanished commitment the
  sweep was written to find, after `askit-*` authoring and CodeQL.
- **Size:** S. **Release:** v0.1.x. **Category:** decision. **Confidence:** verified.
- **Blocks:** An honest conformance claim at any tier, since the claim is scoped to the pinned
  Standard rather than the current one
- **Depends on:** Nothing
- **RULED 2026-09-30 by the maintainer: adopt, and move now, before `critique-forms` is built.**
  `TOOLKIT_REF` moves to `a2a54fa` (Standard 0.17, amended 2026-09-20), 297 commits past
  `cafe6b6`, and `library.json` declares `standard` `0.17`. The figures above were measured
  2026-09-15; by the ruling the distance had grown to five minors and seven weeks. Graded against
  0.17 before the move, the gate reported exactly six errors and nothing else, all U16: each skill
  declared `version` at the top level of its frontmatter, and Standard sec 3.7 places it under
  `metadata`.
- **Why it had to precede forms.** The move is not one line per skill. `skills/_shared/merge.py`
  and `bench/run_bench.py` read the version with an unindented `^version:` pattern. After the move,
  merge.py would have failed for every skill, and run_bench.py would have silently recorded its
  default, `0.1.0`, as the `skill_version` that keys every result. A forms skill written from the
  old template would also have been born failing the current Standard. Both readers now share
  `read_skill_version()`, which refuses a top-level `version` by name and has no default.
- **One consequence of the bump.** `INDEX.md`'s self-validating line now reads
  `npx agent-skills-toolkit .`. The toolkit's `selfValidation` field (Standard 0.13) makes an absent
  value mean `npx`, which the Standard calls correct for a plugin that consumes the toolkit rather
  than vendoring it. That describes this repository ([ADR 0011](../decisions/0011-gate-wiring-toolkit-wrapper.md)),
  so declaring `"vendored"` to keep the old line would have been false. `node scripts/check.mjs`
  remains the gate `AGENTS.md` names.
- **Not decided by this ruling:** the standing commitment to adopt new Standard minors within one
  release. It is a public promise, so it goes to the maintainer with E12 and E13 (the ROADMAP
  re-cut). `a2a54fa` is untagged, as `cafe6b6` was; re-pin to the toolkit's v1.20.0 tag once it is
  cut.
- **Rank at intake:** unranked (added 2026-09-15, by E11's sweep). **Status:** CLOSED 2026-09-30.

## E63 - Bring the dispatch run sets into results.json, or amend the rule they break

- **Target:** `bench/results/results.json`, `bench/report.py`, `bench/variance.py`,
  `scripts/gen-site.mjs`, `bench/README.md`
- **Change:** `bench/README.md` says `results.json` "carries every computed number for every
  committed run set". Seven committed run directories are in no entry of it:
  `runs-dispatch-31988100372/` (haiku, 2026-08-17), `runs-dispatch-34917562578/` and
  `runs-dispatch-34917728793/` (sonnet, 2026-09-15), and `runs-dispatch-38673834829/`,
  `runs-dispatch-38673837025/`, `runs-dispatch-38678419907/` and `runs-dispatch-38683363024/` (sonnet,
  2026-10-14, one each for accessibility, docs, argument and microcopy). Their figures are quoted in prose instead, in
  ADR 0031, `bench/results/README.md`, `verdicts.md` and the changelog. Done: either every reader of
  `results.json` keys cells on `run_set` as well as `(skill, skill_version, model, domain)` and the
  dispatch entries are added, with a ruling on which run set each published table shows; or the rule
  is amended to say plainly that check runs are committed as evidence and scored in prose.
- **Why:** Each dispatch entry would share its identity with a p3 entry, which has never happened in
  this file. `bench/report.py` has dropped a row silently on exactly that shape before (the
  dropped-row entry under "Known issues" in `bench/results/README.md`), and `variance.py` mis-indexed
  entries sharing every field but `lane` on 2026-09-14. Adding them without the reader changes would
  repeat both.
- **Evidence:** `bench/README.md` "Results"; `bench/results/README.md` "Known issues in the
  measurement tooling"; the seven `runs-dispatch-*` directories outside it; `bench/run_bench.py:1112`, which
  defaults `--results-out` to `bench/results/results.json` and scores only the new run directory into
  it, and `bench.yml`'s publish step (`git add bench/results`), which commits that overwrite to every
  `bench-results/*` branch. The cheap half of this item is passing `--results-out` into the run
  directory from `bench.yml`, so a result branch stops carrying a `results.json` nobody may merge.
- **Derives from:** Landing E19 and E20's envelopes, 2026-09-24.
- **Size:** M. **Release:** v0.3.0 (was v0.2.0). **Category:** measurement. **Confidence:** verified.
- **Blocks:** Any published table showing a re-run figure; `bench.yml` result branches merging cleanly
- **Depends on:** Nothing
- **Cheap half done 2026-09-30,** on the N2 (critique-forms) build branch, because N2's paid run
  needed it first: `bench.yml` passes `--results-out "$BENCH_OUT_DIR/results.json"`, and
  `bench/tests/test_bench_workflow.py` holds it. The rest of the item (readers keyed on `run_set`,
  or the amended rule) is still open.
- **Rank at intake:** unranked (added 2026-09-24). **Status:** CLOSED 2026-10-29. The maintainer chose the first branch on 2026-10-28, and the reader half was done that day: every reader of `results.json` keys a cell on `run_set` as well, and the 2026-10-28 re-measure's entries are in the file.
- **Dispatch half done 2026-10-29, option A, ruled by the maintainer.** The ruling on which run set each published table shows: every table shows every run set, as before. The README scoreboard and the site's floor strip read only active-version cells, so they did not change. The seven directories are pooled under three run sets: `bench-2026-08-17` (`31988100372`), `bench-2026-09-15` (`34917562578`, `34917728793`) and `bench-2026-10-15` (the four sonnet directories, whose own `results.json` files already carried that label; the 2026-10-14 date above is the workflow-log date). `results.json` grows from 174 entries to 216, and its first 174 are unchanged. `variance.json` grows from 232 bands to 288, and none of the 232 moved. `bench/README.md`'s generated tables gain 35 rows and change none, and the site's receipts table gains 14 superseded rows. The file's top-level label became `pooled-2026-07-31-to-2026-10-28`, because the `-plus-` chain no longer fit the schema's 128-character limit. Two rows need their context, which `bench/results/README.md` gives: `bench-2026-09-15`'s clarity cell is the ADR 0031 fidelity-gate failure, and `bench-2026-08-17`'s scores 19 of 20 artifacts (E21 (missing clarity-001 haiku cell), in this file). The source of ADR 0038's 0.450 Sonnet floor is now an entry in `results.json`.
- **Ruled 2026-10-15 by the maintainer:** moves to v0.3.0 at the v0.2.0 cut. The v0.2.0 exit gate,
  re-cut on 2026-09-14, never named this item, and the release does not wait on it.

## E64 - Rule on ADR 0030 now that the sonnet fidelity gate has failed

- **Target:** `docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md`
- **Change:** ADR 0030 accepted the rewritten judged lane on "a partial re-run whose figures land
  within measured run-to-run variance of the committed ones", and ADR 0031 made that gate numeric. On
  2026-09-15 it ran on sonnet and failed: `precision_location` 0.541 against [0.403, 0.466]. Done: a
  maintainer ruling on whether ADR 0030 takes an amendment, and what it records.
- **Why:** The ADR's acceptance condition is now known to be unmet on the tier able to test it, and
  the ADR does not say so. Recommendation, not a decision: amend it to record the failure and its
  measured mechanism rather than reopen the lane. The lane produces valid envelopes at full coverage on
  both tiers; most of the difference is the judged lane no longer emitting `instances`, a question of
  scoring unit rather than detection; and part of it is shared by the baseline arm, which the rewrite
  never touched.
- **Evidence:** ADR 0031, sections "The gate ran on sonnet, 2026-09-15" and "A correction to the haiku
  reading"; `bench/results/runs-dispatch-34917562578/`.
- **Derives from:** E19 (fidelity gate on sonnet), closed 2026-09-24.
- **Size:** S. **Release:** v0.1.x. **Category:** decision. **Confidence:** verified.
- **Blocks:** Any claim that the shipped harness reproduces the published figures
- **Depends on:** Nothing
- **RULED 2026-09-25, on the maintainer's delegation: amend, do not reopen.** ADR 0030 carries
  "Amendment, 2026-09-25" and a TL;DR line stating the fidelity condition is unmet, unqualified.
  The lane stays for a separate reason: there is no faithful lane to return to, since the committed
  figures came from a workflow rather than a harness and the API-prompt lane was deleted. Status stays
  Accepted. The one route to figures the shipped harness reproduces is filed as E66.
- **Rank at intake:** unranked (added 2026-09-24). **Status:** CLOSED 2026-09-25.

## E65 - Decide whether critique-clarity's critic should emit instances

- **Target:** `skills/critique-clarity/SKILL.md`, its references, `agents/critique-critic.md`
- **Change:** The committed p3 run expressed recurring clarity breaches with `instances` (33 instance
  claims on sonnet, 19 on haiku over the gate's 19 cells). Both re-runs through the shipped harness
  emit none, and write the extra locations into one `location` string. Usability kept its instances
  through the same shared assembler. The cause is untested; the likelier channel is that the critic
  runs the scripted lane before its judged pass, and usability's scripted findings use `instances`
  while clarity's never do. Done: a ruling on whether clarity should ask for them, and if so the
  prompt change, a version bump and a measured re-dispatch.
- **Why:** It is the largest single driver of the sonnet fidelity-gate failure, and it changes what a
  user sees. It is not obviously an improvement to restore: only 1 of the 33 committed instance claims
  matched a planted defect, so asking for instances would likely cost precision.
- **Evidence:** ADR 0031, section "What moved on sonnet"; `agents/critique-critic.md` step 3 (the
  critic runs the scripted lane itself); `bench/metrics/claims.py` (n instances score as n+1 claims).
- **Derives from:** E19 (fidelity gate on sonnet), closed 2026-09-24.
- **Size:** S to decide, M to act on. **Release:** v0.2.0. **Category:** decision. **Confidence:**
  verified for the measurement, hypothesis for the cause.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **RULED 2026-09-25, on the maintainer's delegation: no change.** Only 1 of the 33 committed
  instance claims matched a planted defect, the re-run's recall is higher without them, and the
  contract makes `instances` optional, so asking for them would most likely buy precision loss and
  nothing a user asked for. The cause stays an untested hypothesis and is recorded as one. Reopens if
  a user-facing need for per-location instances appears, or if E66 re-measures and the question
  becomes what the published figures should reward.
- **Rank at intake:** unranked (added 2026-09-24). **Status:** CLOSED 2026-09-25, no change.

## E66 - Decide whether to re-measure the full grid through the shipped harness

- **Target:** `bench/results/`, `README.md` scoreboard, `ROADMAP.md`
- **Change:** ADR 0030's fidelity condition is unmet on sonnet (E64), so the published v0.1.0 figures
  describe the skills as measured through a mechanism that no longer exists, and the shipped harness
  does not reproduce them within variance. Done: a ruling on whether to re-measure every active skill
  on both pinned tiers at k=5 through `bench.yml`, with the baseline arm in the same run set, and
  publish that as the new measurement of record; or to record that the v0.1.0 figures stand, caveated,
  until a release that changes a skill forces a re-measure anyway.
- **Why:** It is the only route to published figures a reader can reproduce with the committed
  harness, which is the claim the receipts argument rests on. It is also expensive: ADR 0031 costed
  230 skill cells before the baseline and rejected it on cost, and the one sonnet cell timed alone
  took 639 seconds.
- **Evidence:** ADR 0030, "Amendment, 2026-09-25"; ADR 0031, "Considered options" option 4 and
  "The gate ran on sonnet, 2026-09-15"; the two sonnet dispatches, which completed 40 of 40 each.
- **Derives from:** E64 (ADR 0030 after the sonnet gate), ruled 2026-09-25.
- **Size:** S to decide, L to act on. **Release:** unscheduled. **Category:** decision.
  **Confidence:** verified.
- **Blocks:** Retiring the "measured through the old mechanism" caveat on every published figure
- **Depends on:** Nothing
- **RULED 2026-09-30 by the maintainer: do not re-measure the grid now.** The v0.1.0 figures
  stand as the measurement of record, with the caveat ADR 0030's 2026-09-25 amendment already
  carries. Each skill is re-measured through the shipped harness when a release changes that skill.
  The first harness-native figures arrive with `critique-forms` at no extra cost: its spec's AC-12
  measures forms and the baseline arm in one run set through `bench.yml`. E67 (accessibility
  expansion) changes `critique-accessibility` and so forces the second.
- **Rank at intake:** unranked (added 2026-09-25). **Status:** CLOSED 2026-09-30.

## E67 - Expand critique-accessibility with the WCAG 2.2 AA criteria checkable from static markup

- **Target:** `skills/critique-accessibility/` (SKILL.md lanes and scope statement, `references/WCAG.md`,
  `scripts/checks.py` and tests), `bench/generator/domains/accessibility.py`, the README catalog
- **Change:** filed 2026-09-25 as "two missing criteria", which **understated the gap about
  fourteenfold**. Checked against the W3C text the same day: WCAG 2.2 has **55 Level A and AA
  success criteria** (31 A, 24 AA). `critique-accessibility` implements **22**. Four are declared
  out of reach in `references/WCAG.md` (No Keyboard Trap, Timing Adjustable, Pointer Gestures,
  Dragging Movements, which need a live page). **The other 29 are never mentioned**, while
  `SKILL.md` says the skill covers levels A and AA "required for AA conformance". Done: the
  criteria among the 29 that are checkable from markup and declared CSS are added, as a new skill
  version measured on both pinned tiers.
- **Ruled 2026-09-25 by the maintainer: expand now (option b)**, adding at least **1.3.4
  Orientation, 1.3.5 Identify Input Purpose, 2.4.7 Focus Visible, 2.5.8 Target Size (Minimum) and
  4.1.3 Status Messages**, each confirmed Level AA from the W3C text. 1.3.5 and 2.5.8 come first
  because they border N2 (critique-forms). **The re-measure is a paid dispatch, confirmed with the
  maintainer before it runs**, even though the ruling anticipated it.
- **A measurement-design question to settle in the spec, not here:** adding injectors to
  `accessibility.py` changes the corpus artifacts, so their sha256 values change and the baseline
  must be re-run on the new corpus. Adding new artifacts instead, and leaving
  `accessibility-001` to `004` untouched, keeps the published comparison intact. The cal1
  recalibration re-ran only the skill because its corpus did not change; this one would.
- **Why:** the published scope claim is not true, and this repository's argument is that its claims
  carry receipts. It also sets a deliberate overlap with N2: both skills will test `autocomplete`
  (accessibility for conformance, forms for autofill and conversion) and touch-target size (24px
  conformance minimum against forms' larger mobile-usability sizes). The library already carries
  one such overlap, unrecorded (`WCAG-3.3.2` and `NNG-H6-LABELED` both test label presence). The
  two this item adds are recorded in both skills' reference files: `WCAG-1.3.5` beside
  `FORMS-AUTOCOMPLETE`, and `WCAG-2.5.8` beside `FORMS-TOUCH-TARGET`.
- **Evidence:** the lane manifest in `skills/critique-accessibility/SKILL.md` (13 scripted, 9
  judged); its scope paragraph and `references/WCAG.md`, "Scope"; the WCAG 2.2 Recommendation
  at `https://www.w3.org/TR/WCAG22/`, read 2026-09-25.
- **Derives from:** N2's revision-2 research pass; decision 8, ruled 2026-09-25.
- **Size:** M to L (five criteria, their injectors and tests, a version bump, a corpus decision,
  and a paid re-measure). **Release:** v0.3.0 (was v0.2.0). **Category:** skills. **Confidence:** verified.
- **Blocks:** Nothing now. It blocked E68 until the maintainer ruled on 2026-10-15 that E68
  lands first.
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-09-25). **Status:** done 2026-10-28. Built 2026-10-27; measured
  as `critique-accessibility` 0.2.0 on both pinned tiers in run set `bench-2026-10-28`, and the version moved with it.
- **Ruled 2026-10-15 by the maintainer:** moves to v0.3.0 at the v0.2.0 cut. The v0.2.0 exit gate,
  re-cut on 2026-09-14, never named this item, and the release does not wait on it. E68 (narrow the
  accessibility scope claim) closed the same day without it, and `references/WCAG.md` lists this
  item's five criteria as checkable and not implemented.
- **Ruled 2026-10-16 by the maintainer: named in `ROADMAP.md` under "Next: v0.3.0"**, as the
  bullet "Accessibility expansion". Until then the backlog tagged it v0.3.0 while the roadmap did
  not mention it. The paid re-measure still needs its own approval before it runs.
- **Built 2026-10-27.** The maintainer ruled the spec's nine decisions on 2026-10-27. WCAG-1.3.5 is
  scripted in `checks.py`; WCAG-2.5.8, WCAG-1.3.4, WCAG-2.4.7 and WCAG-4.1.3 are judged. The
  measurement-design question above resolved the other way: the four existing artifacts did
  change, because each carried two real WCAG-1.3.5 failures, email and phone fields with no
  `autocomplete` token, from one shared builder. An adversarial review found a third base defect of
  the same WCAG-4.1.3 shape, the builder's promo-code error span carrying no live region. The
  builder now sets both `autocomplete` tokens, gives the status card `role="status"`, and gives
  the promo-code error span `aria-live="polite"`, four attributes in total; a new
  `accessibility-005` carries the five plants, and a frozen copy of the old four under
  `bench/corpus/_frozen/v1/` keeps the committed run sets scorable. See
  [E67's spec](../release-plans/_unassigned/E67_accessibility-expansion/spec.md). **Still open:**
  the version move to 0.2.0 and the paid re-measure, which happen together with E73's and need the
  maintainer's own separate go.

## E68 - Narrow critique-accessibility's scope claim to the criteria it actually checks

- **Target:** `skills/critique-accessibility/SKILL.md` (description and scope paragraph),
  `references/WCAG.md` "Scope", `README.md`, `docs/reference/criterion-ids.md`
- **Change:** after E67, roughly 24 of the 55 Level A and AA criteria will still be uncovered, most
  because they need media files, a rendered page or live interaction. Done: the scope claim names
  what the skill checks, and `references/WCAG.md` lists every uncovered criterion with a one-line
  reason, the way it already does for the four live-interaction ones.
- **Why:** the maintainer ruled to expand before narrowing (E67). Narrowing still has to follow,
  because expansion alone leaves the claim false for the remainder.
- **Evidence:** as E67.
- **Derives from:** decision 8, ruled 2026-09-25.
- **Size:** S. **Release:** v0.2.0. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** E67 until 2026-10-15, when the maintainer ruled that E68 lands before the
  v0.2.0 cut and E67 moves to v0.3.0.
- **Rank at intake:** unranked (added 2026-09-25). **Status:** closed 2026-10-15.
- **CLOSED 2026-10-15.** The scope claim now says the skill checks 22 of the 55 WCAG 2.2 Level A and
  AA success criteria, and that a report with no findings is not a conformance claim. The `SKILL.md`
  description and scope paragraph, the skill README, the root README's shelf card, the generated
  catalog and index, and `docs/reference/criterion-ids.md` all say so. `references/WCAG.md`,
  "Scope", lists the 33 unchecked criteria with a reason for each, in three groups: 22 out of reach
  for a static review, 5 checkable and not implemented (E67's expansion), and 6 partly checkable and
  not implemented. The Change line above assumed E67 would land first; it did not, so the list
  covers all 33 rather than about 24. A new test, `scripts/tests/test_wcag_scope_accessibility.py`,
  fails unless the registry and that list are disjoint and together make up the 55 criteria in the
  W3C Recommendation, checked against its text on 2026-10-15. No criterion, check or skill version
  changed.

## E69 - Revisit ADR 0011's npm option now that the toolkit ships on npm

- **Target:** `docs/internal/decisions/0011-gate-wiring-toolkit-wrapper.md`, `scripts/check.mjs`,
  `scripts/gen-plugin-manifest.mjs`, `scripts/gen-index.mjs`, and `TOOLKIT_REF` in
  `.github/workflows/ci.yml` and `release.yml`
- **Change:** ADR 0011 set aside its second option, depending on `agent-skills-toolkit` as an npm
  package, because "the toolkit does not currently ship as a versioned npm package for this
  purpose". It now does: `npx agent-skills-toolkit@1.19.0 .` graded this repository Convergent, 0
  errors, 0 warnings on 2026-09-30. Done: either a recorded decision to move the gate to a pinned
  npm version, or a dated note in ADR 0011 saying why the checkout wrapper stays.
- **Why:** The wrapper needs a toolkit checkout beside the repository and pins an untagged commit.
  A pinned npm version would be a tagged release that `npm audit` and dependency tooling can see.
  Against moving now: npm `1.19.0` ships Standard 0.16, while this repository declares 0.17 from
  `a2a54fa`, so switching today would grade against an older edition. The wrapper also adds this
  repository's own site guards, and the generators reach the toolkit through the same checkout.
- **Evidence:** ADR 0011 "Considered options" item 2; `npm view agent-skills-toolkit version` read
  `1.19.0` on 2026-09-30; the npx run above. The same adoption surfaced two toolkit findings, filed
  as the toolkit's E76 (`selfValidation` has no wrapper value) and E77 (an older grader is silent
  about a newer declared Standard) in agent-skills-toolkit PR 352.
- **Derives from:** E62 (Standard version pin), closed 2026-09-30.
- **Size:** S to decide. **Release:** unscheduled. **Category:** decision. **Confidence:** verified
  for the premise, inference for the trade-off.
- **Blocks:** Nothing
- **Depends on:** Nothing. This item waited for the maintainer's decision on whether
  agent-skills-toolkit deprecates its tier levels. That decision came on 2026-12-25: the tiers are
  being retired, and this plugin dropped its own in v0.4.1. The edits are on the branch
  `build/e69-gate-on-npm-toolkit`, which has no pull request. They were written for a plugin with a
  declared tier and an older toolkit, so check them against `askit.config.json` and the current
  `TOOLKIT_REF` before a catch-up merge with `main`.
- **Rank at intake:** unranked (added 2026-09-30). **Status:** backlog.

## E70 - Teach the skill template how a synthesized rubric lays out its references and anchors

- **Target:** `docs/internal/skill-template.md`, the layout block (line 50) and "Criterion tables
  (`references/<source-id>.md`, one per rubric source)" (line 487)
- **Change:** Two template rules do not fit a rubric synthesized under ADR 0035 (synthesized rubric
  namespace). First, "one per rubric source" would split each FORMS row across every publisher it
  cites, so `critique-forms` keeps one `references/FORMS.md`, named for the namespace. Second, the
  column contract asks for one severity-3 anchor per criterion and has no way to say a criterion
  never reaches severity 3. Three FORMS rows write "Not assigned" in that cell:
  FORMS-SINGLE-COLUMN, capped by ruling, and FORMS-ACTION-LABEL and FORMS-CONFIRM-PASSWORD, which
  never block completion. Done: the template names the one-file-per-namespace layout for a
  synthesized rubric, and names a sanctioned value for a criterion with no severity-3 case.
- **Why:** Both were improvised during the N2 (critique-forms) build, and neither is visible to a
  reader of the template. N5 (critique-checkout) is expected to take a synthesized namespace too, so
  it will meet the same two gaps.
- **Evidence:** `skills/critique-forms/references/FORMS.md`; PR 60 question 12.
- **Derives from:** N2 (critique-forms), built in PR 60.
- **Size:** S. **Release:** unscheduled. **Category:** docs. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-10-02, filed on the maintainer's delegation). **Status:**
  CLOSED 2026-10-29, ruled on the maintainer's delegation. `docs/internal/skill-template.md` now names
  the one-file-per-namespace layout for a rubric synthesized under ADR 0035, and sanctions
  `Not assigned.` plus a one-sentence reason in the Severity 3 cell of a criterion that never reaches
  severity 3. Both rules describe what `critique-forms` already does, so no skill changes.

## E71 - Let a skill keep a bibliography in references/ without a criterion table

- **Target:** `scripts/skill-selftest.py`, the references check (`references-criterion-table-missing`,
  near line 802)
- **Change:** The self-test requires a table with an Operationalization column in every
  `references/*.md` except `severity-anchors.md`. So a skill cannot keep its bibliography beside
  its criteria. `critique-forms` links to the N2 effort's committed `sources.md` instead, under
  `docs/internal/release-plans/_unassigned/`, which moves when the effort is promoted; the craft
  review flagged those links. Done: an exemption for one named bibliography file with a minimal
  check of its own, or a recorded decision that a bibliography stays outside `references/`.
- **Why:** ADR 0035's fourth condition requires a synthesized rubric's bibliography to be
  committed. Today the only place it fits is a release-plan folder whose path is not stable.
- **Evidence:** `scripts/skill-selftest.py` lines 798 to 808;
  `docs/internal/release-plans/_unassigned/N2_critique-forms/craft-review.md`.
- **Derives from:** N2 (critique-forms), built in PR 60.
- **Size:** S. **Release:** unscheduled. **Category:** tooling. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **CLOSED 2026-10-29**, ruled on the maintainer's delegation. `references/sources.md` is now a
  named bibliography exemption. The only check it gets is `references-bibliography-empty`: at
  least one `-` or `*` bulleted line. `critique-forms` keeps its existing N2 (critique-forms)
  `sources.md` under `docs/internal/release-plans/`, unmoved, so this ships the mechanism without
  touching a shipped skill's committed bibliography.
- **Rank at intake:** unranked (added 2026-10-02, filed on the maintainer's delegation). **Status:**
  CLOSED 2026-10-29.

## E72 - Fix the site's rubric attribution for a synthesized namespace before critique-forms goes active

- **Target:** `scripts/gen-site.mjs`, `generateCriteriaExplorer` (from line 1025)
- **Change:** The criteria page assumes a `rubric_sources` id equals a criterion namespace. No
  `critique-forms` source has the id `FORMS`, so the fallback near line 1070 credits every FORMS
  criterion to `rubricSources[0]`, which is `BAYMARD`. The same page heads its sources table
  "Namespace", keeps one source per id across all skills, joins a skill's sources with "and", and
  says its figures come from "the six `SKILL.md` frontmatters". Done: the page attributes a
  synthesized namespace's criteria to the rubric and points to the criterion rows for sources, the
  skill count is computed, and a test in `scripts/tests/gen-site.test.mjs` covers both.
- **Why:** ADR 0035 moved attribution from the ID to the row, and the site still reads it from the
  ID. It does not bite while the skill is `experimental`, because the site renders only `active`
  skills (ADR 0036). It would publish a misattribution the moment the status changes.
- **Evidence:** `scripts/gen-site.mjs` lines 1028 to 1072, read 2026-10-02; PR 60 question 11.
- **Derives from:** N2 (critique-forms), built in PR 60.
- **Size:** S to M. **Release:** v0.2.0. **Category:** fix. **Confidence:** verified by reading the
  code; not reproduced by a site build with the skill active.
- **Blocks:** `critique-forms` moving to `active` (ADR 0036, decision 3).
- **Depends on:** Nothing
- **CLOSED 2026-10-06.** `criterionRubric()` in `scripts/gen-site.mjs` credits a criterion to the
  source whose id prefixes it, then to a source sharing its first segment, and otherwise to the
  synthesized rubric its namespace names, never to the first listed source. The criteria page says
  `FORMS` is synthesized and links each such skill's `references/` file, heads the sources table
  "Source", and computes its skill count. The skill page gains one sentence naming the synthesized
  rubric. Seven tests in `scripts/tests/gen-site.test.mjs` cover it, and the six shipped skills'
  pages are byte-identical except that one header.
- **Rank at intake:** unranked (added 2026-10-02, filed on the maintainer's delegation). **Status:**
  CLOSED 2026-10-06.

## E73 - Make the merge step run the scripted lane itself, instead of trusting the model's copy

- **Target:** `skills/_shared/merge.py` (`_to_raw`, line 143), every `skills/critique-*/scripts/merge.py`
  entry point, and each `SKILL.md`'s assembly step
- **Change:** The merge step takes one findings file the model writes, holding both lanes, and
  trusts it. A finding with no `lane` defaults to `"scripted"`. So a model can drop a script
  finding, or label a judged finding as scripted, and the envelope records it as the script's
  output. Done: `merge.py` runs `checks.py` on `--artifact` itself, takes the scripted lane only
  from that output, and assigns each model finding's lane from `SKILL.md`'s `checks.scripted` and
  `checks.judged` lists. A test per skill shows a dropped and a mislabeled finding are both
  corrected.
- **Why:** The scripted lane is the part of every verdict that needs no trust in a model, because
  it is meant to be byte-reproducible from committed code. In the forms paid run it was not. Sonnet
  dropped 11 script claims in 6 of 20 runs, which cost 11 of 90 scripted-seeded instances at
  criterion level. Haiku labeled 10 judged-criterion findings "scripted" in 3 of 20 runs.
- **Evidence:** `skills/_shared/merge.py:143` (`lane = str(finding.get("lane", "scripted"))`);
  ADR 0037 (the critique-forms ship verdict), check 6, drafted 2026-10-05 and unmerged until the
  run set is published; ADR 0028, which found one cal1 accessibility envelope whose scripted finding's `fix`
  differed from `checks.py`, the same family of defect.
- **Derives from:** The N2 (critique-forms) paid run `37091134037`, analysed 2026-10-03 and
  2026-10-05.
- **Size:** M. **Release:** v0.3.0 (was v0.2.0). **Category:** fix. **Confidence:** the symptoms
  are verified by comparing envelopes with `checks.py`; the cause is inferred from the code and not
  reproduced.
- **Blocks:** Nothing directly. Every future paid run inherits the defect until it lands.
- **Depends on:** Nothing. It changes every skill's protocol, so it wants a spec before a build.
- **Rank at intake:** unranked (added 2026-10-05). **Status:** done 2026-10-28. Built 2026-10-26; every
  skill was re-measured on both pinned tiers in run set `bench-2026-10-28` and its version moved with it, closing AC-9.
- **Ruled 2026-10-15 by the maintainer: leads the next cycle, v0.3.0, instead of v0.2.0.** It changes
  every skill's protocol, which probably means version bumps and paid re-measurement. The v0.2.0
  exit gate is met without it, and
  [ADR 0038 (per-tier consistency floors)](../decisions/0038-consistency-threshold-v2-per-tier-floors.md)
  already reports the scripted lane without gating on it.
- **Ruled 2026-10-23 by the maintainer: D1 through D6, all the recommended option.** See
  [E73's spec](../release-plans/_unassigned/E73_merge-runs-scripted-lane/spec.md) for the full
  decisions.
- **Built 2026-10-26.** `merge.py` runs each skill's own `scripts/checks.py` and takes the scripted
  lane only from that output; a model finding's lane now comes from `SKILL.md`'s `checks.scripted`
  / `checks.judged` declaration (D1-D3), tested with no model call in
  `skills/_shared/tests/test_merge_lanes.py`, parametrized over every registered skill. See
  [ADR 0041 (merge runs the scripted lane itself)](../decisions/0041-merge-runs-the-scripted-lane-itself.md)
  and [E73's spec](../release-plans/_unassigned/E73_merge-runs-scripted-lane/spec.md). **Still open:**
  the version moves (D4) and the paid re-measure (D5, AC-9), both ruled to happen together with
  E67's accessibility expansion and both needing the maintainer's own separate go.

## E74 - Stop the site's Mermaid labels from clipping in the architecture overview

- **Target:** `site/astro.config.mjs` (the `mermaid()` integration), `site/src/styles/custom.css`,
  `docs/explanation/architecture.md` (its `%%{init}%%` directive)
- **Change:** On the live architecture overview page, 11 of the diagram's 20 labels are cut off at
  the right edge of their box, in light and dark alike. "Frozen contract" gets a 96-pixel box for
  115 pixels of text. The labels render in `monospace`, inherited from the `<pre class="mermaid">`
  that hosts the diagram. Neither the integration's `themeVariables.fontFamily` nor the page's own
  `init` directive reaches them: the page-level `#mermaid-*` rule carries no `font-family`, and the
  SVG's inner style falls back to Mermaid's default `"trebuchet ms"`. The boxes were sized for a
  narrower font than the one that draws them. Done: every label on both explanation pages fits its
  box in both themes, checked against a local build before deploy.
- **Why:** The overview is the first diagram a reader meets, and half its labels are unreadable.
  E40 (Mermaid in both themes) found it on 2026-10-29. CHANGELOG's 2026-08-22 caveat had said this
  check was never performed.
- **Evidence:** live page `explanation/architecture/`, measured 2026-10-29 through Playwright by
  comparing each `foreignObject`'s width with its text's rendered width; screenshots in both themes.
  `architecture-detail` measured 0 of 14 clipped with the same probe. The `.mermaid` rules in
  `site/src/styles/custom.css` set no font. Related: the CHANGELOG entry "A brand setting that does
  nothing, across four family sites", which found the integration's `lineColor` ignored the same way.
- **Derives from:** E40 (Mermaid in both themes), closed 2026-10-29.
- **Size:** S. **Release:** v0.3.0. **Category:** site. **Confidence:** the clipping and the
  inherited font are verified on the live site; why the configured font never applies is inferred
  and not reproduced in a local build.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-10-29, filed on the maintainer's delegation). **Status:**
  CLOSED 2026-10-29, on the maintainer's delegation to judgment. The cause: Mermaid sizes each label
  box while the diagram sits in a hidden element under `<body>`, so it measures in the body font,
  then the finished SVG is inserted into `<pre class="mermaid">`, where the HTML labels inherit
  Starlight's monospace. The SVG's own style block sets `font-size` on its root but no
  `font-family`, and its `.label` rule sets only a color, so nothing in the diagram overrides the
  inherited font. Why the configured `fontFamily` never reaches that style block was not
  determined, and it no longer matters for the labels. The fix is one rule in
  `site/src/styles/custom.css`, `pre.mermaid { font-family: inherit; }`, which makes the display
  font the measuring font. A local build reproduced the live reading first (11 of 13 non-empty
  labels clipped, "Frozen contract" in a 96-pixel box for 115 pixels of text). After the fix, the
  same probe read 0 clipped on both explanation pages in both themes, and 0 on the three other
  pages that carry a diagram (`how-we-measure`, `revision-loop`, `critique-contract`). The
  earlier counts of 20 and 14 labels included empty edge labels, which the probe now skips.

## E75 - Decide whether TOULMIN-HEDGE-DENSITY's 0.35 fire line should move

- **Target:** `skills/critique-argument/scripts/checks.py` (the hedged-sentence ratio bands),
  `skills/critique-argument/references/TOULMIN.md` (the Thresholds section),
  `skills/critique-argument/SKILL.md` (its version)
- **Change:** E37 (hedge-density false-positive check) ran the check ADR 0017 named on 2026-10-29.
  Two arguments written to hedge only their uncertain claims both fire. One hedges 3 of 8 sentences
  (0.38) and fires at severity 2. The other hedges 5 of 6 (0.83) and fires at severity 3, though
  nearly every claim in it rests on an unproven projection. The criterion counts hedged sentences
  and cannot tell appropriate caution from evasion. Done: a maintainer ruling among the options
  below, and, for any option that changes behavior, the change, a version move and a measured run.
- **Options:** (A) keep 0.35 and record the false-positive class in the skill's limitations, since
  ADR 0017 calls the criterion a surface trace rather than a verdict; (B) raise the fire line, for
  example to 0.50, which clears the near-threshold fixture but not the heavy one; (C) cap the
  criterion at severity 2, so it can inform a reader but never gate a document. Recommendation, not
  a decision: A or C. B moves the line without answering the design question, and any threshold can
  be crossed by a document that is uncertain about most of what it says.
- **Why:** It is the only fully scripted criterion in `critique-argument`, and its false-positive
  risk was named in ADR 0017 before the skill shipped. It is now measured.
- **Evidence:** the two fixtures and their held results in
  `skills/critique-argument/scripts/tests/test_checks_argument.py`; ADR 0017's Consequences
  section; E37's status line in this file.
- **Derives from:** E37 (hedge-density false-positive check), closed 2026-10-29.
- **Size:** S to decide; M if behavior changes, because that needs a version move and a paid run.
  **Release:** v0.3.0. **Category:** decision. **Confidence:** the two fixture results are
  verified by test; how often the criterion fires falsely across real documents is not measured.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-10-29, filed on the maintainer's delegation). **Status:**
  CLOSED 2026-10-29. The maintainer ruled option A: the 0.35 fire line stays, and `checks.py`,
  `TOULMIN.md` and `SKILL.md` are unchanged, so no version moves and no run is needed. The
  false-positive class is recorded under "Known limitations" in
  `skills/critique-argument/README.md`. It went there rather than into `SKILL.md`, because
  `SKILL.md` is the prompt the bench measured at 0.1.1, and a prose change to it without a version
  move would let the published numbers describe a prompt that no longer ships.

## E76 - Correct the skill READMEs' version lines and guard them against drift

- **Target:** `skills/critique-*/README.md` (the "Version x.y.z." sentence in each),
  `skills/_shared/tests/test_read_skill_version.py`
- **Change:** All seven skill READMEs state a stale version. `critique-accessibility`'s says 0.1.1
  where the skill is 0.2.0, and the other six say 0.1.0 where each is 0.1.1. The skill version is
  already written in three places that `test_read_skill_version.py` holds equal: the `SKILL.md`
  frontmatter, the `library.json` entry and `scripts/checks.py`'s `skill_version=` argument. The
  README is a fourth place that nothing checks, so the re-measure of 2026-10-28 moved every version
  and left every README behind. Done: each README states its skill's current version, and the same
  test fails when a README's version sentence disagrees with `SKILL.md`. Dropping the version
  sentence from the READMEs instead is an equally valid fix, because it removes the copy rather than
  guarding it.
- **Why:** A reader who opens a skill's folder on GitHub sees the README first, and it names a
  version that does not ship.
- **Evidence:** `grep -n "Version 0\." skills/*/README.md`, read 2026-10-29.
- **Derives from:** found while recording E75 (hedge-density recalibration) in
  `skills/critique-argument/README.md`, 2026-10-29.
- **Size:** S. **Release:** v0.3.0. **Category:** docs. **Confidence:** high; all seven lines and
  all seven versions were read.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-10-29). **Status:** CLOSED 2026-10-29. All seven README
  version sentences now state the shipped version: 0.2.0 for `critique-accessibility` and 0.1.1 for
  the other six. The fix keeps the sentences and guards them rather than dropping them.
  `test_read_skill_version.py` gains a test that requires exactly one "Version x.y.z" sentence in
  each registered skill's README, equal to that skill's `SKILL.md` `metadata.version`. It failed on
  the seven stale lines before the correction and passes after it. `scripts/lib/version-manifest.mjs`
  was left alone, because it guards the plugin version against the release tag, not skill versions.
  No skill version moved, because no `SKILL.md` or references file changed.

## E77 - Keep a skill cell's response text when its assembled envelope fails contract validation

- **Target:** `bench/run_bench.py` (`execute_skill_cell` and `execute_grid`)
- **Change:** `execute_grid` validates a skill cell's envelope after `execute_skill_cell` returns, and
  it raises a plain `RuntimeError` when validation fails. That error carries no `raw_text`, so no
  `.refused.txt` file is written. Done: a cell that fails contract validation keeps its response
  text beside the path its envelope would have used, as every other refused cell already does.
- **Why:** The refused-cell text exists so that a failed paid cell can be diagnosed afterwards. This
  failure path still loses that text, so the cause of a failed cell cannot be read back.
- **Evidence:** Dispatch 41741268703 lost `clarity-002`, repetition 5, on 2026-11-03 with
  `summary.by_severity: histogram total 12 does not equal len(findings) (10) plus suppressed_count (5)`.
  Its results branch holds no `.refused.txt` for that cell. `bench/run_bench.py` raises the error at
  the "assembled envelope is not contract-valid" line in `execute_grid`.
- **Derives from:** the critic prose-location measurement of PR 122, closed unmerged on 2026-11-04.
- **Size:** S. **Release:** v0.3.0. **Category:** bench. **Confidence:** high; the code path and the
  missing file were both read.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-11-04). **Status:** done 2026-11-12. `execute_grid` now
  raises `ContractInvalidError`, which carries the scrubbed response text, so a contract-invalid
  cell writes its `.refused.txt` like every other refused cell. The baseline lane's contract check
  carries its text the same way. Held by
  `test_execute_grid_keeps_the_response_of_a_contract_invalid_cell`, which fails without the fix.

## E78 - Rule on the TOULMIN.md note that landed after critique-argument 0.1.1 was measured

- **Target:** `skills/critique-argument/references/TOULMIN.md`, `skills/critique-argument/SKILL.md`
- **Change:** `critique-argument` 0.1.1 was measured at commit `9822b52` in run set
  `bench-2026-10-28`. PR 116 then reworded the Thresholds note in `TOULMIN.md`, and the skill's
  version did not move. Done: the maintainer rules on one of two outcomes before the next release.
  Either the next measured version move carries the note, or the note is reverted so that the
  file matches what was measured.
- **Why:** This repository moves a skill's version when its `SKILL.md` or references file changes,
  as E76's closing note assumes. PR 116's own commit message says the critic reads `TOULMIN.md` at
  run time. A release cut from `main` today would label an unmeasured file as version 0.1.1.
- **Evidence:** `git diff 9822b52 fbd9956 -- skills/critique-argument/references/TOULMIN.md` shows
  the note, and `git log` names PR 116 as its source. Whether the note changes any finding is
  unknown. PR 122's critique-argument comparison cannot separate its effect from that PR's edit.
- **Derives from:** the critic prose-location measurement of PR 122, closed unmerged on 2026-11-04.
- **Size:** S. **Release:** v0.3.0. **Category:** skills. **Confidence:** high that the slip exists;
  low on whether the note affects results.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-11-04). **Status:** closed 2026-11-13.
- **CLOSED 2026-11-13.** The maintainer ruled to revert the note. `references/TOULMIN.md` is
  restored byte for byte to its text at `9822b52`, the commit `bench-2026-10-28` measured, so
  the file shipped as 0.1.1 is the file that was measured, and no version moves. The fixture
  facts the note carried stay in `skills/critique-argument/README.md`, which the critic does not
  read at run time.

## E79 - Decide whether SKILL.md's top-level checks and rubric_sources keys should move for portability

- **Target:** every `skills/critique-*/SKILL.md` frontmatter
- **Change:** `agent-skills-toolkit` 1.23.0 adds advisory ADV1 (portability). It reports that
  claude.ai and the Skills API reject any top-level `SKILL.md` key outside a six-field list. All
  seven skills declare `checks` and `rubric_sources` at the top level. Done: the maintainer rules
  on whether the skills should load on those two surfaces. If so, both keys move under `metadata`,
  which the advisory says is always allowed, and every reader of those keys moves with them.
- **Why:** A skill that passes the gate can fail on upload to claude.ai. Claude Code accepts these
  keys, so nothing fails today, and the advisory is not a gate failure.
- **Evidence:** `scripts/advisory/adv1-portability.mjs` in the toolkit's npm package, version 1.23.0,
  read 2026-11-03. `grep -lE "^(checks|rubric_sources):" skills/critique-*/SKILL.md` lists all seven
  skills. This entry has not tested an upload, and it has not checked whether the Standard requires
  these keys at the top level.
- **Derives from:** the comparison for E69 (npm option for the gate), 2026-11-03.
- **Size:** M. **Release:** unscheduled. **Category:** skills. **Confidence:** high that the keys are
  top-level; medium on the rejection, which rests on the toolkit's vendor citation.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-11-04). **Status:** open.

## E80 - Decide whether the output bound should rank scripted findings ahead of judged ones

- **Target:** `skills/_shared/envelope.py` (`_rank_key`, `rank_and_bound`)
- **Change:** Below severity 3, the envelope keeps five findings. It ranks them by severity, then
  criterion, then location, so the lane plays no part. A judged finding that differs between
  repetitions can therefore displace a deterministic scripted finding. Done: the maintainer rules
  on whether scripted findings outrank judged ones at equal severity.
- **Why:** ADR 0038's 2026-10-30 amendment attributes the scripted lane's shortfall below 1.000 to
  this bound, and it leaves this question undecided. A change would alter what shipped skills
  report, so it needs version moves and a paid re-measure.
- **Evidence:** `skills/_shared/envelope.py` sets `OUTPUT_BOUND_BELOW_SEVERITY_3 = 5`, and
  `_rank_key` has no lane term. `critique-clarity`'s scripted lane reads 0.881 on Sonnet in ADR
  0038, whose amendment states "What this amendment does not decide." Added 2026-11-15: E54's
  live run shows the reverse case. On a 91-line PRD, `critique-clarity` found 68 scripted and 5
  judged findings, and the five slots below severity 3 all went to scripted findings, so the
  envelope shows no judged finding at all and does not say which lane was suppressed
  (`examples/recipes/cross-library-composition.md`). Any ruling here should weigh both directions.
- **Derives from:** ADR 0038 (per-tier consistency floors), amended 2026-10-30.
- **Size:** M. **Release:** unscheduled. **Category:** contract. **Confidence:** high; the code and
  the ADR were both read.
- **Blocks:** Nothing
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-11-04). **Status:** closed 2026-12-20. Ruled
  2026-11-26, built 2026-11-30, corpus re-planned 2026-12-14 (PR 210), measured as run set
  `bench-2026-12-19`, and merged in PR 194 on the maintainer's ruling to merge as measured. The
  scripted lane reads 1.000 consistency in 13 of 14 cells. ADR 0038's floors were re-derived the
  same day, and `critique-argument`'s Haiku drop is filed as E109.
- **Ruled 2026-11-26 by the maintainer: give each lane its own slots below severity 3.** The
  ruling rejected two alternatives. Keeping the lane-blind rule fixes neither failure. Ranking
  scripted ahead of judged makes the scripted lane deterministic but guarantees E54's failure,
  because any run with five or more scripted findings below severity 3 would show no judged one.
  The ruled design:
  - Scripted findings fill up to 3 of the 5 slots, ranked as `_rank_key` ranks them today.
  - Judged findings fill the remaining slots, so they always get at least 2.
  - When scripted findings fill fewer than 3 slots, judged findings may take the spare ones.
  - Spare judged slots never pass to the scripted lane. If they did, which scripted findings
    appear would depend on how many judged findings a repetition produced, which is the
    nondeterminism this item exists to remove.
  - The 3-and-2 split was proposed in the walk and has not been measured. The re-measure that
    ships it is also its test.
- **What the build needs:** a change to `rank_and_bound` and its tests. `contract/validate.py`
  keeps its own copy of the bound for a warning rule, so it is read for agreement. Every shipped
  skill reports differently afterwards, so each needs a version move, and the change needs a paid
  re-measure on both tiers. Each of those needs the maintainer's go. E82 (non-prose markdown read
  as prose) also needs a version move and a re-measure, so the two can share one dispatch, as E73
  and E67 did on 2026-10-28.
- **Tracked as:** issue #157 (filed 2026-11-29).

## E81 - Record how many attempts each skill cell took

- **Target:** `bench/run_bench.py` (`_call_skill_lane_with_text`, `execute_grid`) and the run's
  provenance output
- **Change:** `_call_skill_lane_with_text` tries a skill cell up to `SKILL_RUN_ATTEMPTS` (3) times
  when the response holds no envelope, and the attempt number is a loop variable that nothing
  records. A cell that succeeded on its third attempt looks the same as one that succeeded on its
  first. Done: each cell's attempt count is written beside its envelope or its `.refused.txt`, in a
  file that no envelope reader discovers, and the run prints a per-skill total.
- **Why:** PR 122 (critic prose-location fix) could not be measured, partly because its one
  remaining benefit, fewer retries, is invisible to this bench. A prompt fix that makes a skill
  finish more reliably needs this count before any paid run can show it. The count covers only the
  harness's own retries. Rewrites that happen inside one CLI call, such as the model fixing an
  envelope that `merge.py` rejected, would need the CLI transcript, which this item does not add.
- **Evidence:** `bench/run_bench.py` sets `SKILL_RUN_ATTEMPTS = 3`, and `attempt` appears only as the
  loop variable. The PR 122 measurement concluded that "a future measurement of a prompt fix needs a
  retry or refusal instrument first".
- **Derives from:** the critic prose-location measurement of PR 122, closed unmerged on 2026-11-04,
  whose wrap noted that no backlog item covered the retry count.
- **Size:** S. **Release:** unscheduled. **Category:** bench. **Confidence:** high; the code path was
  read.
- **Blocks:** Measuring any prompt fix whose benefit is fewer retries.
- **Depends on:** Nothing
- **Rank at intake:** unranked (added 2026-11-12). **Status:** done 2026-11-12. Every skill cell
  writes `<tier>-r<n>.json.attempts.txt` with its CLI call count, on success and on a refusal that
  reached the CLI, and `run_bench.py` prints a per-skill total after the cell count. Baseline cells
  record none. Held by six tests in `bench/tests/test_run_bench.py`.

## E82 - critique-clarity's scripted lane reads markdown tables as prose

- **Target:** `skills/critique-clarity/scripts/checks.py` and the shared paragraph and sentence
  segmentation it relies on
- **Change:** The scripted lane splits a markdown table into "sentences" and "paragraphs" as if it
  were prose, so table rows trigger prose criteria. On a 91-line PRD, 8 of the 29 findings shown
  quoted table text as their evidence: a four-row table reported as a "104-word sentence"
  (PLAIN-SENTENCE-LENGTH, WILLIAMS-SHAPE), negations in separate cells counted as one double
  negative (PLAIN-DOUBLE-NEGATIVE), and a header row read as a paragraph's opening sentence
  (PLAIN-PARAGRAPH). Six of the eight were severity 3, enough on their own to fail any gate
  threshold below six. A second, less certain pattern from the same run: a paragraph that opens with
  a bold run-in label (`**What this release does.**`) appears to have the label alone read as its
  opening sentence (four PLAIN-PARAGRAPH findings). Done: table rows, and probably run-in labels, are
  excluded from prose segmentation or handled explicitly, with a golden fixture that holds a table.
- **Why:** `critique-clarity`'s Artifact claim names PRDs, and PRDs routinely carry tables. A skill
  whose scripted lane fires on every table produces findings a reader has to reject one by one, and
  severity-3 false positives fail a CI gate on documents that are not unclear.
- **Evidence:** `examples/recipes/cross-library-composition.md` and its
  `cross-library-prd/envelope.json` as committed on 2026-11-15 (findings F-001, F-007, F-012,
  F-013, F-015, F-024, F-025, F-026; that envelope was replaced by the 2026-12-19 re-run and is in
  git history before it). The scripted lane reproduces them with no model call: `python scripts/checks.py
  --repo-root ../../examples/recipes/cross-library-prd ../../examples/recipes/cross-library-prd/prd.md`
  from `skills/critique-clarity/`. No file in `bench/corpus/` or `skills/critique-clarity/examples/`
  contains a markdown table delimiter row (`|---`, checked 2026-11-15), which is why measurement never
  surfaced it.
  Added 2026-11-16 from E83's free pre-screen: the class is wider than tables. On a 25-line email of
  plain prose, bold label lines, a salutation, a sign-off and list items each drew PLAIN-TRANSITIONS at
  severity 3 (10 of 11 severity-3 findings), and list items were joined into one 43-word sentence; on
  the unextracted sample, YAML inside a code fence and `---` rules were read as paragraphs. The
  run-in-label pattern above is therefore confirmed. Details:
  [E83's pre-screen record](../release-plans/_unassigned/E83_best-in-class-examples/phase-3-prescreen.md).
  Added 2026-11-29 from the build brainstorm: four more constructs and a second skill. On a scratch
  file, clarity also quoted YAML front matter, a fenced code block, an HTML comment and a
  reference-link definition (`[1]: https://...`) as prose findings. `critique-argument` carries a
  copy of the same `_parse_blocks` (`skills/critique-clarity/scripts/checks.py:77`,
  `skills/critique-argument/scripts/checks.py:111`), and its word count on that file appears to
  include the code and comment text. The scope therefore widens: one shared "prose view" helper in
  `skills/_shared/` that strips front matter, fences, comments and link definitions, and marks
  tables and run-in labels as non-prose, used by both skills. Confidence: reported for clarity's
  misfires (an agent ran them), inferred for argument's word count.
- **Derives from:** E54 (cross-library composition), its one live run on 2026-11-15.
- **Size:** M. **Release:** unscheduled. **Category:** skills. **Confidence:** high for tables, read
  from the evidence text of each finding; medium for run-in labels.
- **Blocks:** Nothing
- **Depends on:** Nothing. A fix changes what a shipped skill reports, so it needs a version move
  and a paid re-measure of `critique-clarity`, and of `critique-argument` under the widened scope.
- **Rank at intake:** unranked (added 2026-11-15). **Status:** closed 2026-12-18. Merged in PR 199
  with `critique-clarity` and `critique-argument` moved to 0.1.2, each carrying its 0.1.1 measured
  figures under ADR 0044 (carry scores forward when the benchmark sees no change): the scripted
  output on the documents 0.1.1 was scored on (four for clarity, three for argument) is identical,
  and nothing the model is given changed. The recipe was re-run live on 2026-12-19 at 0.1.2: 15
  findings shown instead of 29, and none quotes a table.
- **Tracked as:** issue #158 (filed 2026-11-29).

## E83 - Best-in-class worked examples for every skill

- **Target:** `examples/<domain>/` for all seven skills, and a new `examples/<domain>/flagship/`
- **Change:** Every skill's worked example is a copied golden fixture, 9 to 78 lines, whose judged
  findings are curated and stamped `run.model: "illustrative"`. No example shows a live judged
  finding, a severity-4 finding, or a clean result, and three READMEs print stale scripted output.
  Done: each skill keeps its corrected walkthrough and gains a flagship, one live, dated run on a
  realistic artifact, meeting the eight criteria in the plan.
- **Why:** A worked example exists so a reader can decide whether to trust a skill. Today the
  judged lane, the part a reader most needs evidence for, is the part no example has run.
- **Evidence:** the 2026-11-15 inventory of `examples/`, summarized in the plan; E54's live run
  (`examples/recipes/cross-library-composition.md`), which showed what a realistic artifact exposes.
- **Derives from:** the maintainer's request on 2026-11-15 for a plan for best-in-class examples of
  each skill's output.
- **Size:** L. **Release:** unscheduled. **Category:** docs. **Confidence:** verified for the
  inventory; the plan's recommendations are medium confidence and are the maintainer's to rule.
- **Blocks:** Nothing
- **Depends on:** Its paid phase depends on E82 (tables read as prose) and E80 (output-bound
  ranking), per decision D8, and on a separate go. Phases 1 and 2 depend on nothing.
- **Rank at intake:** unranked (added 2026-11-15). **Status:** open; phases 1 and 2 done 2026-11-15; phases 3 and 3b done 2026-11-16 for six skills, with microcopy's source and criterion 4 ruled on 2026-11-26, recorded in [E83's pre-screen record](../release-plans/_unassigned/E83_best-in-class-examples/phase-3-prescreen.md).
- **Plan:** [E83's plan (best-in-class examples)](../release-plans/_unassigned/E83_best-in-class-examples/plan.md),
  drafted 2026-11-15; all eight decisions ruled 2026-11-15, every recommendation accepted.
- **Tracked as:** issue #159 (filed 2026-11-29).

## E84 - Scripted lanes crash on Windows when a finding holds a non-cp1252 character

- **Target:** `skills/_shared/runner.py`, which every skill's `scripts/checks.py` prints through
- **Change:** The runner prints the envelope with `ensure_ascii=False`. When stdout is a pipe on
  Windows, Python encodes it with the locale code page (cp1252), so a finding that quotes a character
  outside cp1252, such as "→", raises `UnicodeEncodeError` and the skill gets a traceback instead of
  an envelope. Done: the runner writes UTF-8 whatever the platform (for example by reconfiguring
  stdout), and a test runs a scripted lane through a pipe with such a character in its evidence.
- **Why:** Step 2 of every skill's protocol runs the scripted lane through a shell and reads its
  stdout. On Windows that is a pipe, and Claude Code's Bash tool sets neither `PYTHONUTF8` nor
  `PYTHONIOENCODING`, so any document quoting an arrow, a mathematical symbol or most non-Latin text
  can break a run.
- **Evidence:** `critique-clarity`'s scripted lane on the pm-skills stakeholder-update sample crashed
  through Claude Code's Bash tool on 2026-11-16 and succeeded with `PYTHONUTF8=1`. CI runs on Linux,
  where stdout is UTF-8, which is why no job saw it. [E83's pre-screen record](../release-plans/_unassigned/E83_best-in-class-examples/phase-3-prescreen.md).
- **Derives from:** E83 (best-in-class examples), phase 3b.
- **Size:** S. **Release:** unscheduled. **Category:** skills. **Confidence:** high that the crash
  occurs; medium that a live skill run on Windows hits it, because E54's Windows run succeeded.
- **Blocks:** Nothing
- **Depends on:** Nothing. The fix changes no byte of output on Linux or macOS. On Windows,
  characters inside cp1252, such as curly quotes, are now written as UTF-8 rather than cp1252
  bytes, which is what every reader expects. No skill's prose changed, so no version moves.
- **Rank at intake:** unranked (added 2026-11-16). **Status:** closed 2026-11-16.
  `skills/_shared/stdio.py`'s `write_json()` now prints JSON for the scripted runner, `merge.py` and
  `revision_loop.py`, which all had the same print. `skills/_shared/tests/test_stdio.py` forces a
  cp1252 stdout and covers the crash end to end. The pre-screen document that crashed now prints
  through a plain pipe, byte-identical to its `PYTHONUTF8=1` run apart from the timestamp.

## E85 - critique-accessibility reads a `background:` shorthand holding `var()` as no background

- **Target:** `skills/critique-accessibility/scripts/checks.py`, background resolution for WCAG-1.4.3
- **Change:** The file documents that a colour it cannot parse, such as a CSS variable, skips the
  check for that element. `background-color: var(--x)` is skipped, but `background: var(--x)` is
  treated as no background: the resolver walks up to the page default and reports, for white text,
  "#ffffff on background #ffffff, contrast ratio 1.00:1". Done: a shorthand whose colour cannot be
  parsed is "cannot determine", the same as the longhand, with a golden fixture that holds one.
- **Why:** The finding's evidence is a number a reader will check, and it is false. On the
  pm-skills lean-canvas sample the true ratios are 2.15:1 and 3.76:1, so the verdict happened to be
  right, but a variable holding a dark colour would draw a false failure.
- **Evidence:** a five-line reproduction, and nine severity-3 findings on the lean-canvas sample's
  confidence badges ([E83's pre-screen record](../release-plans/_unassigned/E83_best-in-class-examples/phase-3-prescreen.md)).
- **Derives from:** E83 (best-in-class examples), phase 3b.
- **Size:** S. **Release:** unscheduled. **Category:** skills. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing. A fix changes what a shipped skill reports, so it needs a version move
  and a re-measure of `critique-accessibility`.
- **Rank at intake:** unranked (added 2026-11-16). **Status:** closed 2026-12-18. Merged in PR 150
  with `critique-accessibility` moved to 0.2.1, which carries 0.2.0's measured figures under ADR
  0044 (carry scores forward when the benchmark sees no change): the scripted output on the five
  documents 0.2.0 was scored on is identical, and nothing the model is given changed.
- **Tracked as:** issue #160 (filed 2026-11-29).

## E86 - critique-microcopy grades a document that is not in its format

- **Target:** `skills/critique-microcopy/scripts/checks.py`, and the skill's input step
- **Change:** ADR 0018 sets the artifact format as annotated screens, with a bare list of strings
  accepted as degraded input. Given a product edge-cases document, which is neither, the scripted
  lane treats every paragraph as a message: 31 NNG-EM-CONSTRUCTIVE findings at severity 3 on
  headings, a list of related documents, a code fence and a table row. Done: an input with no
  recognizable message annotations and no string list is refused or reported as unreadable, the way
  `critique-docs` reports an undeclared mode, rather than graded.
- **Why:** Product documents are where error copy is usually first written, so this input is
  likely. A wall of severity-3 findings on a document the skill does not claim fails any CI gate
  and tells the reader nothing about its messages.
- **Evidence:** [E83's pre-screen record](../release-plans/_unassigned/E83_best-in-class-examples/phase-3-prescreen.md), the microcopy row.
- **Derives from:** E83 (best-in-class examples), phase 3b.
- **Size:** M. **Release:** unscheduled. **Category:** skills. **Confidence:** high for the
  behaviour; the remedy (refuse, or report unreadable) is the maintainer's call.
- **Blocks:** Nothing
- **Depends on:** Nothing. A fix changes what a shipped skill reports, so it needs a version move.
- **Rank at intake:** unranked (added 2026-11-16). **Status:** closed 2026-12-18. Merged in PR 195
  with `critique-microcopy` moved to 0.1.2, which carries 0.1.1's measured figures under ADR 0044
  (carry scores forward when the benchmark sees no change) by a recorded exception: the scripted
  output on the four documents 0.1.1 was scored on is identical, but the new SKILL.md paragraph
  changes what the model is given. Its trigger never fires on those documents.
- **Tracked as:** issue #161 (filed 2026-11-29).

## Intake: build brainstorm, 2026-11-29

E87 through E101 entered together, from a brainstorm the maintainer asked for on 2026-11-27. Five
read-only agents each swept one surface: the scripted lanes, the bench internals, the contract and
CI, the adoption path with the ADRs and specs nobody had re-read, and new components. No model was
called, and nothing was edited during the sweep. The session then re-ran the claims each item rests
on where it could. Each item's Confidence line says which evidence was **verified** (re-run by the
session on 2026-11-27), **reported** (an agent ran it and the session did not re-run it) or
**inferred** (nobody ran it). Two new-component proposals from the same pass are N6 and N7 in
[new-components.md](new-components.md). Candidates the maintainer did not choose to file stay in
the session's local research notes.

## E87 - Gate exit codes collide with usage and read errors

- **Target:** `skills/_shared/runner.py` (`build_parser`, `run_scripted_lane`) and
  `contract/validate.py` (`load_document` and the CLI's exception handling)
- **Change:** Under `--gate`, exit 1 means a severity-4 finding and exit 2 means severity-3
  findings over the threshold. A mistyped flag on `checks.py --gate` exits 2 through argparse, and an
  envelope the validator cannot decode raises a traceback that exits 1. A negative `--threshold`
  reaches the envelope builder and reports "checks.py produced an invalid envelope" (exit 3), which
  blames the skill for the caller's mistake. Done: every usage or read failure on either path exits
  4 with a one-line message, a negative threshold is a usage error, and tests hold each case.
- **Why:** A CI consumer reads the exit code, not the text. Today a typo or an unreadable file is
  reported as a real quality failure, which is exactly what the gate exists to make trustworthy.
- **Evidence:** `checks.py a.md --gate --bogus` printed "unrecognized arguments" and exited 2;
  `python -m contract.validate <utf-16 envelope> --gate` printed a `UnicodeDecodeError` traceback
  and exited 1 (both re-run 2026-11-27). `contract/validate.py:899` and
  `skills/_shared/revision_loop.py:446` already use a raising parser; `runner.py` does not.
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI surface).
- **Size:** S. **Release:** unscheduled. **Category:** contract. **Confidence:** verified for the
  flag and the traceback; reported for the negative threshold.
- **Blocks:** E100 (a Windows CI leg), which should start green
- **Depends on:** Nothing. No shipped skill reports anything different on valid input, so no version
  moves.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-29. `runner.py` raises
  on a bad argument instead of letting argparse exit 2, rejects a negative `--threshold` as a usage
  error, and reports a check function that raises as one `internal error` line with code 3. The
  validator turns a non-UTF-8 file into a usage error (4 under `--gate`, 1 without). Five tests in
  `skills/_shared/tests/test_runner.py` and `contract/tests/test_gate.py` failed before the change
  and pass after it. Decoding UTF-16 instead of refusing it is E88's job.

## E88 - Read-side encoding: inputs are assumed to be UTF-8

- **Target:** `contract/validate.py` (`load_document`), `skills/_shared/merge.py` (`--findings` and
  stdin), `skills/_shared/artifact.py` (`load_artifact`)
- **Change:** E84 made every printer write UTF-8. Nothing changed on the read side. A file saved by
  Windows PowerShell 5.1's `>` redirect is UTF-16, which the validator and `merge.py --findings`
  cannot decode, and piped stdin on a Windows console decodes as cp1252, so a quoted "café →"
  arrives garbled. Done: a UTF-16 file with a byte-order mark is decoded or refused with a message
  that names its encoding, stdin is read as UTF-8, and tests force each case.
- **Why:** The maintainer works on Windows, and a garbled evidence quote is a finding whose evidence
  no longer quotes the artifact.
- **Evidence:** the validator traceback on a UTF-16 envelope (re-run 2026-11-27);
  `sys.stdin.encoding` reported as cp1252 with piped UTF-8 arriving as `caf\xc3\xa9` (reported);
  `load_artifact` tries only `utf-8-sig` (read).
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI, and scripted-lane surfaces).
- **Size:** S. **Release:** unscheduled. **Category:** contract. **Confidence:** verified for the
  validator; reported for stdin.
- **Blocks:** E100 (a Windows CI leg)
- **Depends on:** Nothing. No version moves: in-format UTF-8 input reads the same.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-29. A new
  `contract/textio.py` reads contract documents as UTF-8, or as UTF-16 when a byte-order mark says
  so, and reads stdin by bytes instead of through the console code page. The validator,
  `merge.py` (`--findings` and stdin) and `revision_loop.py` use it. An artifact is still refused
  when it is UTF-16, because its hash covers its bytes and the critic reads the file itself, but
  the message now names UTF-16 and says to save as UTF-8. `skills/_shared/tests/test_read_encoding.py`
  forces `PYTHONIOENCODING=cp1252` on the merge step's stdin; five of its seven tests failed before
  the change.

## E89 - A lane passes the gate on input it never assessed

- **Target:** `skills/_shared/runner.py`, each skill's input preflight, and the contract
- **Change:** An empty file, or a file of the wrong kind, yields an envelope with no findings and
  `gate: pass`. `critique-docs` already says when it cannot assess a page (an undeclared `mode:`),
  but nothing gives the other skills a way to say so. Done: a lane that cannot assess its input
  says so in the envelope, the gate does not report that as a pass, and each skill has a test for
  empty and wrong-kind input. E86 (microcopy grades out-of-format input) becomes the microcopy case
  of this mechanism.
- **Why:** A green CI gate on a document no check examined is a false claim the gate makes on the
  project's behalf.
- **Evidence:** re-run 2026-11-27: `critique-usability` on an empty `.html` exited 0 with zero
  findings and `gate: pass`; `critique-accessibility` on a markdown file did the same;
  `critique-forms` on an `<input>` fragment with no `<form>` passed with one finding.
- **Derives from:** the 2026-11-29 build brainstorm (scripted-lane surface).
- **Size:** M. **Release:** unscheduled. **Category:** contract. **Confidence:** verified for the
  behaviour; how the contract carries the signal is open.
- **Blocks:** Nothing
- **Depends on:** A maintainer ruling on the contract field, through an ADR, because it is a contract
  1.2.0 change. Output on in-format input does not change.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #162 (filed 2026-11-29).

## E90 - critique-clarity and critique-microcopy slow down sharply on large inputs

- **Target:** `skills/critique-clarity/scripts/checks.py`, `skills/critique-microcopy/scripts/checks.py`
  (`_parse_messages` and its per-message loops), `skills/_shared/artifact.py` (no size cap)
- **Change:** Clarity took 2.8 seconds on 300 KB and over 40 seconds on 6.7 MB. Microcopy took 2
  seconds on 300 KB and over 100 seconds on 1.5 MB. The other five lanes finished the same files in
  about a second. Done: the superlinear step is found and removed, with a regression test that a
  1.5 MB input finishes within a stated bound. If a size cap is added instead, it fails with a clear
  message, and that changes output only on inputs past the cap.
- **Why:** A CI job on a large generated document appears to hang, with no output to say why.
- **Evidence:** the agent's timings on scratch files (reported). The cause is inferred from how the
  time scales; nothing was profiled.
- **Derives from:** the 2026-11-29 build brainstorm (scripted-lane surface).
- **Size:** S to M. **Release:** unscheduled. **Category:** skills. **Confidence:** reported for the
  timings; inferred for the cause.
- **Blocks:** Nothing
- **Depends on:** Nothing. A pure speed fix needs no version move.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30. The cause was not in
  either skill. `cProfile` showed the time in `jsonschema`'s pairwise `equal()`: the contract schema
  puts `uniqueItems: true` on `findings`, and jsonschema compares every pair of objects, so
  validating thousands of findings was quadratic. `contract/validate.py` now extends the validator
  with a hash-based `uniqueItems` that answers "all distinct" in linear time and hands any array
  with a possible duplicate to the stock keyword, so it can never pass an array the stock check
  fails, and error text is unchanged. Clarity on 1.5 MB went from 12.9 s to 2.1 s, and microcopy
  from 40 s to 2.7 s; the reported 6.7 MB and 100 s figures were not reproduced. The output of both
  skills on 89 in-repo artifacts was byte-identical before and after.
  `contract/tests/test_unique_items_linear.py` checks 17 arrays against the stock keyword and times
  8000 findings at about 0.03 s, against about 59 s before; two lane-level timing guards at 1.5 MB
  have a 30 s bound.
- **Tracked as:** issue #163 (filed 2026-11-29).

## E91 - Move the code the seven scripted lanes copy into skills/_shared

- **Target:** the seven `skills/critique-*/scripts/checks.py` files and new modules in
  `skills/_shared/`
- **Change:** `_find_repo_root` is identical in all seven lanes, `_parse_html` in accessibility,
  forms and usability, and `_split_sentences` in clarity and docs. Accessibility and forms also
  carry near-copies of the CSS code (`_strip_at_rules`, `_parse_declarations`, the cascade and
  selector matching). Done: each duplicated function lives once in `skills/_shared/`, in staged
  pull requests, and every golden and example envelope is byte-identical before and after.
- **Why:** A fix lands in one copy and not the other. E85's bug (a `background:` shorthand holding
  `var()` read as no background) lives in accessibility's CSS code, and forms has its own copy, so
  forms may carry the same bug.
- **Evidence:** the agent compared function hashes across the seven files (reported). That forms
  carries E85's bug is inferred and untested.
- **Derives from:** the 2026-11-29 build brainstorm (scripted-lane surface).
- **Size:** M. **Release:** unscheduled. **Category:** skills. **Confidence:** reported.
- **Blocks:** Nothing
- **Depends on:** Nothing. No version moves if output is byte-identical. E82's shared prose-view
  helper covers the `_parse_blocks` copies, so do E82 first or together.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #164 (filed 2026-11-29).

## E92 - The bench's HTML location scorer cannot read line-number anchors

- **Target:** `bench/metrics/resolve_html.py` and its tests, and `bench/README.md`'s html anchor table
- **Change:** `bench/metrics/resolve_markdown.py:28-29` resolves `line N` and `lines N-M`. The HTML
  resolver has no line handling at all. A location such as "line 21, `<img>` element" is therefore
  unresolvable, and a correct finding scores as a location miss. Done: the HTML resolver maps `line
  N`, alone or with a tag word, to the element that starts on that line (`HTMLParser.getpos()`),
  every committed envelope is rescored offline, `results.json` and `variance.json` are regenerated,
  and the change in each figure is stated.
- **Why:** An offline rescore found 171 of 2,590 skill location claims (7%) and 427 of 2,851
  baseline claims (15%) on html unresolvable, most containing `line <digits>`. The scorer
  undercounts both lanes, and the baseline more, which bears on the skill-versus-baseline claim.
- **Evidence:** the missing line handling in `resolve_html.py` (verified by grep, 2026-11-27); the
  counts from the agent's offline rescore of committed envelopes (reported).
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** S to M. **Release:** unscheduled. **Category:** measurement. **Confidence:** verified
  for the gap; reported for the counts.
- **Blocks:** Nothing
- **Depends on:** A maintainer ruling that published location figures may move through a rescore
  with no new model run. No paid run is needed.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #165 (filed 2026-11-29).

## E93 - The HTML scorer credits a location for a bare word that happens to be an element id

- **Target:** `bench/metrics/resolve_html.py:239-245`, `bench/README.md`
- **Change:** When a location carries no `#id`, every word in it is looked up as an element id. The
  corpus has ids such as `body`, `header`, `footer`, `nav` and `email`, so "the body text near the
  bottom" resolves to `body#body` and can score a hit. Done: only an exact id token, an id in
  backticks or quotes, or a non-structural id of a minimum length matches, with regression tests and
  a stated rescore delta.
- **Why:** It inflates location accuracy for the skill and the baseline, and the baseline is scored
  on location alone.
- **Evidence:** the agent's probe on `accessibility-001` (reported).
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** S. **Release:** unscheduled. **Category:** measurement. **Confidence:** reported; how
  often it fires in real envelopes is unknown until the rescore.
- **Blocks:** Nothing
- **Depends on:** The same ruling as E92. Do both in one rescore.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #166 (filed 2026-11-29).

## E94 - Band the false-positive rate on clean artifacts

- **Target:** each `bench/generator/domains/*.py` recipe list, `bench/generator/verify.py`,
  `bench/variance.py`, `bench/results/variance.json`
- **Change:** Each skill domain holds exactly one clean artifact (`MIN_CLEAN_ARTIFACTS_PER_DOMAIN = 1`
  in `verify.py`), and `variance.py:375` marks `clean_fp_rate` as not banded. Done: at least three
  clean artifacts per domain, each from a different seed, a bootstrapped band for the clean
  false-positive rate, and a composition check that requires the new floor.
- **Why:** How often a skill invents a problem on a good document is the precision question a reader
  asks first, and today it rests on one document per skill.
- **Evidence:** `verify.py` and `variance.py:375` (reported); the corpus holds eight manifests with
  no defects, one per domain plus the toy (reported).
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** M. **Release:** unscheduled. **Category:** measurement. **Confidence:** reported.
- **Blocks:** Nothing
- **Depends on:** Nothing to build. The measurement needs a small paid run, which needs the
  maintainer's go. New corpus artifacts leave every existing cell's figures unchanged.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #167 (filed 2026-11-29).

## E95 - The bench's scorer and generator split markdown blocks differently

- **Target:** `bench/metrics/markdown_blocks.py` (around lines 95 to 115), `bench/generator/blockparse.py`
- **Change:** The scorer closes a code fence on any fence-looking line. The generator tracks the
  fence's character and length (`_closes_fence`). A `~~~` block holding a backtick line gives 6
  blocks to the scorer and 4 to the generator, so a "paragraph 4" location can be scored against
  the wrong paragraph. Done: one parser is declared normative or both agree, with a differential
  test over fences, nested fences, tables and blockquotes.
- **Why:** It has no effect on today's numbers, because the corpus holds no fences or tables. It
  becomes a scoring bug the moment the corpus seeds E82-class defects, which measuring E82's fix
  needs.
- **Evidence:** the agent's probe (reported).
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** S. **Release:** unscheduled. **Category:** measurement. **Confidence:** reported.
- **Blocks:** A corpus that seeds tables, fences or lists
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30. The scorer,
  `bench/metrics/markdown_blocks.py`, is normative, as `bench/README.md` already said. It now closes
  a fence only on the opener's character, at least as long as the opener, with nothing after it but
  whitespace, and an unclosed fence runs to the end. The generator's `bench/generator/blockparse.py`
  was fixed in three places to match: a block ends at its closing fence, a closing fence may carry
  trailing whitespace, and a list marker needs a space. `bench/tests/test_block_parser_parity.py`
  runs both parsers over 45 documents; 17 of its 91 cases failed before. No published figure moved:
  the corpus still verifies byte-identical, and the variance command with `--committed` reproduces
  all 288 cell-metrics of `results.json` exactly.
- **Tracked as:** issue #168 (filed 2026-11-29).

## E96 - Bench ergonomics: per-cell duration, a cost estimate, narrower runs, and a stale manifest

- **Target:** `bench/run_bench.py`, `bench/results/measurement-manifest.json`, a test
- **Change:** A paid dispatch is planned blind: `--dry-run` lists cells and nothing else, no cell
  records its duration, and a run cannot be narrowed below a whole skill. Separately,
  `measurement-manifest.json` still says 2026-07-31, contract 1.0.0 and accessibility 0.1.0, with no
  forms skill. Done: each cell records its wall time, `--dry-run` prints an estimate from recorded
  history, `--artifacts` and `--criteria` filters exist, and a test holds the manifest to
  `library.json` and the corpus.
- **Why:** Every paid run needs the maintainer's go, and a go is easier to give with a cost on it.
  A stale manifest is a published file that misdescribes what was measured.
- **Evidence:** the manifest's contents (verified 2026-11-27); the dry run's output and the CLI call
  (reported).
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** M. **Release:** unscheduled. **Category:** bench. **Confidence:** verified for the
  manifest; reported for the rest. Token and cost fields depend on what the pinned CLI's JSON output
  offers, which is unchecked.
- **Blocks:** Nothing
- **Depends on:** Nothing for the free parts. Confirming the CLI's cost fields needs one paid cell.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** free parts done 2026-12-18; the
  CLI's cost fields stay open, because confirming them needs one paid cell, which P3's re-measure
  can supply.
  - Every cell writes `<cell>.json.duration.txt`, failed cells included.
  - `--dry-run` prints a time estimate from committed history (`bench/estimate.py`): the duration
    records where they exist, and otherwise the gaps between envelope timestamps in `runs-dispatch-*`
    directories. Estimating each of the sixteen 2026-10-28 dispatches without its own data gave a
    median error of 11% and a total within 2% of the real 1,215 minutes.
  - `--artifacts` and `--criteria` narrow a run. A narrowed run names its filters in its provenance
    and scores into its own `--out-dir`, so it cannot overwrite `bench/results/results.json`.
  - **The manifest half was revised, not done as written.** `measurement-manifest.json` is the
    staging record of p3-2026-07-31, which `bench/corpus/_frozen/README.md` and ADR 0023 cite as left
    unchanged on purpose, so its date, versions and corpus hash describe that run alone. Its one live
    field is `models[]`, which `run_bench.py` reads to choose what to call.
    `bench/tests/test_measurement_manifest.py` holds that field to the model ids of the newest
    run set in `results.json`. Whether each run set should get its own current manifest is the
    maintainer's call.
- **Tracked as:** issue #169 (filed 2026-11-29).

## E97 - A readable gate report for CI

- **Target:** a new `contract/report.py` or a `--report` flag on `contract/validate.py`,
  `docs/how-to/gate-in-ci.md`, `docs/reference/critique-contract.md`
- **Change:** A failing gate prints `valid` and an exit code, so a developer whose build failed
  cannot see which finding failed it. Done: the failing findings (criterion, severity, location,
  evidence, fix) print as plain text, as Markdown for `$GITHUB_STEP_SUMMARY`, and as `::error`
  annotations, and optionally as SARIF. Exit codes do not change.
- **Why:** A gate a consumer cannot read is a gate a consumer turns off.
- **Evidence:** `docs/how-to/gate-in-ci.md` shows the bare output; a repository search found no
  SARIF, step-summary or annotation output (reported).
- **Derives from:** the 2026-11-29 build brainstorm (adoption surface).
- **Size:** M. **Release:** unscheduled. **Category:** contract. **Confidence:** reported.
- **Blocks:** A GitHub Action that wraps the scripted lanes (not filed)
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-12-22 (PR 225), released in v0.4.0
  without the optional SARIF output.
- **Tracked as:** issue #170 (filed 2026-11-29).

## E98 - Build the version-bump script the version manifest promises

- **Target:** a new `scripts/bump-version.mjs` reading `scripts/lib/version-manifest.mjs`,
  `package.json`, `CONTRIBUTING.md`, `scripts/README.md`, `AGENTS.md`
- **Change:** A release edits every version-bearing file by hand. The manifest's header names
  "future version-bump tooling" as a reader, and ADR 0013 lists the script as not yet created.
  Done: `node scripts/bump-version.mjs <version>` rewrites every manifest entry, never touches the
  contract version, and has a tested `--dry-run`, and `check-release-versions.mjs` passes straight
  after it.
- **Why:** The release guard catches a missed file only after the tag is pushed.
- **Evidence:** `scripts/lib/version-manifest.mjs:8-14` and no bump script under `scripts/`
  (verified 2026-11-27); ADR 0013 (reported).
- **Derives from:** the 2026-11-29 build brainstorm (adoption surface).
- **Size:** S to M. **Release:** unscheduled. **Category:** tooling. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30.
  `scripts/bump-version.mjs <X.Y.Z> [--dry-run]` rewrites every entry in
  `scripts/lib/version-manifest.mjs` in place: the top-level `version` of each JSON file, and every
  pin a prose entry's pattern captures. It then reads each entry back. It never touches the contract
  version or a skill version, and a deep comparison fails the run if any other JSON value moved. In
  a scratch worktree, a real bump to 0.3.1 followed by `check-release-versions.mjs v0.3.1` passed.
  That run also showed that `INDEX.md`, which is generated, shows the version, so the tool says to
  run `npm run gen` next. Eleven tests are in `scripts/tests/bump-version.test.mjs`. Three of them
  come from an adversarial review: a misspelled flag such as `--dryrun` is a usage error (it had
  been ignored, which turned a dry run into a live bump), `--root` with no directory is a usage
  error, and a write that fails part way restores the files already written.
- **Tracked as:** issue #171 (filed 2026-11-29).

## E99 - A helper for writing disposition logs

- **Target:** a new `contract/dispose.py` (`init`, `set`, `list`), `docs/how-to/dispositions.md`,
  `QUICKSTART.md`
- **Change:** A disposition log is typed by hand today, including the artifact's 64-character hash
  and each finding id. Done: `init <envelope>` writes the log's header from the envelope, `set
  F-003 accept --note "..."` records one decision, an unknown finding id is an error, and every log
  it writes validates.
- **Why:** E48 (disposition telemetry) needs many real disposition logs, and hand-typed JSON is the
  main cost of writing one. The helper records a person's decision; it does not make one, so it
  keeps to ROADMAP's "Deliberately not doing" boundary.
- **Evidence:** `docs/how-to/dispositions.md`'s manual steps and `QUICKSTART.md:127-175` (reported).
- **Derives from:** the 2026-11-29 build brainstorm (adoption surface).
- **Size:** S to M. **Release:** unscheduled. **Category:** contract. **Confidence:** reported.
- **Blocks:** Nothing; it lowers E48's cost
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #172 (filed 2026-11-29).

## E100 - Run the user-facing CI jobs on Windows and a second Python version

- **Target:** `.github/workflows/ci.yml` (`unit-python`, `smoke`), `.github/workflows/release.yml`,
  `AGENTS.md`'s CI table
- **Change:** Every job runs `ubuntu-latest` on Python 3.12. Done: `unit-python` and `smoke` also run
  on `windows-latest`, and on one more Python version, and `ci-ok` still depends on every job.
- **Why:** The maintainer works on Windows, and E84 (the Windows output crash) shipped past a green
  CI. `smoke` is the job that models a fresh install.
- **Evidence:** every `runs-on` in `.github/workflows/` is `ubuntu-latest` (reported). That a
  Windows leg would have caught E84 is inferred.
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI surface).
- **Size:** M. **Release:** unscheduled. **Category:** ci. **Confidence:** reported; Windows-only
  test failures may need triage, which is why it is M.
- **Blocks:** Nothing
- **Depends on:** Nothing now. It waited on E87 (gate exit codes) and E88 (read-side encoding), so
  the new leg would start green, and both closed on 2026-11-29.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30. `unit-python` and
  `smoke` each run three legs: `ubuntu-latest` and `windows-latest` on Python 3.12, and
  `ubuntu-latest` on Python 3.14, with bash as the shell on every leg. All six legs passed on their
  first CI run, so no Windows-only failure needed triage. `ci-ok` still depends on every job, and
  the required-check count it stands in for grew from fourteen to eighteen. `release.yml` stays on
  one Linux runner, because a release publishes and does not test platforms.
- **Tracked as:** issue #173 (filed 2026-11-29).

## E101 - Guard the claims SECURITY.md and CONTRIBUTING.md make by hand

- **Target:** a new test under `scripts/tests/` or an extension of the `drift` check,
  `CONTRIBUTING.md`
- **Change:** SECURITY.md says shipped code makes no network or subprocess calls, and nothing checks
  it. CONTRIBUTING.md lists seven CI jobs; `ci.yml` has nine, and `smoke` and `build-site` are
  missing. Done: a test fails if code under `skills/` or `contract/` (tests excluded) imports
  `subprocess`, `socket`, `urllib` or `http`, or calls `eval` or `exec`, and CONTRIBUTING's job list
  is checked against `ci.yml` the way AGENTS.md's table already is.
- **Why:** This is the backlog's first structural finding again: one twin is guarded and the other
  is typed by hand, and the stale number lands in the unguarded one.
- **Evidence:** `CONTRIBUTING.md:89` names seven jobs (verified 2026-11-27); the import search found
  no violation today (reported).
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI surface).
- **Size:** S. **Release:** unscheduled. **Category:** ci. **Confidence:** verified for the job list.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30.
  `scripts/tests/test_shipped_code_claims.py` parses every shipped Python file under `skills/` and
  `contract/` with `ast` and fails on a `subprocess` or network import, `eval`, `exec`,
  `__import__`, or an `os` call that starts a process; no violation exists today. A seventh `gen --check` section,
  `scripts/lib/contributing-jobs.mjs`, holds the job names between new `ci-jobs` markers in
  `CONTRIBUTING.md` to `ci.yml`; the list now names all nine jobs. The committed-file test failed
  on the old `CONTRIBUTING.md`.
- **Tracked as:** issue #174 (filed 2026-11-29).

## Intake: the rest of the build brainstorm, 2026-11-29

E102 through E108 are the brainstorm candidates the first filing left out. The maintainer asked the
same day for an issue for every build candidate, and the backlog rule is that an item is recorded
here first, so they enter now. The same Confidence vocabulary applies: **verified**, **reported** or
**inferred**. They are lower value or less certain than E87 to E101, and none is ranked.

## E102 - Measure whether a no-model "template tell" detector scores on the corpus

- **Target:** a new script under `bench/` and the html domain generators in `bench/generator/domains/`
- **Change:** 80 to 94% of the lines in each html corpus artifact are byte-identical to a sibling
  artifact, and the lines that differ hold most of the seeded defects. A detector that reports only
  "what differs from the siblings" may score well without applying any rubric. Done: that detector is
  scored by the real scorer, its recall is published beside the baseline's, and if it is high the
  generator varies its skeletons until it is not.
- **Why:** if the corpus gives its defects away, a skill's recall partly measures diffing, not
  critique.
- **Evidence:** the agent's probes (reported): unique lines carried the defect for 19 of 22
  accessibility, 16 of 21 forms and 6 of 7 usability defects, a loose upper-bound proxy.
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** M. **Release:** unscheduled. **Category:** measurement. **Confidence:** reported; the
  proxy is crude and nobody has shown a model exploits it.
- **Blocks:** E103 (held-out corpus), which should not inherit the same templates
- **Depends on:** Nothing to measure. Regenerating the corpus would need a paid re-measure.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #175 (filed 2026-11-29).

## E103 - A seed-disjoint, held-out corpus for one confirmatory run per release

- **Target:** `bench/generator/rng.py` (one `CORPUS_SEED`), a locked second corpus directory,
  `bench.yml`, `bench/results/README.md`
- **Change:** `critique-accessibility` was calibrated after measuring it on the same corpus that
  publishes its score, and the corpus comes from one seed. Done: a second corpus from a different
  seed, generated, locked and committed, excluded from default grids and from calibration, and run
  once per release as a confirmatory measurement that `results.json` labels separately.
- **Why:** tuning against the artifacts that produce the published number can overstate it.
- **Evidence:** `rng.py:15` and the calibration history in AGENTS.md, ADR 0027 and ADR 0028
  (reported); no held-out split is named anywhere in the bench docs (reported).
- **Derives from:** the 2026-11-29 build brainstorm (bench surface).
- **Size:** L. **Release:** unscheduled. **Category:** measurement. **Confidence:** reported.
- **Blocks:** Nothing
- **Depends on:** E102 first, so the held-out set is not templated the same way. Each confirmatory
  run is paid and needs the maintainer's go.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #176 (filed 2026-11-29).

## E104 - A composite GitHub Action that runs the scripted lanes in CI

- **Target:** a new root `action.yml`, `docs/how-to/gate-in-ci.md`, `examples/recipes/gate-in-ci.md`
- **Change:** gating in CI today takes checkout, setup-python, a pip install and `PYTHONPATH`, and
  the docs leave "how the envelope gets produced" to the reader. Done: one
  `uses: product-on-purpose/critique-skills@<tag>` step with `skill`, `paths` and `threshold`
  inputs runs `checks.py --gate` on each path, with no model call and no token, and a smoke workflow
  proves exit 2 on `examples/accessibility/artifact.html` and exit 0 on a clean file.
- **Why:** the scripted lane is the one path that needs no model and no secret, and it is the path
  the docs never offer.
- **Evidence:** `docs/how-to/gate-in-ci.md:15-22` and `examples/recipes/gate-in-ci.md:40-44`
  (reported); `checks.py --gate` on the accessibility example exits 2 with no model call (reported).
- **Derives from:** the 2026-11-29 build brainstorm (adoption surface).
- **Size:** M. **Release:** unscheduled. **Category:** distribution. **Confidence:** high on the
  mechanics, medium on demand.
- **Blocks:** Nothing
- **Depends on:** E97 (readable gate report), so a failing step says why. E87 is done. A released
  tag to pin.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #177 (filed 2026-11-29).

## E105 - A baseline (ratchet) gate that fails only on new scripted findings

- **Target:** `contract/validate.py` or `skills/_shared/gate.py` (`--baseline <envelope>`), reusing
  `compare()` in `skills/_shared/revision_loop.py`, and `docs/how-to/gate-in-ci.md`
- **Change:** an existing page with one known severity-3 finding can never pass `--threshold 0`, and
  the only workaround is a count threshold, which hides a new defect behind an old one. Done: a
  baseline gate fails only on scripted findings absent from a stored baseline, matched on criterion
  and normalized evidence, with a fixture pair that exits 0 and 2.
- **Why:** it lets a team adopt the gate on a page that is not clean yet.
- **Evidence:** `gate-in-ci.md`'s "Threshold configuration" offers only a count (reported).
- **Derives from:** the 2026-11-29 build brainstorm (adoption surface).
- **Size:** M. **Release:** unscheduled. **Category:** contract. **Confidence:** low to medium; the
  demand is inferred, and how stable scripted evidence stays across edits is untested.
- **Blocks:** Nothing
- **Depends on:** Nothing. Scripted lane only, because judged locations are not stable.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** open.
- **Tracked as:** issue #178 (filed 2026-11-29).

## E106 - A release guard that requires the tag to sit on main

- **Target:** `.github/workflows/release.yml`, a small script under `scripts/` with a test
- **Change:** `release.yml` checks that the tag equals every version manifest and re-runs the suite,
  but nothing checks where the tag points, so a `v*` tag pushed from an unmerged branch would
  publish a release. Done: before publishing, the workflow fails unless the tagged commit is an
  ancestor of `origin/main`, with a test of the script.
- **Why:** a release is the one action here that publishes to every installer.
- **Evidence:** `release.yml:41-115` has no ancestry check (reported). Whether a repository ruleset
  already blocks such a tag was not checked.
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI surface).
- **Size:** S. **Release:** unscheduled. **Category:** ci. **Confidence:** medium.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30.
  `scripts/check-tag-on-main.mjs --tag "${GITHUB_REF_NAME}"` is `release.yml`'s first guard. It
  fails unless the checkout is the pushed tag's commit and that commit is an ancestor of
  `refs/remotes/origin/main`, and the checkout now uses `fetch-depth: 0`. A missing `origin/main`
  fails rather than passes. Twelve tests run against a real temporary repository. Five of them come
  from an adversarial review: a tag named `origin/main` cannot stand in for the branch, the CI
  invocation itself is exercised, and refs starting with `-` are refused. Not covered, and noted in
  AGENTS.md: a writer who means to bypass it, because a tag runs its own commit's `release.yml`.
  Repository rulesets on `v*` tags would cover that, and they are the maintainer's setting.
- **Tracked as:** issue #179 (filed 2026-11-29).

## E107 - Sweep for "until" and "before" version promises that are past due

- **Target:** a new `scripts/check-stale-checkpoints.mjs`, an allowlist, a test
- **Change:** forward-looking promises outlive the release they name, and the backlog's third
  structural finding is that release time never sweeps them. Done: a script scans `ROADMAP.md`, the
  ADRs, the release plans and `docs/explanation/` for "until vX", "before vX" and "not before vX"
  and warns when X is at or below `library.json`'s version, with a reviewed allowlist for the
  historical ones. It starts as a warning, not a gate.
- **Why:** each stale promise found so far was found by re-reading, not by a check.
- **Evidence:** `ROADMAP.md:186` said telemetry "does not begin until v0.3.0" after v0.3.0 shipped
  (verified, and fixed 2026-11-29); ADR 0028:129 and `v0.2.0-shape-options.md:76` (reported).
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI surface).
- **Size:** M. **Release:** unscheduled. **Category:** tooling. **Confidence:** medium; some matches
  are historical and need the allowlist.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30.
  `scripts/check-stale-checkpoints.mjs` scans ROADMAP.md, the ADRs, the release plans and
  `docs/explanation/` for "until", "before" and "not before" followed by `vX.Y(.Z)` or "version
  X.Y", and warns when that version is at or below `library.json`'s. It runs as a warning-only
  section of `node scripts/check.mjs` and as `npm run check:stale`; `--strict` exits 1. Its
  allowlist, `scripts/stale-checkpoints-allowlist.json`, keys on the phrase rather than the line and
  rejects an empty reason. The first run found three matches, all historical text in an ADR and a
  release plan, and each is allowlisted with its reason. ROADMAP.md and `docs/explanation/` had
  none. A phrase wrapped across two lines is missed. Nine tests are in
  `scripts/tests/check-stale-checkpoints.test.mjs`.
- **Tracked as:** issue #180 (filed 2026-11-29).

## E108 - Dependabot for the pinned Actions, pip and npm

- **Target:** a new `.github/dependabot.yml`
- **Change:** SECURITY.md says the pinned Actions are "bumped deliberately", and nothing prompts the
  bump. Done: weekly update pull requests for `github-actions`, pip, and npm at the root and in
  `site/`, unless repository settings already enable it, in which case this item closes as moot.
- **Why:** a pin nobody is reminded to move becomes a pin on a known-vulnerable version.
- **Evidence:** `.github/` holds only `workflows/` (verified 2026-11-27). Repository settings were
  not checked.
- **Derives from:** the 2026-11-29 build brainstorm (contract and CI surface).
- **Size:** S. **Release:** unscheduled. **Category:** ci. **Confidence:** low to medium, for that
  reason.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** unranked (added 2026-11-29). **Status:** done 2026-11-30. Not moot: `gh api
  .../vulnerability-alerts` returned 204 (alerts on), but no `.github/dependabot.yml` existed and
  Dependabot security updates are disabled, so no update PR was ever opened.
  `.github/dependabot.yml` now opens one grouped weekly PR each for `github-actions`, pip, npm at
  the root and npm in `site/`, at most two open per entry. `TOOLKIT_REF` is a checkout `ref:` input
  Dependabot cannot read, so it stays a manual bump. Turning on security updates is a repository
  setting left to the maintainer. SECURITY.md says all of this.
- **Tracked as:** issue #181 (filed 2026-11-29).

## E109 - Find out why critique-argument's Haiku consistency fell from 0.343 to 0.201

- **Target:** `bench/results/runs-dispatch-50595255958/` and the earlier `critique-argument` haiku
  directories; possibly `skills/critique-argument/`
- **Change:** `critique-argument` on haiku read 0.343 overall-lane consistency in `bench-2026-10-28`
  and 0.201 in `bench-2026-12-19`, the lowest figure this library has measured. Done: a per-artifact
  and per-criterion breakdown of both run sets says where the agreement was lost, and a written
  finding says whether the skill, the model, or chance explains it, with what it would take to fix.
- **Why:** argument is a stretch skill, so the reading blocks no release under the 2026-11-03
  ruling, but it now sits 0.122 below the Haiku floor, nine times the margin that ruling was made
  at. A user on Haiku gets a materially different critique from one run to the next.
- **Evidence:** the output bound suppressed no `critique-argument` finding in any envelope of either
  run set, so E80 cannot have caused the drop. Argument's corpus did not change between them. Its
  recall bands overlap between the two run sets, and consistency has no band (ADR 0031). Its version
  moved twice in between: 0.1.2 (E82, carried under ADR 0044) and 0.1.3 (E80, which also added
  `metadata.chain` to `SKILL.md`). Recorded in ADR 0038's amendment of 2026-12-20.
- **Derives from:** ADR 0038 (per-tier consistency floors), amended 2026-12-20, on the maintainer's
  ruling of that date.
- **Size:** S for the free breakdown; M if it leads to a skill change, which needs a version move
  and a paid re-measure. **Release:** unscheduled. **Category:** measurement. **Confidence:** medium;
  the figures were read, the cause was not.
- **Blocks:** Nothing
- **Depends on:** Nothing. The breakdown is free; any re-measure needs the maintainer's go.
- **Rank at intake:** unranked (added 2026-12-20). **Status:** closed 2026-12-21 with the finding
  below. It called no model and changed no figure. E110 and E111 carry the two fixes it points to.

**Finding (2026-12-21): nothing shows that the skill or the model got worse. The fall is within reach
of chance, and a five-run reading of this cell is too noisy to say more.**

*What did not change.* Between the two runs, the critic prompt, `references/`, the three argument
documents and the scripted lane's output on them were identical. `SKILL.md` differs by two metadata
lines. Both runs used the same dated Haiku snapshot and the same CLI version. Two things the model can
touch did change: the contract schema, which moved to 1.1.0, and the merge script it runs. Nothing
points to either as a cause, and the breakdown cannot rule them out. The baseline prompt's
Haiku consistency on the same documents held steady (0.600, 0.625, 0.654 across three run sets).

*Where the agreement was lost.* All of it is in the judged lane. The three artifacts contribute 0.061
(`argument-001`), 0.032 (`argument-002`) and 0.048 (`argument-003`) of the 0.141 fall. The runs still
name nearly the same criteria: agreement on criteria alone went from 0.521 to 0.492. They agree less
on the place: when two runs report the same judged criterion, the scorer matched their locations in
36 of 58 pairs in October and 22 of 50 in December.

*Why chance is the best explanation (medium confidence).* Reassigning the ten runs at random between
the two dates gives a gap this large 5.3% of the time. That understates chance, because this cell was
looked at for being the lowest of 14, and the lowest of 14 cells reaches that level about half the
time with nothing going on. The clean document moves the figure by itself: two runs that both find
nothing score 1.0, and October had two such runs where December had one. A third reading, PR 122's
unmerged run of 2026-11-03, read 0.367 with a small critic edit and a different `TOULMIN.md`. Drawing
five runs per document from all four readings gives anything from 0.209 to 0.461 in 95% of draws, and
0.201 or lower in 1.6%. So 0.201 is an unusually low reading, not an impossible one.

*What does hold the cell down in every reading.* Haiku writes locations in mixed forms: a section
title, one line, a line range, or a phrase the scorer cannot read. Across this cell's five run sets,
one of them superseded and one unmerged, a line range never matched a section title (0 of 32 pairs), and an unreadable location never matched
anything (0 of 44). Part of that is a scorer defect, E110. The rest is the skill never naming one form
to use, E111. Neither explains the December fall: PR 122's run had as many such locations as
December's (19% against 18%) and read 0.367.

*What it would take to know more.* More runs of this one cell. Ten runs per document would narrow the
95% range to about 0.255 to 0.392. That is a paid run and needs the maintainer's go.

## E110 - The markdown location scorer says two identical line ranges disagree

- **Target:** `bench/metrics/resolve_markdown.py` (`self_match`, `_LINE_RANGE`) and its tests
- **Change:** A location such as `lines 23-27` covers several paragraphs, so it resolves to a set of
  paragraphs with no single paragraph and no section. `self_match` needs one side to name a single
  paragraph, or both to name a section, so that location does not match itself, a second range over the same lines, or the
  section that holds it. Separately, `line 23-28` (singular, with a range) is read as line 23 alone,
  which is unresolvable when line 23 is a heading. Done: a location always matches itself, a range
  matches an overlapping range and the section that contains all of it, `line N-M` parses as a range,
  tests cover each case, every committed envelope is rescored offline, and the change in each figure
  is stated.
- **Why:** `bench/README.md` lists `lines <n>-<m>` as a supported anchor and says two runs that name
  the same place differently score as agreeing. The scorer does the opposite, so consistency reads
  low wherever a model cites ranges.
- **Evidence:** measured 2026-12-21 on the committed envelopes, with the committed scorer first
  reproducing every `bench-2026-12-19` cell. With the fix, `critique-argument` on haiku reads 0.270
  instead of 0.201 (and 0.388 instead of 0.343 at `bench-2026-10-28`), `critique-clarity` on haiku
  reads 0.324 instead of 0.323, and no other `bench-2026-12-19` cell moves. Argument would still sit
  0.055 below the Haiku floor. The effect on recall and precision was not measured.
- **Derives from:** E109's breakdown.
- **Size:** S. **Release:** unscheduled. **Category:** measurement. **Confidence:** verified.
- **Blocks:** E111
- **Depends on:** The same ruling as E92, because it moves published figures with no new model run.
  Do it in the same rescore as E92 and E93.
- **Rank at intake:** unranked (added 2026-12-21). **Status:** open.

## E111 - Tell the critic one form to write a location in

- **Target:** `agents/critique-critic.md` step 5, or each skill's `SKILL.md`
- **Change:** Nothing the critic reads names a form for a judged finding's `location`, so Haiku mixes
  section titles, line numbers, line ranges and loose phrases within one run set. Done: the critic
  asks for one form per artifact type (for prose, the section title plus a paragraph number), the
  skills are re-measured, and same-criterion place agreement and consistency are reported before and
  after.
- **Why:** A user who runs the same critique twice should be able to line the findings up. On
  `critique-argument` with Haiku, two runs that report the same judged criterion agreed on the place
  in only 22 of 50 pairs in `bench-2026-12-19`.
- **Evidence:** E109's breakdown. PR 122 tried a related edit, prose locations instead of objects, and
  was closed unmerged because the bench could not show it helping. This differs: it fixes the form,
  and place agreement measures it directly.
- **Derives from:** E109's breakdown.
- **Size:** M, plus a paid re-measure. **Release:** unscheduled. **Category:** skills.
  **Confidence:** medium. The mixed forms are measured; that an instruction fixes them is not.
- **Blocks:** Nothing
- **Depends on:** E110, so the scorer can see the improvement, and the maintainer's go for the paid
  run, because the critic file is every skill's measured prompt.
- **Rank at intake:** unranked (added 2026-12-21). **Status:** open.

## E112 - Fix the false alarms the HTML checks raise on ordinary pages

- **Target:** `skills/critique-accessibility/scripts/checks.py`, `skills/critique-usability/scripts/checks.py`
  and, for hidden fields, `skills/critique-forms/scripts/checks.py`
- **Change:** Done: none of these is reported, each with a test that fails before the fix: a submit,
  button or reset input named by its `value`; an `<svg role="img">` with a `<title>` child; a visible
  label that differs from the accessible name only by an ellipsis; a field hidden by the `hidden`
  attribute or a `hidden` class; a layout table with no header cells.
- **Why:** These are among the commonest patterns on the web, so a first run on a real page shows a
  user wrong findings first.
- **Evidence:** The first four patterns were reproduced with minimal pages on 2026-12-22; the
  `hidden` attribute itself was already honoured by `critique-accessibility`. A reviewer judged 24 of
  57 accessibility findings on real pages wrong, most of them from these patterns (one agent's
  judgement).
- **Derives from:** the 2026-12-22 value review.
- **Size:** S. **Release:** unscheduled. **Category:** skills. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing. If scripted output on the corpus is unchanged, the versions move with
  carried figures (ADR 0044).
- **Rank at intake:** 1 (added 2026-12-22). **Status:** done 2026-12-27 (PR 235), released in v0.4.2 as
  `critique-accessibility` 0.2.3 and `critique-usability` 0.1.3 with carried figures. `critique-forms`
  needed no change: it already skipped a field hidden by its own attribute or class.
- **Left open:** the rubric rows still state the wider test. E126 (rubric rows and the HTML checks)
  tracks that.

## E113 - Make the clarity gate one that good writing can pass

- **Target:** `skills/critique-clarity/scripts/checks.py` (`_check_lists`, `_check_paragraph`, and the
  transitions check) and the skill's severity anchors
- **Change:** `PLAIN-LISTS`, `PLAIN-PARAGRAPH` and `PLAIN-TRANSITIONS` report at severity 3 on most
  paragraphs of ordinary prose. Done: a threshold for each, set from E114's hand-judged documents, and
  severity 2 unless the evidence supports more. Commas inside code spans, brackets and numbers do not
  count as list items.
- **Why:** A gate that every document fails is turned off.
- **Evidence:** The scripted gate failed 10 of 10 of this repository's own documents on 2026-12-22, and
  27 of 27 real documents in the reviewer's set.
- **Derives from:** the 2026-12-22 value review.
- **Size:** M, plus a paid re-measure, because clarity's output on the corpus will change.
  **Release:** unscheduled. **Category:** skills. **Confidence:** high on the problem, medium on the
  thresholds.
- **Blocks:** Nothing
- **Depends on:** E114, and the maintainer's go for the paid run.
- **Rank at intake:** 3 (added 2026-12-22). **Status:** open.

## E114 - Measure the scripted checks on real documents, judged by hand

- **Target:** a new folder under `bench/`, `bench/README.md`, `bench/results/README.md`
- **Change:** Done: about 25 real pages and documents, each with a licence that allows republishing,
  with every scripted finding judged as worth fixing, trivial or wrong; a published wrong-finding rate per
  skill; and a test that fails when a change adds a finding nobody has judged.
- **Why:** The corpus is generated by the same project that writes the checks, so it cannot show how
  often a check is wrong on a page nobody planned. On the corpus's clean documents
  the scripted checks raise nothing (`bench-2026-12-19`), and on real ones they often do.
- **Evidence:** A reviewer judged 226 scripted findings on real input: 51 worth fixing, 69 trivial, 106
  wrong. The em dash crash, fixed in v0.4.0, had never appeared because no corpus document has one.
- **Derives from:** the 2026-12-22 value review. Overlaps E94 (clean-artifact false positives), which
  stays about the seeded corpus.
- **Size:** M. No model cost. **Release:** unscheduled. **Category:** bench. **Confidence:** high.
- **Blocks:** E113
- **Depends on:** Nothing to start. The maintainer checks a sample of the judgements before a rate is
  published.
- **Rank at intake:** 2 (added 2026-12-22). **Status:** open.

## E115 - Show which findings two or more runs agree on

- **Target:** a new script in `skills/_shared/` that reads two or more envelopes for one artifact, and a
  how-to page
- **Change:** Done: given envelopes from separate runs on the same file, it lists what they agree on
  first and what only one reported second, with the count beside each. The contract does not change,
  and nothing is dropped silently.
- **Why:** The model's findings vary from run to run, and the ones that recur are right more often. A
  reader with ten minutes should start with those.
- **Evidence:** Computed from the 30 documents of `bench-2026-12-19`, judged lane. Haiku: precision 0.28
  for one run and 0.50 for findings in both of two, with true findings per document falling from 0.75
  to 0.55. Sonnet: 0.23 to 0.32, falling from 0.96 to 0.87. Three runs keeping what two or more report
  gives 0.45 on Haiku with no loss (0.78). An unplanted true finding counts as wrong here.
- **Derives from:** the 2026-12-22 value review.
- **Size:** M. **Release:** unscheduled. **Category:** skills. **Confidence:** medium. The effect is
  measured on seeded documents, and it multiplies the user's model calls.
- **Blocks:** Nothing
- **Depends on:** Nothing. Matching places across runs is weak until E111 (one location form).
- **Rank at intake:** 7 (added 2026-12-22). **Status:** open.

## E116 - Remove the dead ends from a new user's first hour

- **Target:** `README.md`, `QUICKSTART.md`, `docs/how-to/gate-in-ci.md`, `skills/_shared/runner.py`
- **Change:** Done: `QUICKSTART.md` says `jsonschema` is needed from the first scripted check, not only
  to validate; `README.md` shows one sample finding; the refusal of a file outside the current folder
  says how to allow it; the docs say how a plugin user runs the validator; `gate-in-ci.md` says how the
  envelope gets produced; and one page answers what is sent to a model, what a run costs in time, and
  which skill fits which file.
- **Why:** Each is a place where someone following the instructions stops.
- **Evidence:** The first and fourth were reproduced on 2026-12-22; a plugin user who runs `python -m
  contract.validate` from their own folder gets `ModuleNotFoundError`. The rest are from the
  first-hour review.
- **Derives from:** the 2026-12-22 value review.
- **Size:** S. **Release:** unscheduled. **Category:** docs. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** 5 (added 2026-12-22). **Status:** done 2026-12-27 (PR 236), released in v0.4.2. It also corrected the sample
  result in `QUICKSTART.md` and removed the README's `npx skills add` command, and it filed E127 (a
  skill folder installed alone) and E128 (out-of-date sample envelopes).

## E117 - Accept a file whose name contains an em dash or en dash

- **Target:** `contract/critique-contract.schema.json` (`run.artifact`), `contract/validate.py` rule 9,
  `skills/_shared/runner.py`
- **Change:** The contract bans both characters everywhere, `run.artifact` included, so a file named with
  one gets an internal error. Rewriting the path would make it wrong. Done: either the ban no longer
  covers paths, which relaxes a constraint and so is a minor contract version, or the skill refuses the
  file with a clear usage error.
- **Why:** The same dead end as the dash defect fixed in v0.4.0, for a rarer cause.
- **Evidence:** Reproduced on 2026-12-22 with `critique-clarity`.
- **Derives from:** the dash fix in v0.4.0 (PR 226).
- **Size:** S. **Release:** unscheduled. **Category:** contract. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing for the usage error. The relaxed ban belongs with E89's contract 1.2.0 (Gate G4).
- **Rank at intake:** 18 (added 2026-12-22). **Status:** open.

## E118 - Group repeats of one problem, and rank by effect rather than by name

- **Target:** `skills/_shared/envelope.py` (`_rank_key`, `rank_and_bound`)
- **Change:** Below severity 3, ties break alphabetically by criterion, so the same criteria always win
  the few places. Repeats of one problem each take a place of their own. Done: repeats become one
  finding that lists its places in `instances`, and ties break on how much of the artifact is affected.
- **Why:** Five places should go to the five most useful findings.
- **Evidence:** `_rank_key` sorts on severity, criterion and location. A reviewer counted 10
  near-identical findings on one real page and 8 on another.
- **Derives from:** the 2026-12-22 value review. Related: E65 (instances) and ADR 0043 (lane slots).
- **Size:** M, plus a paid re-measure. **Release:** unscheduled. **Category:** skills.
  **Confidence:** medium.
- **Blocks:** Nothing
- **Depends on:** The maintainer's go for the paid run. Best shared with E113's.
- **Rank at intake:** 16 (added 2026-12-22). **Status:** open.

## E119 - Introduce the library from its larger siblings

- **Target:** the `pm-skills` and `thinking-framework-skills` repositories, and this repository's GitHub
  description
- **Change:** Done: `pm-skills` names `critique-skills` where a user has just produced a document, for
  example after its PRD skill, with the one command that critiques it; and this repository's GitHub
  description says seven skills, not six.
- **Why:** The people most likely to want a second look at a PRD already use `pm-skills`.
- **Evidence:** 887 stars and 113 forks against 3 and 1, read on 2026-12-22. The worked example already
  exists: `examples/recipes/cross-library-composition.md`.
- **Derives from:** the 2026-12-22 value review.
- **Size:** S. **Release:** unscheduled. **Category:** distribution. **Confidence:** medium; stars are
  not users.
- **Blocks:** Nothing
- **Depends on:** The maintainer's yes, because it changes other public repositories. Best after E112.
- **Rank at intake:** 9 (added 2026-12-22). **Status:** open.

## E120 - Turn accepted findings into a checklist or issues

- **Target:** `skills/_shared/revision_loop.py` or a small script beside it
- **Change:** Done: from an envelope and its disposition log, print the accepted findings as a Markdown
  checklist, and print, without running, one `gh issue create` command for each. Opening an issue stays
  the user's act.
- **Why:** Today a critique ends as JSON, and the user has to carry it to where work is tracked.
- **Evidence:** The revision brief is the only output after dispositions (first-hour review).
- **Derives from:** the 2026-12-22 value review.
- **Size:** S. **Release:** unscheduled. **Category:** workflow. **Confidence:** medium; demand is
  inferred.
- **Blocks:** Nothing
- **Depends on:** Nothing. Easier to use after E99 (disposition-log helper).
- **Rank at intake:** 11 (added 2026-12-22). **Status:** open.

## E121 - Remember a rejected finding while its evidence is unchanged

- **Target:** `skills/_shared/revision_loop.py`, `docs/how-to/dispositions.md`
- **Change:** Done: a re-critique given an earlier disposition log marks a finding as rejected before,
  with the recorded reason, when its criterion and quoted evidence are unchanged. It is marked and
  moved last, never hidden, and severity 3 and 4 still count in the gate.
- **Why:** Rejecting the same finding on every run teaches people to stop running it.
- **Evidence:** No path reads an earlier disposition log into a new critique, except the revision loop's
  own comparison (first-hour review).
- **Derives from:** the 2026-12-22 value review. Overlaps E105 (baseline gate) in matching findings.
- **Size:** M. **Release:** unscheduled. **Category:** workflow. **Confidence:** medium.
- **Blocks:** Nothing
- **Depends on:** E99, so that logs exist to read.
- **Rank at intake:** 13 (added 2026-12-22). **Status:** open.

## E122 - State what a critique did not check

- **Target:** the run envelope's `summary`, each `SKILL.md`, `docs/reference/critique-contract.md`
- **Change:** Done: each envelope names the criteria the skill assessed and those it did not, and for
  accessibility the WCAG criteria it does not cover, so a clean result cannot read as compliance.
- **Why:** Zero findings from a check that covers 27 of 55 criteria is easy to misread.
- **Evidence:** No contract field records coverage.
- **Derives from:** the 2026-12-22 value review. Extends E89, which covers input a lane never assessed.
- **Size:** M. **Release:** unscheduled. **Category:** contract. **Confidence:** medium.
- **Blocks:** Nothing
- **Depends on:** E89's contract 1.2.0 (Gate G4), to share one contract version.
- **Rank at intake:** unranked (added 2026-12-22). **Status:** open.

## E123 - Judge the findings the benchmark counts as wrong

- **Target:** a new note under `bench/results/`, from committed envelopes
- **Change:** Precision counts every finding that matches no planted defect as wrong, though some are
  real problems. Done: about 150 such findings, half from the skills and half from the baseline, are
  judged by a person who cannot see which is which, and a corrected precision is reported beside the
  published one.
- **Why:** Precision is the skills' main claimed advantage over a plain prompt, and part of it may come
  from how it is counted.
- **Evidence:** `bench-2026-12-19`, judged lane: precision is 0.28 on Haiku and 0.23 on Sonnet for one
  run, and nobody has looked at what the rest are.
- **Derives from:** the 2026-12-22 value review. Folds in part of E51 (a retirement path for the
  precision limitation).
- **Size:** S to prepare, then about two hours of a person's time. No model cost. **Release:**
  unscheduled. **Category:** bench. **Confidence:** high that it informs, unknown which way it goes.
- **Blocks:** Nothing
- **Depends on:** Nothing. The judging needs the maintainer, or someone the maintainer names.
- **Rank at intake:** 14 (added 2026-12-22). **Status:** open.

## E124 - Keep the HTML checks quick, and working, on large or deep pages

- **Target:** `skills/critique-accessibility/scripts/checks.py` (rule matching),
  `skills/critique-forms/scripts/checks.py` (`_purpose`), and the shared HTML handling
- **Change:** Done: style rules are indexed by tag, id and class; `_purpose` is cached; a page nested too
  deeply gives a usage error that names the cause; and a time limit is tested, as E90 did for clarity.
  Output on the corpus does not change by a byte.
- **Why:** A page from a site generator can carry thousands of rules.
- **Evidence:** Reproduced on 2026-12-22: `critique-accessibility` took 4 seconds at 1,000 rules and 500
  elements and 57 at 4,000 and 2,000, and `div` elements nested 1,500 deep end accessibility, forms
  and usability with `RecursionError` and exit 3. Reported: over 120 seconds at 25,000 and 10,000.
- **Derives from:** the 2026-12-22 value review. Follows E90 (large-input speed).
- **Size:** S. **Release:** unscheduled. **Category:** skills. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** 18 (added 2026-12-22). **Status:** open.

## E125 - Make a re-measure cheaper by reusing what did not change

- **Target:** `bench/run_bench.py`, `bench/README.md`, ADR 0044
- **Change:** Done: a documented rule, with a check that enforces it, for when a full run may reuse the
  committed baseline cells: same corpus bytes, model pins and command-line version. Also a small,
  separately labelled run for a change that affects one criterion.
- **Why:** The cost of a re-measure is why skill fixes wait and get bundled.
- **Evidence:** Reported from a dry run: one skill is 60 cells and about 4 hours 50 minutes, and without
  baseline cells 30 cells and about 3 hours 45 minutes. `--no-baseline` already exists.
- **Derives from:** the 2026-12-22 value review.
- **Size:** S. **Release:** unscheduled. **Category:** bench. **Confidence:** medium.
- **Blocks:** Nothing
- **Depends on:** Nothing. The rule itself is the maintainer's to accept, because it governs published
  figures.
- **Rank at intake:** 18 (added 2026-12-22). **Status:** open.

## E126 - Bring the rubric rows into line with what the HTML checks now skip

- **Target:** `skills/critique-accessibility/references/WCAG.md` (rows 1.1.1, 1.3.1, 2.5.3 and 3.3.2) and
  `skills/critique-usability/references/NNG-HEURISTICS.md` (row NNG-H6-LABELED)
- **Change:** Done: each row's Operational test states the exceptions its script applies, and the notes on the
  difference in each `scripts/checks.py` are gone.
- **Why:** E112 (false alarms in the HTML checks) fixed the scripts and left the rows alone, so the model
  is still told to flag the patterns the scripts now skip.
- **Evidence:** The docstring of `skills/critique-accessibility/scripts/checks.py` lists each difference.
  How often the model raises one of these patterns has not been measured.
- **Derives from:** E112, built 2026-12-27.
- **Size:** S, plus a paid re-measure, because the rows are part of what the model is given and changing
  them breaks ADR 0044's condition 2. **Release:** unscheduled. **Category:** skills.
  **Confidence:** high on the difference, unknown on its effect.
- **Blocks:** Nothing
- **Depends on:** The next measured version move of each skill. It is not worth a paid run of its own.
- **Rank at intake:** 18 (added 2026-12-27). **Status:** open.

## E127 - Make a skill work when its folder is installed alone

- **Target:** `skills/critique-*/scripts/checks.py` and `merge.py` (`_find_repo_root`), `skills/_shared/`,
  `contract/`, `README.md`
- **Change:** Done: a skill folder copied without the rest of the repository runs its checks and assembles
  an envelope; or, if that costs too much, it stops with one line that says to install the whole plugin.
- **Why:** Tools that install one skill folder at a time, such as `npx skills add`, are how people who use
  agents other than Claude Code get skills. The README offered that command until 2026-12-27.
- **Evidence:** Reproduced on 2026-12-27: `skills/critique-clarity` copied alone ends `checks.py` with a
  `RuntimeError` traceback, because no `library.json` is above it. The tool's own source copies the
  skill's folder and nothing beside it. The tool itself was not run.
- **Derives from:** E116 (first-run fixes).
- **Size:** S for the message, M for a folder that works alone. **Release:** unscheduled.
  **Category:** skills. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free. Related to E91 (one copy of the shared code), which pulls the other way.
- **Rank at intake:** 5 (added 2026-12-27). **Status:** open.

## E128 - Refresh the sample envelopes that expect output the scripts no longer give

- **Target:** `skills/critique-accessibility/examples/golden-01.json`,
  `skills/critique-clarity/examples/golden-01.json` and `golden-05.json`,
  `skills/critique-forms/examples/golden-01.json` and `golden-03.json`
- **Change:** Done: each of these matches what its skill's script prints, and a test compares every
  script-only sample with a real run.
- **Why:** E80 (separate slots for each lane) lists at most three scripted findings below severity 3.
  These five samples still list more, and `QUICKSTART.md` promised a new user one of them.
- **Evidence:** Reproduced on 2026-12-27 by running each script on its sample: five of the 18
  script-only samples differ.
- **Derives from:** E116 (first-run fixes).
- **Size:** S. **Release:** unscheduled. **Category:** skills. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free.
- **Rank at intake:** 18 (added 2026-12-27). **Status:** done 2026-12-31. `scripts/tests/test_golden_samples_match_scripts.py`
  compares all 18 script-only samples with a real run.

## E129 - Make the first use short, plain and free of JSON

- **Target:** `README.md`, `QUICKSTART.md`, `docs/tutorials/`, `docs/how-to/dispositions.md`,
  `site/src/content/docs/index.mdx`
- **Change:** Done: a new user installs, runs one critique, reads a plain result and has the findings
  they chose fixed, without meeting JSON, a hash or `PYTHONPATH`. The eight small errors the plan lists
  are corrected.
- **Why:** The pages say how to start a critique, then hand the reader a data record and ask them to
  write another by hand.
- **Evidence:** The reader test of 2026-12-29, with its limits, in [the first-use and examples plan](../release-plans/_unassigned/E129_first-use-and-examples/plan.md).
- **Derives from:** the maintainer's request of 2026-12-29.
- **Size:** M. **Release:** unscheduled. **Category:** docs. **Confidence:** high for the defects,
  medium for the effect on readers.
- **Blocks:** Nothing
- **Depends on:** Nothing. D1 to D5 were ruled on the maintainer's delegation on 2026-12-31. The pages are
  rewritten. Still to do: the glossary, the reader test, and one person who is new to the plugin.
- **Rank at intake:** 1 (added 2026-12-29, chosen by the maintainer for the next session). **Status:** open.

## E130 - Build a library of examples that show input, prompt, result and what changed

- **Target:** `examples/`, `scripts/tests/test_worked_examples.py`
- **Change:** Done: each skill's example answers those four questions on its first screen, works from an
  installed plugin, and has a corrected document beside it. The library also has a clean result, one
  form seen by three skills, and a realistic memo.
- **Why:** The examples are thorough and slow. A reader deciding whether to install cannot see the
  plugin at work.
- **Evidence:** Part 2 of [the first-use and examples plan](../release-plans/_unassigned/E129_first-use-and-examples/plan.md).
- **Derives from:** the maintainer's request of 2026-12-29. It extends E83 (best-in-class examples),
  which keeps the live flagship runs.
- **Size:** L. **Release:** unscheduled. **Category:** docs. **Confidence:** high.
- **Blocks:** Nothing
- **Depends on:** A yes for its model runs, which D5 in the plan leaves for later. D4 was ruled on
  the maintainer's delegation on 2026-12-31. Steps 1 to 4 are done,
  and a live run has confirmed each prompt. Steps 5 to 8 remain. Do E128 (stale sample envelopes) with it.
- **Rank at intake:** 2 (added 2026-12-29, chosen by the maintainer for the next session). **Status:** open.

## E131 - Have a skill print a readable summary beside its envelope

- **Target:** the seven `skills/critique-*/SKILL.md` files, `agents/critique-critic.md`
- **Change:** Done: a person who runs a skill sees a short table of findings without asking for one, and a
  program that reads the envelope still gets exactly what it gets today.
- **Why:** The skills are told to return an envelope. A new user therefore depends on a second prompt to get
  something they can read.
- **Evidence:** In ten recorded first runs, nine replies were readable without the JSON, and one was not
  ([the six later runs](../release-plans/_unassigned/E129_first-use-and-examples/example-prompt-runs.md)). Decision D3 in [the first-use and examples plan](../release-plans/_unassigned/E129_first-use-and-examples/plan.md),
  ruled "not yet" on the maintainer's delegation on 2026-12-31.
- **Derives from:** E129 (a plain first use).
- **Size:** M. **Release:** unscheduled. **Category:** skills. **Confidence:** medium.
- **Blocks:** Nothing
- **Depends on:** A ruling on measurement, because it changes what the model is told
  ([ADR 0044](../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)).
- **Rank at intake:** 6 (added 2026-12-31). **Status:** open.

## E132 - Recognise more ways of saying why a form needs a phone number

- **Target:** `REASON_MARKERS` in `skills/critique-forms/scripts/checks.py`
- **Change:** Done: `FORMS-PHONE-REASON` does not fire on a field whose hint gives a reason in ordinary words.
- **Why:** The check looks for a fixed list of phrases, such as "we will" and "only use". A reason in other words
  is reported as missing, at severity 3, which fails the gate.
- **Evidence:** Reproduced on 2026-12-31 while writing `examples/forms/fixed.html`. The hint "We use this number
  only to confirm a shipment." was flagged. "We will use this number only to confirm your shipment." was not.
- **Derives from:** E130 (the library of examples).
- **Size:** S. **Release:** unscheduled. **Category:** skills. **Confidence:** verified.
- **Blocks:** Nothing
- **Depends on:** Nothing. Free. It moves a skill version, under
  [ADR 0044](../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md).
- **Rank at intake:** 12 (added 2026-12-31). **Status:** open.
