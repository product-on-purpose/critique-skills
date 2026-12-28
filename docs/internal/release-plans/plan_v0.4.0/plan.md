---
title: "v0.4.0 execution plan: ship the Windows fixes, correct the skills, re-measure once, then adoption tools"
type: release-plan
created: 2026-11-29
status: in progress (P1 done and v0.3.1 cut 2026-11-30; E82, E85 and E86 shipped to main 2026-12-18 under ADR 0044; v0.3.2 cut 2026-12-18; E80 re-measured and merged 2026-12-20; v0.3.3 cut 2026-12-21; v0.4.0 cut 2026-12-22 with E97; v0.4.1 cut 2026-12-25, dropping the tier and clearing the docs site's advisories; v0.4.2 cut 2026-12-27 with E112 and E116; E99 still to come)
base: main at 470409f
owner: the maintainer (rulings, paid runs, releases); an agent session (everything else)
---

# v0.4.0 execution plan

This plan orders every open build in the backlog into work packages that an agent session can execute
in sequence, with the maintainer's decisions placed exactly where the work needs them. It replaces
no backlog entry. Each entry in `docs/internal/backlog/` stays the source of truth for its item, and
each has a GitHub issue.

**The shape of v0.4.0.** v0.4.0 delivers four things:

- The Windows fixes already on `main` reach marketplace users: E84 (output encoding), E87 (gate exit
  codes) and E88 (read-side encoding).
- Four skill defects are fixed and measured once, in one shared paid re-measure: E80, E82, E85 and
  E86.
- Cheap guards and tools go in, so the next release is less manual.
- The first adoption tools ship: a readable gate report and a disposition helper.

Nothing in it adds a new skill. New components wait on why-gate rulings (Gate G7).

## Progress (2026-12-22)

**v0.4.0 is released with E97 (readable gate report).** Two rounds of adversarial review came before it. The
release also carries a fix found that day: an em dash or en dash in a flagged sentence stopped a critique.
SARIF output was left out of E97 and can be its own item if a consumer asks for it. E99
(disposition-log helper) moved to the next release, so v0.4.0 meets this plan's definition of done
except for that half of its adoption-tools line. E104 (GitHub Action) no longer waits on anything.

## Progress (2026-12-21)

All four P2 skill fixes have reached marketplace users, in two patch releases instead of one v0.4.0.

- **v0.3.2 (2026-12-18)** carried E82, E85 and E86.
  [PR 217](https://github.com/product-on-purpose/critique-skills/pull/217).
- **v0.3.3 (2026-12-21)** carried E80 with every skill re-measured, and the marketplace pins it.
  [PR 222](https://github.com/product-on-purpose/critique-skills/pull/222).
- **E109 (argument's Haiku consistency) is closed.** It found no change in the skill or the model that
  explains the 0.201 reading. It filed E110 (a markdown scorer defect, waiting on Gate G5) and E111
  (one form for a judged location, which needs a paid run).
- **What is left for v0.4.0 is E97 (readable gate report) and E99 (disposition-log helper).** Neither
  needs a gate. P4's release steps then apply again, for v0.4.0 itself.

## Progress (2026-12-18, later)

Three of the four P2 fixes are on `main`, and no release carries them yet. Main is at `5b631a4`, the
merge of PR 195.

- **Gate G2 was ruled E, which superseded G1.** [ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md) lets a version carry its predecessor's
  measured figures when the scripted output on the measured documents, what the model is given, and
  the shared scoring pipeline are all unchanged. The mechanism is
  [PR 215](https://github.com/product-on-purpose/critique-skills/pull/215).
- **Shipped with carried figures:** E85 as `critique-accessibility` 0.2.1
  ([PR 150](https://github.com/product-on-purpose/critique-skills/pull/150)), E82 as
  `critique-clarity` and `critique-argument` 0.1.2
  ([PR 199](https://github.com/product-on-purpose/critique-skills/pull/199)), and E86 as
  `critique-microcopy` 0.1.2 by a recorded exception, because its new `SKILL.md` paragraph is read by
  the model ([PR 195](https://github.com/product-on-purpose/critique-skills/pull/195)).
- **Done 2026-12-20: E80 is measured and merged.** The paid re-measure ran as run set
  `bench-2026-12-19`, 14 dispatches from 2026-12-19 to 2026-12-20, and every skill's version moved
  with it. The maintainer ruled to merge it as measured and to apply ADR 0038's floor rule:
  0.409 on Sonnet and 0.323 on Haiku. `critique-argument` reads 0.201 on Haiku, and E109
  investigates it. [PR 194](https://github.com/product-on-purpose/critique-skills/pull/194).
- **E91 is no longer blocked by held branches.** E82, E85 and E86 are merged, so E91 (shared lane
  code) can start. Its order against E80 is still to decide, because E80 also edits shared code.
- **Done 2026-12-19:** the cross-library PRD recipe was re-run after E82, on the maintainer's go.
  It shows 15 findings instead of 29, and none quotes a table.

## Progress (2026-12-18)

Every P2 skill fix is now built. E85 waits on Gate G1, and the other three wait on P3. Main is at
`4ab3b89`, the merge of PR 210.

- **v0.3.1 is released.** Gate G3 was ruled A, and v0.3.1 was cut on 2026-11-30
  ([PR 203](https://github.com/product-on-purpose/critique-skills/pull/203)), carrying E84, E87, E88
  and the P1 guards to marketplace users. The marketplace pins it, and the README says so
  ([PR 205](https://github.com/product-on-purpose/critique-skills/pull/205)). P4 is done for v0.3.1.
  v0.4.0 is the next release.
- **E80's corpus question is answered.** On 2026-12-14 the maintainer ruled to re-plan the corpus,
  to keep three scripted slots in a standalone scripted run, and to add two new clarity artifacts
  rather than drop a plant. [PR 210](https://github.com/product-on-purpose/critique-skills/pull/210)
  moved seven plants so every one fits the three slots. The corpus grows from 28 to 30 scored
  artifacts, so P3 covers two more clarity artifacts. The old bytes are frozen under
  `bench/corpus/_frozen/v2/`, and no published figure moved. ADR 0043 is still on E80's held branch,
  [PR 194](https://github.com/product-on-purpose/critique-skills/pull/194).
- **E82 is reworked and held.** [PR 199](https://github.com/product-on-purpose/critique-skills/pull/199)
  fixes the first review's eight findings and nine of the eleven a second review confirmed; the PR
  records the other two as known limits. Three invariant tests now check every finding's evidence and
  location through the bench's own resolver. Its CI passes, including the Windows legs.
- **Dependencies:** Dependabot's PRs 196 to 198 and 204 are merged, and
  [PR 211](https://github.com/product-on-purpose/critique-skills/pull/211) fixed a `dompurify`
  advisory in the site lockfile.
- **Next:** E96's free parts (P3, step 1), then Gate G2 with E96's cost estimate in hand. Gate G1
  for E85 is still open.

## Progress (2026-11-30)

The first execution session worked P1 in full and built P2 as far as review allowed. Main moved
from `f365b78` to `5abe72e`, the merge of PR 201.

- **P1, merged (each closed its issue):** E101 (SECURITY and CONTRIBUTING claims,
  [PR 188](https://github.com/product-on-purpose/critique-skills/pull/188)), E98 (version-bump
  tool, [PR 189](https://github.com/product-on-purpose/critique-skills/pull/189)), E106 (tag must
  sit on main, [PR 191](https://github.com/product-on-purpose/critique-skills/pull/191)), E100
  (Windows and Python 3.14 legs, [PR 190](https://github.com/product-on-purpose/critique-skills/pull/190)),
  E108 (Dependabot, [PR 192](https://github.com/product-on-purpose/critique-skills/pull/192)), E95
  (block-parser parity, [PR 193](https://github.com/product-on-purpose/critique-skills/pull/193)).
  Every Windows and Python 3.14 leg passed on its first run, so E100 needed no triage.
- **P1, merged later the same day:** E107 (stale-promise sweep,
  [PR 200](https://github.com/product-on-purpose/critique-skills/pull/200)) and E90 (large-input
  speed, [PR 201](https://github.com/product-on-purpose/critique-skills/pull/201)). With them, every
  P1 item is on `main`.
- **P2, built and held:** E85 ([PR 150](https://github.com/product-on-purpose/critique-skills/pull/150),
  still waiting on Gate G1), E80 ([PR 194](https://github.com/product-on-purpose/critique-skills/pull/194),
  ADR 0043) and E86 ([PR 195](https://github.com/product-on-purpose/critique-skills/pull/195)).
- **P2, not ready:** E82 is a draft, [PR 199](https://github.com/product-on-purpose/critique-skills/pull/199).
  An adversarial review found eight bugs, among them evidence that is not an exact quote and
  paragraph anchors that drift from the bench's parser. The PR lists them, and the rework comes
  before it can be held.
- **P2, deferred:** E91 (shared lane code). It edits the same `checks.py` files the held E85, E82
  and E86 branches edit, so merging it now would make them all conflict. It follows P3.
- **New before Gate G2:** E80's three scripted slots make 7 planted corpus defects, which the
  scripted lane detects today, unemittable. ADR 0043 lists them and the two ways to handle it
  (re-plan five corpus artifacts, or accept and state the drop), plus a second open question:
  whether a standalone scripted run should keep five slots.
- **Dependabot's first PRs** (196 to 198) opened as soon as E108 merged. They are ordinary PRs for
  the maintainer to merge or close.

## How to execute this plan

Work the packages in order. Within a package, one backlog item is one branch and one pull request.
Every pull request follows the same seven steps:

1. **Branch from current `main`:** `fix/eNN-<slug>` for a defect, `feat/eNN-<slug>` for new
   behaviour, `docs/eNN-<slug>` for documents.
2. **Write the test first, and show it fails on `main`.** Stash the change, or run against `main`'s
   copy. The PR body states how many new tests failed before the change.
3. **Make the change.** In the same PR, mark the item done in `docs/internal/backlog/enhancements.md`,
   remove it from the Ready now table in `docs/internal/backlog/README.md` and fix that table's count,
   and add a line to `CHANGELOG.md` under Unreleased.
4. **Run the local checks:** `python -m pytest`, `npm test`, `npm run gen -- --check`,
   `node scripts/check.mjs` and `python scripts/smoke.py --expect ready`. Add the item's own commands,
   listed in its package below.
5. **Open the PR with `Closes #<issue>`** in its body.
6. **Merge only on the merge check's `VERDICT: merge`:**
   `C:/Users/jpris/AppData/Local/Programs/Miniconda3/python.exe E:/Projects/agent-config/tools/merge-check.py pr product-on-purpose/critique-skills <n> --repo . --tag`.
   Squash-merge with `--delete-branch`, using the command it prints. Never poll CI. Do the next item's
   work while CI runs, then run the check.
7. **Stop at a gate.** A package marked "needs Gate Gn" does not merge, and does not start a paid run,
   until the maintainer has answered that gate in the session. Build it on its branch, open the PR,
   say so in the PR body, and move on.

Standing rules:

- **No paid run, release, tag push or marketplace re-pin without the maintainer's explicit yes in
  that session.** A yes covers only the action it named.
- **A change to what a shipped skill reports needs a version move.** This covers a prose edit to a
  `SKILL.md` or a `references/` file, and a `checks.py` change whose output on real input differs.
  Moving a version needs figures for the new version: new results in
  `bench/results/results.json`, or, since 2026-12-18, figures carried forward from the measured
  version under [ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md),
  when the scripted output on the measured documents and everything the model is given are
  unchanged. A version move that fails that test still travels with a paid re-measure.
- **Never merge or open a PR for `build/e69-gate-on-npm-toolkit`.** It is a backup branch.
- **Never commit `_local/`.** Give every subagent an explicit model. Put multi-line scripts in a
  file. Pair every reference ID with a readable handle.

## Gates: the maintainer's decisions, in the order the work reaches them

| Gate | Decision | Options and recommendation | Blocks |
|---|---|---|---|
| **G1** | Merge policy for E85 ([PR 150](https://github.com/product-on-purpose/critique-skills/pull/150)) | **Ruled B on 2026-12-18, then superseded the same day by G2's option E**: E85 ships with a version move and carried figures. | Nothing now |
| **G2** | Go for the shared paid re-measure | **Ruled E on 2026-12-18** ([ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)): no re-measure for E82, E85 and E86, whose scripted output on the measured documents is identical, so each ships with a patch version move and carried figures. E80 changes what every skill shows, so it alone still needs a re-measure, about 600 cells and 20 hours by E96's estimate, and that still needs the maintainer's go. | E80 |
| **G3** | Release now, or with the skill fixes? **Ruled A on 2026-11-30**: v0.3.1 was cut that day. | **A**, cut v0.3.1 as soon as P1 lands, carrying E84, E87, E88 and the P1 guards. **B**, wait and ship everything as v0.4.0 after P3. Recommendation: **A**. Three Windows fixes are now waiting, which is a stronger case than E84 alone was when H1 was declined on 2026-11-16, and none of them adds a criterion, which ROADMAP's patch rule requires. | P4 |
| **G4** | E89 (lanes that never assessed their input): the contract field | An ADR for contract 1.2.0. The candidate design is an `assessed: false` run field that the gate does not count as a pass. | P5's E89 |
| **G5** | E92 and E93 (the HTML location scorer) and E110 (the markdown scorer's line ranges): may a rescore with no new model run move published figures? | Recommendation: yes, with every delta stated in the PR and in `bench/results/README.md`. | P6's E92, E93 and E110 |
| **G6** | E79 (frontmatter portability for claude.ai) | Rule yes or no. If yes, it becomes a build that rides P3's version moves. | Nothing else |
| **G7** | Why-gate rulings on N6 to N10, and the N5 report review | One walk. Recommendation order: N6 (`/critique` command) first, then N7 (`critique-requirements`). | Any new component |
| **G8** | E45 Provisional rulings (BYOR) and the agent-skills-toolkit tier decision (E69) | **The tier half was settled on 2026-12-25**: the toolkit is retiring its tiers, and this plugin dropped its own in v0.4.1 ([PR 230](https://github.com/product-on-purpose/critique-skills/pull/230)). E69 no longer waits on it. The E45 rulings carry over from earlier sessions and are still waiting. | E45 |

## Work packages

### P0. Open the session (no gate)

1. Run `/plab-continue-session` and reconcile against `main`.
2. Ask the maintainer for Gates G1 and G3 in one question each, if they are not yet answered. Do not
   wait on the answers: P1 needs neither.

### P1. Free guards and fixes (no gate; each merges on `VERDICT: merge`)

None of these changes a skill's findings. Take them in this order:

| Order | Item | Issue | Size | Item-specific checks |
|---|---|---|---|---|
| 1 | E101 (guard SECURITY.md's no-network claim and CONTRIBUTING.md's job list) | [#174](https://github.com/product-on-purpose/critique-skills/issues/174) | S | The new test fails on `main` for CONTRIBUTING.md's 7-of-9 job list; fix the list in the same PR |
| 2 | E98 (version-bump script) | [#171](https://github.com/product-on-purpose/critique-skills/issues/171) | S | `node scripts/bump-version.mjs 0.3.1 --dry-run` lists every manifest entry; a real run followed by `node scripts/check-release-versions.mjs v0.3.1` passes in a scratch copy |
| 3 | E106 (release guard: tag must sit on `main`) | [#179](https://github.com/product-on-purpose/critique-skills/issues/179) | S | A script test with an ancestor commit and a non-ancestor commit |
| 4 | E108 (Dependabot) | [#181](https://github.com/product-on-purpose/critique-skills/issues/181) | S | First check `gh api repos/product-on-purpose/critique-skills/vulnerability-alerts`; close as moot if it is already on |
| 5 | E90 (slow lanes on large inputs) | [#163](https://github.com/product-on-purpose/critique-skills/issues/163) | S | Profile clarity on a 1.5 MB file first. Every golden and example envelope stays byte-identical, and a time-bound regression test is added |
| 6 | E95 (scorer and generator block-parser parity) | [#168](https://github.com/product-on-purpose/critique-skills/issues/168) | S | A differential test over fences, nested fences, tables and blockquotes; `python -m bench.generator verify --corpus bench/corpus` passes |
| 7 | E100 (Windows and second-Python CI legs) | [#173](https://github.com/product-on-purpose/critique-skills/issues/173) | M | `ci-ok` still needs every job (`npm run gen -- --check`); triage any Windows-only failure inside this PR |
| 8 | E107 (stale "until vX" sweep, as a warning) | [#180](https://github.com/product-on-purpose/critique-skills/issues/180) | M | The first run's findings are reviewed into the allowlist, and nothing is silenced without a reason |

**Stop point.** If Gate G3 is A, go to P4 after P1, then come back to P2.

### P2. Skill fixes (E82, E85 and E86 ship under ADR 0044; E80 holds for a re-measure)

Build each one fully, with tests and a golden fixture, then open its PR **unmerged**, labelled in the
PR body "held for P3's version move". Before opening each PR, run the corpus comparison E85 used:
run the skill's scripted lane on every `git ls-files 'bench/corpus/**'` artifact of its type, on
`main` and on the branch, and say in the PR how many outputs differ.

| Order | Item | Issue | Notes |
|---|---|---|---|
| 1 | E85 (`var()` background) | [#160](https://github.com/product-on-purpose/critique-skills/issues/160) | **Shipped 2026-12-18** as `critique-accessibility` 0.2.1, carrying 0.2.0's figures under [ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md): [PR 150](https://github.com/product-on-purpose/critique-skills/pull/150). Merge per G1 |
| 2 | E82 (non-prose markdown read as prose, widened) | [#158](https://github.com/product-on-purpose/critique-skills/issues/158) | **Shipped 2026-12-18** as `critique-clarity` and `critique-argument` 0.1.2, carrying 0.1.1's figures under [ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md): [PR 199](https://github.com/product-on-purpose/critique-skills/pull/199). Build the shared prose-view helper in `skills/_shared/` and use it from clarity and argument. A golden fixture holds a table, run-in labels, a salutation, a list, a code fence, front matter, an HTML comment, a link definition and a rule. Re-run E83's pre-screen email extract and record the before and after counts |
| 3 | E86 (microcopy grades out-of-format input) | [#161](https://github.com/product-on-purpose/critique-skills/issues/161) | **Shipped 2026-12-18** as `critique-microcopy` 0.1.2, carrying 0.1.1's figures under [ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md) by a recorded exception: [PR 195](https://github.com/product-on-purpose/critique-skills/pull/195). The remedy, refuse or report unreadable, is the maintainer's call. Default to "report unreadable with zero findings and a clear message", and say so in the PR. If G4 has been answered, use E89's mechanism |
| 4 | E80 (output-bound lane slots, ruled 2026-11-26) | [#157](https://github.com/product-on-purpose/critique-skills/issues/157) | Built and held: [PR 194](https://github.com/product-on-purpose/critique-skills/pull/194); corpus re-planned to fit, [PR 210](https://github.com/product-on-purpose/critique-skills/pull/210). Change `rank_and_bound` in `skills/_shared/envelope.py` (3 scripted slots, judged gets the rest, judged spare never flows back). Check `contract/validate.py`'s copy of the bound. Update `test_envelope.py` |
| 5 | E91 (shared lane code), after E82 | [#164](https://github.com/product-on-purpose/critique-skills/issues/164) | Byte-identical output on every golden and example, in staged PRs. This one merges on the merge check, because output does not change. Test forms for E85's bug while the CSS code is in hand |

### P3. One shared paid re-measure (needs Gate G2; since 2026-12-18 it covers E80 only)

1. **E96 first** ([#169](https://github.com/product-on-purpose/critique-skills/issues/169)), free
   parts only: per-cell duration, the `--dry-run` estimate, `--artifacts` and `--criteria` filters
   (`--skills` already exists), and the stale `measurement-manifest.json` with its guard. Merge it on the merge check.
2. Put the estimate in front of the maintainer and ask for Gate G2. **Ruled E on 2026-12-18**: E82,
   E85 and E86 shipped with carried figures, so the re-measure is now for E80 alone. E80 changes the
   bound for all seven skills, so it is still a full grid, both tiers, k=5, about 600 cells and 20
   hours by E96's estimate. Name a fresh `--out-dir` and dispatch through `bench.yml`, and only on
   the maintainer's go.
3. **After the run:**
   - Merge E80's PR. The other P2 PRs are already merged.
   - Move each skill's version, and edit the README skill shelf and its anchors by hand. Remove every
     entry from `bench/carried-forward.json`, because the new run measures each version directly.
   - Add the run set to the variance command in `AGENTS.md`, regenerate `bench/results/results.json`
     and `bench/results/variance.json`, and check the consistency floors in ADR 0038.
   - Land the `metadata.chain` frontmatter key with the next measured version move, as the
     2026-11-13 D6 ruling says. Adding it with a carried move would change what the model is given
     ([ADR 0044](../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)).
   - If G6 was ruled yes, E79's key move rides here too.
4. **E83 phase 4** ([#159](https://github.com/product-on-purpose/critique-skills/issues/159)), the 7
   paid Sonnet flagship runs. It needs its own go, and it can share the dispatch day.

### P4. Release (needs Gate G3, then the maintainer's yes to tag)

1. **E17 (release notes):** write the curated `RELEASE-NOTES.md` section from the CHANGELOG's
   Unreleased section. It is user-facing, so it is not a copy.
2. Run `node scripts/bump-version.mjs <version>` (E98), then
   `node scripts/check-release-versions.mjs v<version>` and
   `node scripts/extract-release-notes.mjs v<version>`.
3. **Release PR:** merge it on the merge check. The `release` check asks the maintainer, and
   `/plab-ship --release` is the yes for that run's tag and release.
4. Tag, watch `release.yml`, then re-pin the marketplace through an agent-plugins PR, as v0.3.0 was
   (agent-plugins PR 151).

### P5. Adoption tools (no gate except E89)

| Order | Item | Issue | Notes |
|---|---|---|---|
| 1 | E97 (readable gate report) | [#170](https://github.com/product-on-purpose/critique-skills/issues/170) | Text, Markdown for the step summary, and `::error` annotations. SARIF is optional; validate it against the SARIF 2.1.0 schema if it is built |
| 2 | E99 (disposition-log helper) | [#172](https://github.com/product-on-purpose/critique-skills/issues/172) | It records a person's decision and never makes one; every log it writes validates |
| 3 | E104 (composite GitHub Action) | [#177](https://github.com/product-on-purpose/critique-skills/issues/177) | After E97. A smoke workflow on the accessibility example expects exit 2 and a clean file exit 0 |
| 4 | E105 (baseline gate) | [#178](https://github.com/product-on-purpose/critique-skills/issues/178) | Scripted lane only |
| 5 | E89 (unassessed input) | [#162](https://github.com/product-on-purpose/critique-skills/issues/162) | Needs Gate G4 and an ADR for contract 1.2.0 |
| 6 | E49 (a first tutorial) | issue not filed (docs item) | Uses E99 for its disposition step |

### P6. Measurement depth (gates as marked)

| Item | Issue | Gate | Notes |
|---|---|---|---|
| E92 and E93 (HTML scorer: line anchors, bare-word ids) | [#165](https://github.com/product-on-purpose/critique-skills/issues/165), [#166](https://github.com/product-on-purpose/critique-skills/issues/166) | G5 | One rescore of committed envelopes, free; state every delta |
| E110 (markdown scorer: a line range does not match itself) | issue not filed | G5 | Same rescore as E92 and E93 |
| E111 (one form for a judged location) | issue not filed | a paid run | After E110 |
| E102 (template-tell detector) | [#175](https://github.com/product-on-purpose/critique-skills/issues/175) | none to measure | Regenerating the corpus would need a paid run |
| E94 (clean-artifact false-positive band) | [#167](https://github.com/product-on-purpose/critique-skills/issues/167) | a paid top-up | Generation is free |
| E38 (accessibility location on id-poor markup) | [#151](https://github.com/product-on-purpose/critique-skills/issues/151) | a paid run | Can ride P3's dispatch if the artifact lands first |
| E103 (held-out corpus) | [#176](https://github.com/product-on-purpose/critique-skills/issues/176) | after E102; paid | L |

### Later, and blocked

- **E48 (disposition telemetry)** ([#154](https://github.com/product-on-purpose/critique-skills/issues/154)):
  the spec is ruled, and it needs real use over time. E99 lowers its cost.
- **E45 (BYOR)** ([#152](https://github.com/product-on-purpose/critique-skills/issues/152)): waits on G8.
- **E47 (samples corpus)** ([#153](https://github.com/product-on-purpose/critique-skills/issues/153)):
  waits on E46.
- **E57 (standalone bench harness)** ([#155](https://github.com/product-on-purpose/critique-skills/issues/155)):
  waits on telemetry.
- **E60 (Mermaid brand line colour)** ([#156](https://github.com/product-on-purpose/critique-skills/issues/156)):
  waits on the shared family docs preset.
- **New components, all waiting on G7:** N6 ([#182](https://github.com/product-on-purpose/critique-skills/issues/182)),
  N7 ([#183](https://github.com/product-on-purpose/critique-skills/issues/183)), N8
  ([#184](https://github.com/product-on-purpose/critique-skills/issues/184)), N9
  ([#185](https://github.com/product-on-purpose/critique-skills/issues/185)), N10
  ([#186](https://github.com/product-on-purpose/critique-skills/issues/186)). N3 (#85) and N5 (#84)
  were filed earlier.

## What done looks like for v0.4.0

- **Windows fixes:** E84, E87 and E88 are released and installed by the marketplace.
- **Skill fixes:** E80, E82, E85 and E86 are merged. Every skill whose output changed has moved
  version, with new results in `results.json` and bands in `variance.json` from one re-measure.
- **Guards:** P1's guards run in CI, including a Windows leg.
- **Adoption tools:** a failing gate says which finding failed it (E97), and a disposition log can be
  written without hand-typed JSON (E99).
- **The backlog** shows every finished item as done, with its issue closed by its PR.

## What this plan does not know

- **The re-measure's cost.** E96 exists to produce that estimate first.
- **Whether E80's 3-and-2 split helps or hurts the consistency floors.** P3 is the test.
- **How many Windows-only test failures E100 will surface.** It is sized M for that reason.
- **The citations behind N7 and N8,** which have not been verified.
