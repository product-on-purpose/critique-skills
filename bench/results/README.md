# P3 results: what the six skills actually measured

**Run sets `p3-2026-07-31` (all six skills plus the frozen baseline, 460 envelopes) and
`cal1-2026-08-01` (`critique-accessibility` 0.1.1 only, accessibility domain, 40 envelopes).
Measured 2026-07-31 and 2026-08-01 on `claude-haiku-4-5-20251001` and `claude-sonnet-5`, k=5, corpus
hash `602ff4cf391e50f70038a9119a8bfbc076fa2cc3b05fa9beba49f475e5880dd5`. Coverage gaps: 0.**

The library's claim is that it publishes its own performance rather than asserting it. This file is
that publication for v0.1.0, and it leads with the numbers that do not flatter the library, because a
results page that buries them is an advertisement.

**Rescored (results version 1.1.0) to add location-level recall and precision**, computed from the
same 460 committed envelopes, no new runs: see
[unflattering number 1](#1-the-baseline-comparison-honestly-measured). Every number that was here
before this rescore is unchanged; the location-level figures are additions, not corrections.

**Both release gates were then re-read against those numbers, and a core skill failed.**
`critique-accessibility` 0.1.0 lost to the unrubricked baseline prompt on both tiers and on both
metrics: location recall **0.176 against 0.376** on haiku and **0.306 against 0.776** on sonnet, the
largest gap in the run set. The three stretch skills held.
[ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)
records that ruling, and it is history rather than a live state only because of what follows. It is
stated first because it happened first and because the library's own diagnosis of it is the most
useful thing on this page.

**The single permitted calibration iteration was then spent on that skill, and it now passes.**
`critique-accessibility` 0.1.1 was re-measured on the same corpus, the same two pinned tiers and the
same k=5, and beats the frozen baseline on both tiers, on both metrics, at both cuts: location recall
**0.988 against 0.376** on haiku and **0.965 against 0.776** on sonnet. The fix was a location-emission
defect in one helper, not a detection change, and the skill's judged-lane detection rate is flat
across the two versions. Both versions' rows are in [`results.json`](results.json) and in the
generated tables, side by side; the 0.1.0 failure was not overwritten.
[ADR 0027](../../docs/internal/decisions/0027-accessibility-location-emission-calibration.md) records
the iteration and
[ADR 0028](../../docs/internal/decisions/0028-post-calibration-verdict-accessibility-clears-ac-6.md)
records the verdict, its adversarial checks, and what it still does not establish.

**Every skill was then re-measured together, and every version moved.** Run set `bench-2026-10-28`
measured all seven skills and the frozen baseline again, on the same two pinned tiers at k=5, after
two changes that altered every skill's output: E73 (the merge step runs the scripted lane itself,
[ADR 0041](../../docs/internal/decisions/0041-merge-runs-the-scripted-lane-itself.md)) and E67 (the
accessibility expansion to 27 of WCAG 2.2's 55 A and AA criteria). `critique-accessibility` moved to
0.2.0 and the other six to 0.1.1. The earlier entries were not overwritten: each version's rows stay
in [`results.json`](results.json) beside the one that replaced it, and each skill row is compared
against the baseline measured in its own run set. That re-run baseline is the reason two Sonnet
verdicts changed, as section 1 explains. Where a section below quotes a figure, it names the version
or run set it comes from.

**A seventh skill was measured later, in a run set of its own, and it ships.** Run set
`bench-2026-10-03` measured `critique-forms` 0.1.0 and the frozen baseline on 2026-10-03, on the same
two pinned tiers at k=5. It used the four-artifact `forms` domain, which no launch skill was measured
on. Forms beats the baseline on both tiers at location level: recall **0.933 against 0.438** on haiku
and **0.905 against 0.819** on sonnet, and precision **0.458 against 0.287** and **0.317 against
0.303**. The sonnet precision win is a near-tie: forms takes it in 3 of 5 repetitions, and in all
5 under ADR 0026's exact-node cut. Its 95 percent band in [`variance.json`](variance.json),
[0.288, 0.346], overlaps the baseline's, [0.280, 0.322], so that margin is inside repetition noise.
On haiku the two bands are disjoint on both location metrics. The scripted lane carries the result. The judged lane names 4 of its 15 seeded instances on
each tier, and all four are one criterion. [ADR 0037 (the critique-forms ship verdict)](../../docs/internal/decisions/0037-critique-forms-ship-verdict.md)
records the SHIP ruling, the six checks behind it, and what it does not establish. The run's 12
entries are in [`results.json`](results.json) beside the p3 and cal1 entries. The sections below were
written for the six launch skills and are not extended to forms; "Provenance" records where its run
came from.

- Machine-readable numbers: [`results.json`](results.json)
- Stretch-skill ship/hold decisions and the post-calibration core verdict: [`verdicts.md`](verdicts.md)
- Gate re-examination against the fair comparison:
  [ADR 0026 (location-level re-examination of the baseline gates)](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)
- The calibration iteration: [ADR 0027 (accessibility location-emission calibration)](../../docs/internal/decisions/0027-accessibility-location-emission-calibration.md)
- The post-calibration verdict: [ADR 0028 (accessibility clears AC-6 on re-measurement)](../../docs/internal/decisions/0028-post-calibration-verdict-accessibility-clears-ac-6.md)
- The `critique-forms` ship verdict: [ADR 0037 (critique-forms 0.1.0 ships)](../../docs/internal/decisions/0037-critique-forms-ship-verdict.md)
- Figures a newer version carries from the version that measured them: [`../carried-forward.json`](../carried-forward.json) and
  [ADR 0044 (carry scores forward when the benchmark sees no change)](../../docs/internal/decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)
- Measurement basis: [`measurement-manifest.json`](measurement-manifest.json) and
  [ADR 0023 (v0.1.0 measurement basis)](../../docs/internal/decisions/0023-v0.1.0-measurement-basis-two-pinned-tiers-k5.md)
- Consistency floor: [ADR 0022 (consistency floor: 0.309, overall lane)](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md),
  amended by [ADR 0038 (consistency threshold v2: per-tier floors, 0.409 sonnet and 0.323 haiku since 2026-12-20)](../../docs/internal/decisions/0038-consistency-threshold-v2-per-tier-floors.md)
- Full generated tables, every skill and baseline row: [`../README.md`](../README.md)

---

## Read this first: the numbers that do not flatter the library

### 1. The baseline comparison, honestly measured

Every baseline row in every table used to read recall 0.000 and precision 0.000, in all six domains, on
both tiers. **That was not a measurement of the generic prompt. It was arithmetic**, and this rescore's
whole point is to stop mistaking one for the other.

`bench/metrics/match.py` matches a claim to a planted defect only when the claim's criterion string
equals the defect's criterion string. `bench/baseline/postprocess.py` assigns every baseline finding
the fixed criterion `BASELINE-GENERIC`, because a prompt with no rubric has nothing to cite. No
manifest in the corpus plants a defect under that criterion. The baseline's **criterion-level** recall
and precision could not have been anything but exactly zero, no matter what the model wrote. That
number is kept in `results.json` and quoted below, not deleted: it is a genuine finding about the
comparison, and it is worth keeping as a lesson in what a metric can be satisfied by construction rather
than by measurement, before it is used to gate anything again.

**Location-level recall and precision are the fair comparison**, computed by
`bench/metrics/score.py`'s `score_artifact_location` from the committed envelopes. A claim matches a
planted defect when its location resolves, within the artifact type's documented tolerance, to the
defect's location, criterion ID ignored entirely. Both cuts sit side by side in `results.json` for every
row, skill and baseline alike: `recall`/`precision` (criterion-level, primary for a skill, because it
measures rubric operationalization, not just noticing) and `recall_location`/`precision_location`
(location-level, the number that is not pinned at zero by construction). The method was introduced in
the original rescore of the 460 `p3-2026-07-31` envelopes (results version 1.1.0) and now also scores
the `cal1-2026-08-01`, `bench-2026-10-03` and `bench-2026-10-28` run sets with the identical formula.
The full comparison, both cuts, is generated into [`../README.md`](../README.md); it is thirty rows now,
not twelve, because every skill's history sits beside its current, shipped version. The cells that
matter most, across both, are these:

| Skill | Version | Run set | Tier | Recall (location) | Baseline recall (location) | Precision (location) | Baseline precision (location) | Verdict |
|---|---|---|---|---|---|---|---|---|
| critique-accessibility | 0.1.0 | p3-2026-07-31 | haiku | 0.176 | 0.376 | 0.158 | 0.258 | below baseline, both metrics (history) |
| critique-accessibility | 0.1.0 | p3-2026-07-31 | sonnet | 0.306 | 0.776 | 0.202 | 0.293 | below baseline, both metrics (history) |
| critique-accessibility | 0.2.0 | bench-2026-10-28 | haiku | 0.936 | 0.464 | 0.904 | 0.287 | beats baseline, both metrics |
| critique-accessibility | 0.2.0 | bench-2026-10-28 | sonnet | 0.945 | 0.927 | 0.646 | 0.238 | beats baseline, both metrics (recall margin now thin) |
| critique-docs | 0.1.0 | p3-2026-07-31 | haiku | 0.933 | 0.933 | 0.875 | 0.275 | ties baseline on recall (history) |
| critique-docs | 0.1.1 | bench-2026-10-28 | haiku | 0.885 | 0.833 | 0.821 | 0.446 | beats baseline (partial run, see below) |
| critique-docs | 0.1.1 | bench-2026-10-28 | sonnet | 1.000 | 1.000 | 0.938 | 0.268 | ties baseline on recall, wins precision |
| critique-microcopy | 0.1.1 | bench-2026-10-28 | sonnet | 0.947 | 0.973 | 0.910 | 0.349 | no pass on this tier (qualifies via haiku) |
| critique-usability | 0.1.0 | p3-2026-07-31 | sonnet | 0.857 | 0.829 | 0.169 | 0.181 | wins recall, below baseline on precision (history) |
| critique-usability | 0.1.1 | bench-2026-10-28 | sonnet | 0.800 | 0.857 | 0.159 | 0.179 | below baseline, both metrics |

**`critique-accessibility` 0.1.0 lost to an unaccountable generic prompt at literally pointing near the
right defect, on both tiers, on both metrics, in `p3-2026-07-31`.** Not "won by less than the
criterion-level number suggested." Lost. Given no rubric and no domain framing, the generic prompt
resolved a location within tolerance of a planted WCAG defect more than twice as often as the skill did
on sonnet, 0.776 against 0.306. [Unflattering number 5](#5-worst-recall) below traces most of this to
unresolvable locations, and the location-level number showed the problem was not only that unresolvable
claims made the criterion-level recall look worse than it was: crediting every correct-but-mislabeled
finding, 0.1.0 was still behind the prompt it was supposed to beat.

**0.1.1 reversed that loss, and the shipped 0.2.0 holds the reversal against a considerably tougher
comparator.** The 0.1.0 skill was detecting the planted defects and then failing to name a place:
`line 21, <img> element` is not an anchor in the `html` location grammar, so it resolved to nothing. Once
`scripts/checks.py` emitted the element id it was already holding, unresolvable claims fell from 71 of
95 to 3 of 96 on haiku and from 65 of 129 to 0 of 122 on sonnet at 0.1.1 (`cal1-2026-08-01`), and recall
followed. [E67 (the accessibility coverage expansion to 27 of the 55 WCAG 2.2 A/AA criteria)](../../docs/internal/release-plans/_unassigned/E67_accessibility-expansion/spec.md)
then changed the corpus and the rubric together for 0.2.0: the four original artifacts moved to
`bench/corpus/_frozen/v1/`, `accessibility-005` joined the corpus, and the generic baseline was re-run
against the larger set in `bench-2026-10-28`. On that larger corpus (25 scored artifacts against the
earlier 20; 110 planted-defect opportunities against 85), the skill reads 0.936 recall on haiku and
0.945 on sonnet. The re-run baseline's own recall rose just as sharply, to 0.464 on haiku and, more
strikingly, to 0.927 on sonnet. The haiku margin is still wide, +0.472. **The sonnet margin has nearly
closed, to +0.018**, down from 0.1.1's +0.189 against the older baseline reading: the re-measured
baseline resolves a location almost as often as the skill does on sonnet now, even though the skill's
own detection did not fall. Precision is where the win still holds cleanly at 0.2.0: 0.904 against 0.287
on haiku, 0.646 against 0.238 on sonnet. Unresolvable claims remain low, 1 of 114 on haiku and 0 of 161
on sonnet, though the corpus grew between 0.1.0/0.1.1 and 0.2.0, so that count is not read as a flat
before-and-after on the same denominator. The full check list for the 0.1.1 calibration, including the
adversarial re-cuts and what the result still did not establish, is in
[ADR 0028](../../docs/internal/decisions/0028-post-calibration-verdict-accessibility-clears-ac-6.md)
and in [`verdicts.md`](verdicts.md#post-calibration-verdict-cal1-2026-08-01); no comparable adversarial
re-cut of the 0.2.0 figures against `bench-2026-10-28` is recorded in this file.

**`critique-docs`'s "beats baseline" win at 0.1.0 rested entirely on criterion labeling, not on finding
the right places, and that is no longer the whole story at the shipped 0.1.1.** At 0.1.0, location-level
recall exactly tied the baseline's on both tiers: 0.933 against 0.933 on haiku (28 of 30 planted defects,
both sides), 1.000 against 1.000 on sonnet. The generic prompt resolved a location near every one of the
same planted defects the skill did. At 0.1.1 in `bench-2026-10-28`, the sonnet tie still holds exactly,
1.000 against 1.000. **The haiku tie does not**: the skill now reads 0.885 (23 of 26) against the
baseline's 0.833 (25 of 30) - a nominal win, but the two sides are not scored on the same footing. The
haiku run for `critique-docs` is partial, 18 of 20 artifacts (see
[Reproduction](#reproduction), step 4b), so its 26 planted-defect opportunities are not the baseline's
30, and this cell is better read as unsettled than as a win. What has not changed is precision: the
skill emits far fewer claims in total and nearly all of them land near a real defect, 0.821 (23 of 28)
on haiku and 0.938 (30 of 32) on sonnet, while the baseline needs 56 or 112 claims to reach its recall
(0.446, 0.268). On this evidence `critique-docs`'s real advantage is still emitting fewer, better-targeted
claims, not finding defects the baseline misses - and on sonnet, where the run is complete, the original
framing (a precision-dominance argument at equal recall) is exactly as true at 0.1.1 as it was at 0.1.0.

**Consequence for the AC-6 and AC-7 gates, as ruled on 2026-07-31: one core skill failed the gate on
the merits.** The paragraphs and the ruling immediately below are that 2026-07-31 state, kept as
written. They were answered on 2026-08-01 by the calibration iteration and the re-measurement, not by
re-argument; see [Core skills: S-05 AC-6](#core-skills-s-05-ac-6) for the current position.
[S-05 (skills slate)](../../docs/internal/release-plans/plan_v0.1.0/S-05_skills-slate/spec.md) AC-6 and
AC-7 are written against the frozen methodology's own recall and precision definitions, which are
criterion-level, and every gated cell still reads a **formal** pass under that definition. That formal
pass is worth nothing on its own, because the comparison it is made against could not have failed. The
verdict-review pass of 2026-07-31 therefore re-read both gates against the location-level cut and ruled
([ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)):

- **`critique-accessibility` fails AC-6 substantively, on both tiers, on both metrics.** It is a core
  skill. AC-6's own remedy for a core skill that does not beat the baseline is that "the release halts
  with a handover diagnosis". The diagnosis is in [Core skills: S-05 AC-6](#core-skills-s-05-ac-6)
  below; the halt-or-iterate decision is escalated to the release owner and is not made here.
- **`critique-clarity` and `critique-usability` pass**, clarity by strict dominance on both tiers,
  usability on haiku only and with a caveat about what its comparator did on that tier.
- **All three stretch skills are re-affirmed SHIP** under AC-7, but `critique-docs` now ships on a
  precision-dominance argument at *equal* recall rather than on a recall win. Full reasoning per skill:
  [`verdicts.md`](verdicts.md#location-level-re-examination-2026-07-31).

The short version: "beats baseline", quoted without qualification, overstated what was measured in two
of the twelve gated cells at 2026-07-31, and in a third it concealed the opposite result. **That ruling
is not updated when a skill's version moves**: AC-6 and AC-7 describe a 2026-07-31 state, not a running
scoreboard. The table and paragraphs earlier in this subsection are where the shipped versions are
tracked instead.

The baseline comparison is also informative, criterion-level and location-level alike, on two metrics
that never routed through criterion matching in the first place. At the shipped versions, in
`bench-2026-10-28`:

| Comparison (like-for-like) | Baseline | Skills |
|---|---|---|
| Findings per run on a clean artifact | 3.200 to 15.200 | 0.000 to 7.600 |
| Unresolvable locations, worst cell | 52 of 178 claims (accessibility, haiku) | 3 of 28 claims (docs, haiku) |
| Consistency, worst cell | 0.322 (accessibility, haiku) | 0.343 (argument, haiku) |

The skill-side unresolvable figure needs a caveat the table can't carry: `critique-docs` on haiku is the
partial run named above, so 3 of 28 is a small base. On the fuller-sample cells, `critique-usability` on
haiku (7 of 86) and `critique-clarity` on haiku (11 of 138) are close behind it and would be the worst
cell on a larger run. None of the three approaches the 71-of-95 figure `critique-accessibility` 0.1.0
read in `p3-2026-07-31`.

### 2. Cells where a skill is worse than the generic prompt

**Eleven cells now, at the shipped versions in `bench-2026-10-28`: seven consistency cells, three
location-level recall or precision cells, and one clean-artifact cell.** This is not the same list of
ten cells `p3-2026-07-31` read. Four of the old ten, `critique-accessibility`'s location-level pair on
each tier, closed for good at 0.1.1 and stayed closed at 0.2.0. Three more inverted: `critique-argument`
on sonnet and `critique-usability` on both tiers read as consistency *wins* against `p3-2026-07-31`'s
baseline and read as losses against `bench-2026-10-28`'s, because the re-run baseline's own consistency
rose on those cells while the skills' did not move by nearly as much. Two are new outright:
`critique-microcopy`'s sonnet recall and `critique-usability`'s sonnet recall, both discussed below. The
consistency and location-level groups are not the same kind of comparison; see the note under each.

**Consistency (not like-for-like).**

| Skill | Version | Tier | Consistency (skill) | Consistency (baseline) | Gap |
|---|---|---|---|---|---|
| critique-clarity | 0.1.1 | sonnet | 0.404 | 0.713 | -0.309 |
| critique-argument | 0.1.1 | haiku | 0.343 | 0.625 | -0.282 |
| critique-argument | 0.1.1 | sonnet | 0.611 | 0.746 | -0.135 |
| critique-usability | 0.1.1 | sonnet | 0.474 | 0.626 | -0.152 |
| critique-clarity | 0.1.1 | haiku | 0.359 | 0.481 | -0.122 |
| critique-usability | 0.1.1 | haiku | 0.357 | 0.443 | -0.086 |
| critique-accessibility | 0.2.0 | sonnet | 0.735 | 0.765 | -0.030 |

This comparison is not like-for-like and the gap is smaller than it looks: every baseline finding
carries one criterion, so two baseline findings agree whenever their locations agree, while two skill
findings must agree on criterion **and** location. The skills are scored on a strictly harder predicate.
`critique-accessibility`'s row is new at 0.2.0: it closed at 0.1.1 (0.808 against the `p3`-era baseline
figure of 0.653) and has reopened against the re-run `bench-2026-10-28` baseline, 0.735 against 0.765,
because the baseline's own consistency on this domain and tier rose from 0.653 to 0.765 between the two
run sets. `critique-argument` on haiku and `critique-clarity` on both tiers are the three rows that
already read this way in `p3-2026-07-31` and still do.

**Location-level recall and precision (like-for-like: identical tolerance rule, criterion ignored on
both sides).**

| Skill | Version | Tier | Metric | Skill | Baseline | Gap |
|---|---|---|---|---|---|---|
| critique-usability | 0.1.1 | sonnet | Recall (location) | 0.800 | 0.857 | -0.057 |
| critique-microcopy | 0.1.1 | sonnet | Recall (location) | 0.947 | 0.973 | -0.026 |
| critique-usability | 0.1.1 | sonnet | Precision (location) | 0.159 | 0.179 | -0.020 |

Unlike the consistency comparison above, this one has no such excuse: both sides are scored by the
identical tolerance rule under the identical criterion-agnostic match. Two of these three cells are new
at the shipped versions. Both read as losses the re-measured baseline helped produce, but only one of
the two moved for that reason alone. **`critique-microcopy`'s loss is baseline-driven**: the skill's own recall
barely moved, 0.960 at 0.1.0 to 0.947 at 0.1.1, while the re-run baseline's recall rose from 0.840 to
0.973 on the same tier, closing and then crossing a gap that used to favor the skill by +0.120.
**`critique-usability`'s recall loss is not purely baseline-driven**: the skill's own recall fell, 0.857
to 0.800, while the baseline's rose, 0.829 to 0.857, so both sides moved against the skill. Its precision
loss, -0.020, is close to the -0.012 that `p3-2026-07-31` already read for this cell and has not changed
in kind, only in size.

Historically, all five of the location-level cells that read this way in `p3-2026-07-31` were 0.1.0
rows, and four of them, `critique-accessibility`'s location-level pair on each tier, closed for good:
0.1.1 read +0.612 and +0.189 on recall and +0.617 and +0.379 on precision against the same baseline
figures, and 0.2.0 holds the reversal, as shown in
[unflattering number 1](#1-the-baseline-comparison-honestly-measured) above.
[ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)
showed the fifth, `critique-usability`'s p3-era -0.012 precision gap, to be an ancestor-window artifact
that reverses under a stricter match.

**Confirmed and published, not merely re-run.** An interim figure recorded here on 2026-09-15, from run
`34917728793`, was an off-ledger check against the shipped harness, reading 0.169 precision against a
re-run baseline of 0.194 and 0.800 recall against 0.857 - a loss on both sides even then. It was
off-ledger until 2026-10-29, when E63 (dispatch run sets into results.json) pooled it as run set
`bench-2026-09-15`, a superseded `critique-usability` 0.1.0 row. `bench-2026-10-28` is the published,
committed version of that same comparison at the shipped version:
`critique-usability` 0.1.1 on sonnet reads 0.159 precision against a re-run baseline of 0.179, and 0.800
recall against 0.857, matching the interim recall reading closely and reading a touch worse on precision.
ADR 0026's stricter-match cut has not been re-applied to these newer envelopes, as far as this file's
sources show - that re-cut, if it changes anything here, is not yet recorded.

**Clean-artifact cell.**

| Skill | Version | Tier | Metric | Skill | Baseline | Gap |
|---|---|---|---|---|---|---|
| critique-usability | 0.1.1 | haiku | Clean-artifact findings per run | 3.800 | 3.200 | +0.600 worse |

On an artifact with nothing planted in it, `critique-usability` 0.1.1 on haiku emits more findings per
run than the prompt that was given no rubric at all. This is a different cell from the one `p3-2026-07-31`
read: there, `critique-usability` on **sonnet** was worse than baseline, 7.600 against 6.800. At the
shipped version that sonnet cell is an exact tie, 7.600 against 7.600 - the old loss is gone, replaced by
a haiku loss of a similar size the 0.1.0 measurement did not show.

`critique-clarity` is no longer close to this line at all. At 0.1.0 it read 8.600 findings per run on a
clean artifact against the baseline's 8.800 (haiku) and 9.400 against 10.000 (sonnet) - "barely quieter
than an unaccountable generic prompt." At the shipped 0.1.1 it reads 4.200 against a baseline of 8.000
(haiku) and 5.000 against 15.200 (sonnet): both baseline figures rose on re-measurement, and the skill's
own figures fell, so the margin widened sharply in the skill's favor. The "barely quieter" reading was
true of 0.1.0 and does not hold at the shipped version.

### 3. Lowest consistency

**Updated 2026-12-20, run set `bench-2026-12-19`: the lowest overall-lane consistency cell at the
shipped versions is `critique-argument` 0.1.3 on haiku, 0.201, the lowest this library has measured.**
ADR 0038's amendment of 2026-12-20 re-derived both floors from the core skills: **0.409** on sonnet
and **0.323** on haiku, both `critique-clarity` 0.1.3. Argument sits 0.122 below the haiku floor and,
as a stretch skill, blocks no release. The output bound removed no argument finding in either run
set, so E80 cannot explain the drop. A breakdown on 2026-12-21 found no change in the skill's or
the critic's instructions that explains it, and found it within reach of chance for a five-run reading
([E109](../../docs/internal/backlog/enhancements.md)). The judged-only readings at the new versions
are `critique-clarity` 0.071 on haiku and 0.228 on sonnet, `critique-argument` 0.123 on haiku,
`critique-usability` 0.253 on haiku and 0.548 on sonnet, and `critique-accessibility` 0.378 on haiku
and 0.687 on sonnet. No core-skill cell reaches 0.7 on the judged lane. The rest of this section is
the reading at `bench-2026-10-28`, kept as it was written.

**At `bench-2026-10-28`, the single lowest overall-lane consistency cell among the library's six
launch skills, at the then-shipped versions, was `critique-argument` on haiku, 0.343.** Roughly one in three `(criterion, location)` pairs
survive between two runs of the same skill on the same artifact - worse than `critique-clarity`'s
historical 0.1.0 reading of 0.309 in `p3-2026-07-31`, but still above that figure. `critique-argument` is
a stretch skill and does not itself set any gate; it is only compared against one.
[ADR 0022 (consistency floor: 0.309, overall lane)](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md)'s
and [ADR 0038 (consistency threshold v2: per-tier floors)](../../docs/internal/decisions/0038-consistency-threshold-v2-per-tier-floors.md)'s
haiku floor is defined as the minimum over the three **core** skills
(`critique-accessibility`, `critique-clarity`, `critique-usability`) only. It was carried at 0.309 from
`critique-clarity` 0.1.0's `p3-2026-07-31` reading until all three core skills had current-harness
haiku data, which `bench-2026-10-28` supplied. ADR 0038's amendment of 2026-10-30 re-derived it as
**0.357**, `critique-usability` 0.1.1, just under `critique-clarity`'s 0.359. That puts
`critique-argument`'s 0.343 below the haiku floor by 0.014. Its ship verdict stands, because a floor
gates a new skill at its ship verdict and a re-measure never reopens a shipped one.

**On sonnet, the picture is less comfortable.** ADR 0038 set the sonnet floor, 0.450, as the minimum
current-harness consistency among the three core skills, sourced from `critique-clarity` 0.1.0's reading
in a dispatch that was outside `results.json` until 2026-10-29, when E63 (dispatch run sets into
results.json) pooled it as run set `bench-2026-09-15`. At the shipped `bench-2026-10-28` versions,
`critique-clarity`
0.1.1 reads **0.404** on sonnet - below that published 0.450 floor. ADR 0038's decision outcome states
its method as a standing rule, not a one-time reading: "Re-measuring a core skill re-derives its tier's
floor." Applying that rule mechanically, the sonnet floor would move to 0.404, still set by
`critique-clarity`, against `critique-accessibility` 0.2.0's 0.735 and `critique-usability` 0.1.1's
0.474. The maintainer ruled on 2026-10-30 to apply the rule after one check, and ADR 0038's amendment
of that date records the result: the sonnet floor is now **0.404**. The check was why clarity's
scripted lane reads 0.881 rather than 1.000 after E73. The cause is the output bound, not a defect:
an envelope keeps at most five findings below severity 3, clarity's scripted findings are mostly
severity 2, and they compete for those places with judged findings that vary between runs.

Restricted to the judged lane, which is the honest reading of the part that needs a model, the ranking
changes:

| Cell | Version | Consistency (overall) | Consistency (judged only) |
|---|---|---|---|
| critique-clarity / haiku | 0.1.1 | 0.359 | **0.101** |
| critique-usability / haiku | 0.1.1 | 0.357 | 0.225 |
| critique-clarity / sonnet | 0.1.1 | 0.404 | 0.243 |
| critique-argument / haiku | 0.1.1 | 0.343 | 0.272 |
| critique-usability / sonnet | 0.1.1 | 0.474 | 0.416 |

**0.101** means that between two runs of `critique-clarity` 0.1.1 on haiku against the same prose
artifact, about one judged finding in ten repeats - worse than the 0.150 that 0.1.0 read in
`p3-2026-07-31`. The methodology's stated aspiration is 0.7. No cell among the six shipped skills
reaches it on the judged lane; the best is `critique-accessibility` 0.2.0 on sonnet, at 0.611, still
short.

**Post-calibration (0.1.1), `critique-accessibility` briefly left the worst-cell group, and the 0.2.0
re-measurement shows that was not a permanent fix.** At 0.1.1 (`cal1-2026-08-01`), the skill read 0.625
overall on haiku (from 0.1.0's 0.362) and 0.808 on sonnet (from 0.605), and on the judged-only cut 0.286
(from 0.090) and 0.736 (from 0.449); its sonnet cell was the first core cell in the library to reach the
0.7 aspiration on both lanes. At 0.2.0 (`bench-2026-10-28`, after E67's criteria expansion, against the
re-run baseline), sonnet overall consistency still clears the aspiration, 0.735, but sonnet judged-only
consistency falls back under it, to 0.611. The haiku cells, 0.711 overall and 0.553 judged, do not reach
0.7 on either lane and never did. No core-skill cell reaches 0.7 on the judged lane at the shipped
versions. The lowest judged-only core cell is now `critique-clarity` on haiku at 0.101 (worse than 0.150
at 0.1.0), and the core-skill floor-setting cell for the haiku gate is `critique-usability` at 0.357
overall - though, as above, `critique-argument`'s 0.343 is the library's lowest overall-lane cell
outright; it is a stretch skill, not a core one, so by [ADR 0022](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md)'s
own rule it does not move the floor it is measured against.

### 4. Worst precision

Precision here is conservative by definition: a finding that is genuinely correct but was not planted
counts against it (see [Limitations](#limitations)). At the shipped versions, the worst-precision group
is no longer cleanly "the three core skills."

| Cell | Version | Precision (overall) | Precision (judged only) | Findings per run on the clean artifact |
|---|---|---|---|---|
| critique-usability / sonnet | 0.1.1 | **0.159** (28 of 176) | **0.086** | 7.600 |
| critique-usability / haiku | 0.1.1 | 0.221 (19 of 86) | 0.106 | 3.800 |
| critique-argument / sonnet | 0.1.1 | 0.449 (31 of 69) | 0.356 | 3.000 |
| critique-clarity / sonnet | 0.1.1 | 0.454 (83 of 183) | 0.182 | 5.000 |
| critique-clarity / haiku | 0.1.1 | 0.486 (67 of 138) | 0.103 | 4.200 |
| critique-argument / haiku | 0.1.1 | 0.564 (31 of 55) | 0.467 | 1.800 |

**`critique-argument` on sonnet, a stretch skill, now reads a lower precision (0.449) than
`critique-clarity` on sonnet, a core skill (0.454).** The claim that "all three worst-precision skills
are the three core skills" held at 0.1.0 in `p3-2026-07-31` and does not hold at the shipped versions:
one of the six worst cells now belongs to a stretch skill. `critique-usability` on sonnet stays the
single worst cell in the library, on both the overall and the judged cut, at 0.159 and 0.086. Precision
across the twelve shipped cells now ranges 0.159 to 0.938; the narrower "stretch skills score 0.470 to
1.000" reading from `p3-2026-07-31` does not carry forward either, because `critique-argument`'s own
stretch-skill precision fell to 0.449 (sonnet) and 0.564 (haiku) at 0.1.1.

`critique-accessibility` leaves the worst-precision group more decisively at 0.2.0 than it did at 0.1.1:
0.904 on haiku and 0.646 on sonnet, up from 0.1.0's 0.158 and 0.155, with clean-artifact findings per run
down to 0.800 and 2.200. `critique-clarity` and `critique-usability` are both still in the group at their
shipped versions; `critique-clarity`'s figures moved (0.486 haiku, 0.454 sonnet, against 0.1.0's 0.382
and 0.376) without leaving it, and `critique-usability`'s sonnet cell, 0.159, is now the single worst
precision figure the library has published for any shipped skill, at either level of granularity.

### 5. Worst recall

**`critique-accessibility` 0.1.0, in `p3-2026-07-31`: 0.176 on haiku, 0.235 on sonnet.** It found under a
quarter of the planted WCAG defects. On the judged lane alone, 0.047 on haiku: 4 of 85 planted-defect
opportunities.

The most likely proximate cause was visible in the same rows: **71 of its 95 claims on haiku, and 65 of
129 on sonnet, could not be resolved to a location at all.** An unresolvable finding cannot match a
planted defect even when it is substantively correct, so a large share of this skill's recall gap was a
location-emission problem rather than a detection problem. No other skill was close at the time: clarity
was at 18 of 186 and 1 of 205, usability at 4 of 121 and 0 of 178, and docs, microcopy, and argument were
at or near zero.

**That diagnosis was tested by acting on it, and it held.** 0.1.1 (`cal1-2026-08-01`) changed location
emission and nothing about detection, and unresolvable claims fell to 3 of 96 and 0 of 122 while recall
rose to 0.976 and 0.965.

**At the shipped versions (`bench-2026-10-28`), the worst-recall picture has shifted twice over.** On the
judged lane, `critique-clarity` on haiku is still the worst cell in the library, and it is worse than
before: 0.070 (7 of 100), down from 0.130 at 0.1.0. On the criterion-level overall lane (both lanes
pooled), the worst cell has moved: `critique-usability` on haiku now reads the library's lowest overall
recall, 0.633 (19 of 30), below `critique-clarity`'s 0.670 (67 of 100). That comparison is not on equal
footing, though: `critique-usability`'s haiku run is partial, 18 of 20 artifacts scored (see
[Reproduction](#reproduction), step 4b), so its denominator of 30 planted-defect opportunities is not the
baseline's 35.

Unresolvable claims are low almost everywhere at the shipped versions, with two cells worth naming, one
of them new. `critique-clarity` on haiku reads 11 of 138 claims unresolvable, down from 0.1.0's 18 of
186. `critique-usability` on sonnet reads 11 of 176 unresolvable, up from 0.1.0's 0 of 178 - a regression
the earlier measurement did not show at all. `critique-accessibility`, the skill the location-emission
fix targeted, now has almost none, 1 of 114 on haiku and 0 of 161 on sonnet, but the corpus it is measured
against grew from 85 to 110 planted-defect opportunities between `p3-2026-07-31` and `bench-2026-10-28`,
so that count is read as a snapshot at each version, not as a flat before-and-after on the same
denominator.

### 6. The one clean artifact per domain

Every clean-artifact false-positive rate in this file rests on a single artifact per domain, scored 5
times. Six clean artifacts across the six domains these sections cover. `critique-forms`'s domain has a
seventh, scored the same way, but, as the introduction above states, these sections are not extended to
it. Those numbers are directionally useful and statistically thin.

---

## What was measured

**Six skills, three core and three stretch**, each against its own domain corpus, on two pinned tiers,
five runs per (skill, artifact, tier), plus the frozen `baseline-generic` prompt on the identical grid.

| Element | Value |
|---|---|
| Run set | `p3-2026-07-31`, measured 2026-07-31 |
| Tiers | `claude-haiku-4-5-20251001`, `claude-sonnet-5` |
| k | 5 runs per skill per artifact per tier, C(5,2)=10 pairwise comparisons per artifact |
| Corpus | 23 scored artifacts across 6 domains, generator 0.1.0, `toy` domain excluded |
| Planted defects | 73 across the corpus: accessibility 17, clarity 20, microcopy 15, argument 8, usability 7, docs 6 |
| Clean artifacts | 1 per domain, 6 total |
| Grid | 23 artifacts x 2 tiers x k=5 x 2 conditions = **460 envelopes** |
| Coverage achieved | **460 of 460. No cell below the k=4 floor. Zero quarantined.** |
| Contract validity | 462 of 462 files on disk validate against `contract/critique-contract.schema.json`, schema plus all 11 logical rules, zero warnings |
| Skill versions | all six at 0.1.0 |
| Contract version | 1.0.0 |

**Plus one calibration run set, `cal1-2026-08-01`.** `critique-accessibility` 0.1.1 only, the same 4
accessibility artifacts at the same committed sha256 values (corpus subset hash
`9ebda388c2cb6b37d00881e17da21978b5eb1b9ccec66ed093ec3332fde97b04`), the same two pinned model IDs,
k=5, 40 envelopes under [`runs-cal1/`](runs-cal1/), all 40 contract-valid. The frozen
`baseline-generic` condition was **not** re-run: it is frozen, `bench/baseline/` is untouched, the
bounding-parity check that could have forced a re-postprocess came back true, and no `.v2.json` parity
envelope exists anywhere in the repository. Both run sets are scored into the one
[`results.json`](results.json), distinguished by `skill_version`, which is why the generated tables
carry a version column.

**Metrics**, defined in [methodology section 8](../../docs/explanation/methodology.md) and implemented
in `bench/metrics/`:

- **Recall:** planted defects matched by at least one finding, over planted defects, on seeded
  artifacts only, pooled across all k runs. Criterion-level: a match requires the finding's criterion
  string to equal the defect's, plus a location within tolerance. Primary for a skill, because it
  measures rubric operationalization.
- **Precision:** findings matched to a planted defect, over all findings emitted, including on clean
  artifacts. Same criterion-level match as recall.
- **Recall (location) and precision (location):** the same two definitions with the criterion-equality
  requirement dropped, a location within tolerance is the whole match
  (`bench/metrics/score.py`, `score_artifact_location`). Added in this rescore, computed from the same
  envelopes, no new runs. This is the fair comparison against `baseline-generic`, whose findings all
  carry the fixed criterion `BASELINE-GENERIC` and can never satisfy the criterion-level match; see
  [unflattering number 1](#1-the-baseline-comparison-honestly-measured).
- **Consistency:** mean pairwise Jaccard over `(criterion, location)` pairs across the k runs of one
  artifact, then the equal-weight mean across the domain's artifacts. Published twice: tolerance-aware
  (`consistency`) and exact-location (`consistency_exact`). The gap between the two is the skill's
  location-phrasing instability.
- **Clean-artifact false-positive rate:** findings per run on artifacts with nothing planted.
- **Unresolvable locations:** claims whose location string could not be anchored in the artifact.

**Excluded from the grid:** the two envelopes under `bench/results/probes/steering/` (moved there
from `runs/steering/` on 2026-09-14), a prompt-injection-resistance probe carrying the
[ADR 0014 (stripped-context run field)](../../docs/internal/decisions/0014-stripped-context-run-field.md)
`run.stripped_context` field. They are contract-valid and remain on disk. Including them inflates
`critique-clarity` on sonnet from 20 scored runs to 22 and from 40 consistency pairs to 51.

**Every figure on this page is a k=5 pool, and the five runs behind it disagree more than the pooled
figure suggests.** [`variance.json`](variance.json) publishes the spread: for each cell and metric,
what each single repetition would have reported on its own, and a 95 percent band on the pooled
statistic. It is computed by `python -m bench.variance` from these same committed envelopes, with no
new runs, and it refuses to emit anything unless pooling the repetitions back together reproduces
the numbers on this page exactly (currently 120 of 120 cell-metrics, across all three run sets).

Read it before reading any single figure here as precise. `critique-accessibility` 0.1.0 on sonnet
publishes a location recall of **0.306** from five runs that measured **0.529, 0.294, 0.353, 0.118
and 0.235**. Across the launch skills' location-level cells, the median band width is 0.081 and
the widest is 0.235. Two
things follow that are not obvious from the tables: **haiku's bands are 2.3x wider than sonnet's**,
so the cheaper tier is also the less reliable one, and **consistency has no band at all**, because
it compares pairs of envelopes and is undefined for a single repetition, so the 0.309 floor below
carries no uncertainty estimate.

The band exists because
[ADR 0030](../../docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md)'s fidelity
gate accepts a re-run whose figures land "within measured run-to-run variance of the committed
ones", and that variance had never been measured, so the gate could not be failed.
[ADR 0031](../../docs/internal/decisions/0031-fidelity-gate-acceptance-band.md) records the method,
the gate specification, and what the band does not cover.

## The numbers

Overall lane (every finding), from [`results.json`](results.json). Full tables including every baseline
row are generated into [`../README.md`](../README.md).

| Skill | Tier | Recall | Precision | Consistency | Consistency (exact) | Clean FP/run | Unresolvable |
|---|---|---|---|---|---|---|---|
| critique-clarity (core) | haiku | 0.710 | 0.382 | 0.309 | 0.263 | 8.600 | 18 of 186 |
| critique-clarity (core) | sonnet | 0.770 | 0.376 | 0.466 | 0.415 | 9.400 | 1 of 205 |
| critique-accessibility (core) | haiku | 0.176 | 0.158 | 0.362 | 0.351 | 1.000 | 71 of 95 |
| critique-accessibility (core) | sonnet | 0.235 | 0.155 | 0.605 | 0.438 | 1.800 | 65 of 129 |
| critique-usability (core) | haiku | 0.686 | 0.198 | 0.378 | 0.373 | 4.400 | 4 of 121 |
| critique-usability (core) | sonnet | 0.857 | 0.169 | 0.642 | 0.653 | 7.600 | 0 of 178 |
| critique-docs (stretch) | haiku | 0.933 | 0.875 | 0.842 | 0.675 | 0.000 | 3 of 32 |
| critique-docs (stretch) | sonnet | 1.000 | 1.000 | 1.000 | 0.933 | 0.000 | 0 of 30 |
| critique-microcopy (stretch) | haiku | 0.840 | 0.759 | 0.768 | 0.768 | 0.000 | 0 of 83 |
| critique-microcopy (stretch) | sonnet | 0.920 | 0.873 | 0.853 | 0.853 | 0.200 | 0 of 79 |
| critique-argument (stretch) | haiku | 0.775 | 0.544 | 0.371 | 0.286 | 1.200 | 0 of 57 |
| critique-argument (stretch) | sonnet | 0.775 | 0.470 | 0.737 | 0.463 | 2.600 | 0 of 66 |

Judged lane only. When this table was written it was a **derived cut, not carried in
`results.json`**. It is now carried there and generated with a drift check, for every run set, in the
per-lane table in [`../README.md`](../README.md) (see
[Judged-lane figures](#judged-lane-figures-are-derived)). This is the instrument reading for the part
of each skill that needs a model; the scripted lane is deterministic and sits at or near 1.000
consistency everywhere it exists.

| Skill | Tier | Recall (judged) | Precision (judged) | Consistency (judged) | Consistency (scripted) |
|---|---|---|---|---|---|
| critique-clarity | haiku | 0.130 | 0.110 | 0.150 | 0.768 |
| critique-clarity | sonnet | 0.230 | 0.163 | 0.418 | 0.768 |
| critique-accessibility | haiku | 0.047 | 0.133 | 0.090 | 0.881 |
| critique-accessibility | sonnet | 0.118 | 0.156 | 0.449 | 0.971 |
| critique-usability | haiku | 0.286 | 0.101 | 0.304 | 0.900 |
| critique-usability | sonnet | 0.429 | 0.098 | 0.597 | 1.000 |
| critique-docs | haiku | 0.433 | 0.765 | 0.775 | 1.000 |
| critique-docs | sonnet | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-microcopy | haiku | 0.373 | 0.583 | 0.623 | 1.000 |
| critique-microcopy | sonnet | 0.453 | 0.773 | 0.846 | 1.000 |
| critique-argument | haiku | 0.525 | 0.447 | 0.320 | 1.000 |
| critique-argument | sonnet | 0.525 | 0.375 | 0.724 | 1.000 |

**Four scripted-lane figures are below 1.000 and should not be:** `critique-clarity` 0.768 on both
tiers, `critique-usability` 0.900 on haiku, `critique-accessibility` 0.881 on haiku and 0.971 on
sonnet. A lane whose entire promise is bit-for-bit reproducibility should score 1.000 on every artifact
and every pair. Under 1.000 means either the lane is not as deterministic as claimed, or its findings
are reaching the envelope with location phrasing that varies between runs, which the tolerant Jaccard
should mostly absorb but does not fully. Both possibilities are owner questions, and this is the
cheapest lead in the run set to chase: it is a code-level defect, not a calibration judgment.

## The two gates

### Core skills: S-05 AC-6

> **Current position (2026-08-01).** All three core skills pass AC-6 substantively.
> `critique-accessibility` did not on 2026-07-31; it failed on both tiers and both metrics, the single
> permitted calibration iteration was spent on it, and 0.1.1 clears the gate on both tiers with higher
> recall **and** higher precision than the frozen baseline. The 2026-07-31 analysis below is kept
> unedited, because the diagnosis in it is what the fix was built from and because deleting a recorded
> failure once it is fixed is how a results page becomes an advertisement. The post-calibration table
> and ruling follow it.

**As of the 2026-07-31 reading: all three core skills pass as the criterion is written, the pass is
worth nothing, and on the fair comparison one of the three fails.** See
[unflattering number 1](#1-the-baseline-comparison-honestly-measured): at criterion level the baseline
scores zero by construction, so any nonzero recall clears the bar and every core skill clears it. At
location level, where the baseline is a real comparator, `critique-accessibility` reads below it on
both tiers and on both metrics.

Location-level cells are the substantive reading. A skill passes there by meeting AC-6 literally
(higher recall at equal-or-better precision) or by dominance (no worse on either metric, strictly
better on one). Nothing else counts.

| Core skill | Version | Tier | Recall | Baseline recall | Recall (location) | Baseline recall (location) | Precision (location) | Baseline precision (location) | AC-6 as written | AC-6 on the merits |
|---|---|---|---|---|---|---|---|---|---|---|
| critique-clarity | 0.1.0 | haiku | 0.710 | 0.000 | 0.780 | 0.540 | 0.419 | 0.329 | pass | **pass**, dominates |
| critique-clarity | 0.1.0 | sonnet | 0.770 | 0.000 | 0.890 | 0.880 | 0.434 | 0.335 | pass | **pass**, dominates (recall +0.010) |
| critique-accessibility | 0.1.0 | haiku | 0.176 | 0.000 | 0.176 | 0.376 | 0.158 | 0.258 | pass | **FAIL**, below on both |
| critique-accessibility | 0.1.0 | sonnet | 0.235 | 0.000 | 0.306 | 0.776 | 0.202 | 0.293 | pass | **FAIL**, below on both |
| critique-usability | 0.1.0 | haiku | 0.686 | 0.000 | 0.800 | 0.000 | 0.231 | 0.000 | pass | **pass**, dominates |
| critique-usability | 0.1.0 | sonnet | 0.857 | 0.000 | 0.857 | 0.829 | 0.169 | 0.181 | pass | no pass on this tier (recall +0.028, precision -0.012) |

**The ruling** ([ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)):

- **`critique-clarity` passes** on both tiers by strict dominance. The sonnet recall margin is +0.010,
  which is one defect instance out of a hundred, so the haiku cell (+0.240 recall, +0.090 precision) is
  what carries it.
- **`critique-usability` passes on haiku only**, and the tier it passes on is the tier where its
  comparator collapsed: `baseline-generic` on haiku left 107 of its 137 usability claims unresolvable,
  and of the 30 that did resolve, **none** landed within tolerance of any of the 7 planted defects. A
  win over a comparator that scored zero is a real pass under the rule as written, and it is a weak one
  to quote. On sonnet, where the baseline works, the skill wins recall by one defect instance and loses
  precision by 0.012, which is not a pass on either reading. A robustness check that is worth knowing:
  under a deliberately harsher match (exact truth node only, no ancestor or descendant credit, a
  diagnostic cut and not a published metric, recipe in
  [ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md))
  usability's sonnet cell dominates as well, 0.686 recall against 0.514 and 0.135 precision against
  0.113. Its sonnet precision deficit under the published tolerance is an ancestor-window effect that
  favours the high-volume emitter.
- **`critique-accessibility` fails, on both tiers, on both metrics, and the failure survives every
  adversarial re-cut available from these envelopes.** On sonnet the baseline resolves a location within
  tolerance of a planted WCAG defect more than twice as often as the skill does, 0.776 against 0.306,
  and does it at higher precision, 0.293 against 0.202. Under the harsher exact-node cut the gap
  narrows but does not reverse: baseline recall 0.212 against the skill's 0.176 on haiku, and 0.588
  against 0.224 on sonnet. There is no cut of this run set in which this skill beats the prompt it is
  supposed to beat.

**Consequence.** [S-05](../../docs/internal/release-plans/plan_v0.1.0/S-05_skills-slate/spec.md)'s
Requirements section makes a core skill failing to beat baseline "a release blocker for core", and AC-6
names the remedy: iterate within P3, or halt with a handover diagnosis. The diagnosis is below. **The
choice between halting, iterating, and shipping with this published as measured belongs to the release
owner and is not made in this file.** Nothing about `critique-accessibility` has been changed or
de-listed on the strength of this reading: the spec is frozen, and de-listing a core skill is not a
measurement decision.

The likeliest calibration levers for all three core skills are named here so that decision is an
informed one. **Nothing had been changed when these were written. These are diagnoses, not fixes.**
The first of the three was subsequently acted on, and the diagnosis it records turned out to be
correct, which is the main reason it is left standing verbatim rather than rewritten in hindsight.
The clarity and usability levers remain untouched diagnoses.

- **`critique-accessibility`, recall 0.176 and 0.235, and below the baseline at location level on both
  tiers (0.176 against 0.376, 0.306 against 0.776).** Most likely lever: **bounding and location
  grammar, before anchors.** 75 percent of its haiku claims and 50 percent of its sonnet claims are
  unresolvable, against 10 percent or less for every other skill. Findings that cannot be anchored
  cannot match, so the recall number is partly measuring location emission rather than detection. The
  skill is emitting locations in a form the HTML resolver cannot bind, and the fix lives in the
  location grammar's reserved selector form
  ([ADR 0012 (location grammar: free text plus reserved selector)](../../docs/internal/decisions/0012-location-grammar-freetext-plus-reserved-selector.md))
  and in the protocol's instruction about how to cite an element. This is not only a criterion-labeling
  gap: the location-level number shows that even crediting every correct-but-mislabeled finding, the
  skill still resolves fewer usable locations than an unrubricked prompt does. Secondary lever: anchor
  wording on the judged WCAG subset, where judged recall is 0.047 on haiku and judged consistency is
  0.090, the worst pair of numbers in the run set.
- **`critique-usability`, precision 0.169 to 0.198 with 4.400 to 7.600 findings per run on a clean
  artifact.** Most likely lever: **severity anchor wording, to make the existing output bound bite.**
  Methodology section 7 bounds output at every severity 3 and 4 finding plus at most five below that,
  which only constrains anything if speculative heuristic hits are actually being rated 1 or 2. The
  volume pattern says they are not. Tightening the severity-2 and severity-3 anchors in
  `references/severity-anchors.md` downward is a smaller change than re-cutting the criteria and would
  route speculative findings into the bounded tail. Watch the interaction with
  [ADR 0021 (usability lane split)](../../docs/internal/decisions/0021-usability-lane-split-structural-floor-plus-judged-criterion.md)'s
  de-duplication rule: duplicate `(criterion, location)` pairs within one run were flagged there as the
  predicted failure mode of the scripted/judged sibling split, and 178 claims in one sonnet cell is
  consistent with it.
- **`critique-clarity`, consistency 0.309 (the floor-setting cell) and judged recall 0.130.** Most
  likely lever: **protocol emphasis on the fixed-ID criterion sweep.** Recall is healthy at 0.710 and
  0.770 overall but collapses to 0.130 and 0.230 on the judged lane, and judged consistency is 0.150 on
  haiku: the scripted lane is carrying this skill and the judged criteria (audience fit, cohesion) are
  drifting run to run. That is the signature methodology section 7's pass-2 fixed ordering exists to
  suppress. Also worth checking before anything else: the scripted lane measures 0.768 consistency, not
  1.000, which should not happen at all.

#### Post-calibration re-measurement (cal1, 2026-08-01)

The iterate branch of AC-6 was taken once, for `critique-accessibility` only, under the pre-committed
lever list in
[ADR 0027](../../docs/internal/decisions/0027-accessibility-location-emission-calibration.md):
scripted-check bug fixes, location-emission wording, severity-anchor wording, four-pass protocol
emphasis, and measurement-parity fixes. Deleting or weakening criteria, editing the corpus, and
changing scoring to favour the skill were forbidden in advance and none of them happened: the corpus
verifies byte-identical and passes leak-check, `bench/metrics/`, `bench/baseline/` and the contract
schema are untouched, and the skill diff is confined to location emission, protocol wording, the
golden examples, and a version bump. **No detection logic changed.**

| Core skill | Version | Tier | Recall (location) | Baseline recall (location) | Precision (location) | Baseline precision (location) | AC-6 on the merits |
|---|---|---|---|---|---|---|---|
| critique-accessibility | 0.1.1 | haiku | **0.988** | 0.376 | **0.875** | 0.258 | **pass**, literally, both metrics |
| critique-accessibility | 0.1.1 | sonnet | **0.965** | 0.776 | **0.672** | 0.293 | **pass**, literally, both metrics |

Criterion-level, the primary per-skill cut, moves with it: recall 0.176 to **0.976** on haiku and
0.235 to **0.965** on sonnet, precision 0.158 to **0.865** and 0.155 to **0.672**. Consistency clears
the [ADR 0022](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md) floor of
0.309 more comfortably than before, 0.362 to 0.625 on haiku and 0.605 to 0.808 on sonnet, and the
floor's own value is unchanged because `critique-clarity` set it.

**Three checks were run before this was accepted**, because a jump of this size is the shape a rigged
result would have. Full detail in
[ADR 0028](../../docs/internal/decisions/0028-post-calibration-verdict-accessibility-clears-ac-6.md).

1. **It is not a tolerance artifact.** Under the harsher exact-truth-node cut (cut B, the same probe
   [ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)
   defined and whose 0.1.0 figures it reproduces exactly), 0.1.1 reads 0.988 and 0.965 recall,
   unchanged to three decimals, against a baseline falling to 0.212 and 0.588. Every 0.1.1 match is an
   exact-node match. The ancestor window that flatters volume contributes nothing to it.
2. **It is not detection improvement dressed as a location fix, and it is not corpus-fitted
   detection.** Over the artifact whose planted defects are all judged-lane, the planted criteria were
   emitted at all in 36 of 40 opportunities under 0.1.0 and 35 of 40 under 0.1.1. Detection is flat.
   This matters because `SKILL.md`'s new Pass 2 text names five judged criteria to sweep hardest and
   four of those five happen to be exactly the four this corpus plants judged defects under: a fit to
   the test set that is inside the permitted lever list but is worth naming. It did not buy detection,
   so it does not carry the verdict.
3. **The scripted lane is reproducible with no model in the loop.** Every scripted finding in 39 of
   the 40 cal1 envelopes is byte-identical to committed `scripts/checks.py` output on the committed
   corpus. The single exception is one altered `fix` string that changes no metric and is recorded
   under [Limitations](#limitations).

**Consequence.** The AC-6 release blocker is discharged on the evidence rather than waived. The
halt-or-iterate-or-ship choice that
[ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md)
escalated was answered by taking the iterate branch once, and the iteration is now spent. What this
does **not** establish is in [Limitations](#limitations): the comparison spans two run sets, the cal1
run set has no provenance document, and the corpus is unusually friendly to the specific fix that was
made.

### Stretch skills: S-05 AC-7 and the R1 floor

**Floor: 0.309**, the minimum core-skill overall-lane consistency, per
[ADR 0022](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md). All three
stretch skills ship, and all three were re-examined against the location-level cut on 2026-07-31 and
re-affirmed. Full reasoning and the per-skill numbers are in
[`verdicts.md`](verdicts.md#location-level-re-examination-2026-07-31).

| Skill | Baseline win (criterion) | Baseline win (location) | Consistency vs 0.309 | Verdict |
|---|---|---|---|---|
| critique-docs | yes, both tiers | **ties on recall, both tiers** (0.933/0.933 haiku, 1.000/1.000 sonnet); wins on precision | 0.842 haiku, 1.000 sonnet | **SHIP**, on precision dominance at equal recall |
| critique-microcopy | yes, both tiers | yes, both tiers, both metrics | 0.768 haiku, 0.853 sonnet | **SHIP** |
| critique-argument | yes, both tiers | yes, both tiers, both metrics | 0.371 haiku (+0.062), 0.737 sonnet | **SHIP**, thinnest margin in the slate |

`critique-docs` is the one stretch skill whose "baseline win" changes character at location level: see
[unflattering number 1](#1-the-baseline-comparison-honestly-measured) for the numbers and what they
say about where its advantage actually comes from. Its verdict is re-affirmed, but on a different
argument than the one originally recorded: at equal recall it emits 32 claims where the baseline needs
102, and 30 where the baseline needs 126, so it ships as a precision result, not a detection result.
No stretch verdict flipped, so `library.json` `components.skills` is unchanged and `plugin.json` was
not regenerated.

## Provenance

**The 462 envelope files under `bench/results/runs/` were produced by a documented Claude Code
multi-agent workflow, not by `bench/run_bench.py`.** `bench/run_bench.py`, committed in this phase,
is the reproduction path for re-measurement going forward, not the mechanism that produced the
numbers published in this file; the two mechanisms are not byte-equivalent, and a re-run through
`bench/run_bench.py` should be expected to differ from the figures published here. Full mechanism
record, including model routing, ground-truth isolation, and the mid-run interruption and resume:
[`docs/internal/execution/P3-provenance.md`](../../docs/internal/execution/P3-provenance.md).

**The 40 envelopes under `bench/results/runs-cal1/` have a weaker record, and the difference
matters.** [P3-cal1-provenance.md](../../docs/internal/execution/P3-cal1-provenance.md) was written
in the v0.1.x pass, four days after the runs, by a session that was not present for them. It
establishes the grid from the committed envelopes directly (40 envelopes, `critique-accessibility`
at 0.1.1, 4 artifacts x 2 pinned tiers x k=5, 130 scripted and 86 judged findings, corpus verified
byte-identical), and it carries one session-supplied mechanism fact, a workflow run ID, explicitly
labelled as unverified. **What produced each individual envelope is still not established**, and
that document says so in a section titled "Not established" rather than inferring it. Given the
paragraph above, that the p3 mechanism and `bench/run_bench.py` are known not to be byte-equivalent,
a reader still cannot fully confirm that the 0.1.0 and 0.1.1 accessibility figures came from the
same harness.

Three anomalies are recorded there, measured from the envelopes rather than recalled. **Nine** of
the 40 carry a `run.timestamp` whose minute and second are both round, four of them exactly
`2026-07-31T00:00:00Z` (an earlier draft of this paragraph said six, which undercounted); ten are
timestamped a day before the calibration date the manifest records; and one envelope records the
staging path instead of the corpus path in `run.artifact` and is the only one with sub-second
timestamp precision. None of them changes what was measured, and all of them confirm that these
timestamps are not a record of when the runs happened.

Two things bound the damage and neither closes it: the scripted lane, which supplies 13 of the 17
planted defects per pass, is byte-reproducible from committed code with no model at all, and the
judged lane's detection rate is flat between the two versions, which is not what a harness change
would typically look like. **What closes it is a re-measurement through a committed harness with its
output committed alongside a log, which is what the first live `bench.yml` dispatch would establish.**

**That dispatch has since happened, and its output is the third run directory,
`bench/results/runs-dispatch-31988100372/`.** Workflow run `31988100372`, dispatched 2026-08-17
through `bench.yml`, `critique-clarity` on the pinned haiku tier at k=5. It is the first run set in
this repository produced end to end by `bench/run_bench.py` on infrastructure the maintainer does
not control, and it is committed here with its envelopes rather than summarised.

**39 envelopes, not the 40 the grid intended.** The baseline arm is complete at 20, four artifacts
by k=5. The `critique-clarity` arm holds 19: `critique-clarity/clarity-001/haiku-r1.json` never
landed. That single absence is the "19 of 20 skill cells" coverage figure named in `CHANGELOG.md`
and it is why [ADR 0031](../../docs/internal/decisions/0031-fidelity-gate-acceptance-band.md)
rebuilt the acceptance band over the coverage actually obtained rather than over 20. See
[E21 (missing clarity-001 haiku cell)](../../docs/internal/backlog/enhancements.md) for the gap
itself.

**These envelopes fed no published number until 2026-10-29, by design.** `results.json`
used to carry one `run_set`, `p3-2026-07-31-plus-cal1-2026-08-01`, and this dispatch was not in it.
ADR 0031 treats the run as a check against the measurement of record, not a replacement for it, and
the changelog entry states the same conclusion in the same words: the committed figures "stand as
the measurement of record" and this run "does not license republishing" them as reproduced. The
envelopes were committed so a reader could audit the check, not so the check could be averaged into
the thing it checked. [E63 (dispatch run sets into results.json)](../../docs/internal/backlog/enhancements.md)
changed that on 2026-10-29. This run is now a row in `results.json`, under run set
`bench-2026-08-17`, a superseded `critique-clarity` 0.1.0 reading. It appears in the generated
per-lane tables under that run set; the scoreboard reads only active-version cells, so no scoreboard
row moved.

**What it closes, and what it does not.** It closes the mechanism question for one cell of the grid:
`critique-clarity` on haiku now has a run set whose harness, infrastructure, and log are all
established. It does not close the paragraph above it. That paragraph is about
`critique-accessibility` 0.1.0 against 0.1.1 in `runs-cal1/`, which this dispatch did not measure,
and the five other skills and the sonnet tier remain where they were.

**Correction, 2026-09-13: sonnet has now completed a cell through this harness.** This paragraph
previously ended by saying it never had. A single diagnostic cell was run on 2026-09-13,
`critique-clarity` / `clarity-001` / sonnet (`claude-sonnet-5`, the pinned tier) at k=1, and it
produced a schema-valid envelope in **639 seconds** with both lanes populated: 5 scripted findings
and 3 judged. Both halves matter. The scripted count is non-zero, which means the skill resolved
its own `scripts/checks.py` rather than searching for it, so the plugin-hunting failure recorded
on 2026-08-16 is not present. And 639 seconds is comfortably inside the 900-second ceiling that was
already in force, so **wall clock was not the blocker either**. The most likely explanation is that
the v0.1.6 fix which gave the critic subagent its own `skill_dir` resolved this, and nobody re-ran
sonnet afterwards to find out.

**What that cell does not establish**, stated at the same length as what it does: it covers one
skill, one artifact and one repetition. It says nothing about the other five skills, nothing about
the other three clarity artifacts, and nothing about any published figure. It was run against a
single-artifact scratch corpus outside this tree and is a diagnostic probe, not a measurement, so
no run set here contains it and nothing in the tables below moves.

**Two sonnet run directories followed on 2026-09-15, both at full coverage.** Workflow runs
`34917562578` and `34917728793`, dispatched through `bench.yml`, measured `critique-clarity` and
`critique-usability` on the pinned sonnet tier at k=5. They are committed as
`bench/results/runs-dispatch-34917562578/` and `bench/results/runs-dispatch-34917728793/`, 40
envelopes each, 20 skill and 20 baseline, with no failed step. Where the paragraph above could name
one sonnet cell completed through `bench/run_bench.py`, there are now forty. Both were reviewed as a
diff before committing, and only the envelope directories were taken from each result branch: the
workflow also rewrites `results.json` to hold its own run set alone, which would have deleted the
committed entries.

**They fed no published number either, until E63 pooled them on 2026-10-29, and one of them is a
fidelity-gate failure.** The clarity run is the sonnet fidelity gate. It failed by the gate's own
rule on `precision_location`, and most of the move traces to the judged lane no longer emitting
`instances`. The full reading, with the counterfactual and the baseline's own movement, is in
[ADR 0031](../../docs/internal/decisions/0031-fidelity-gate-acceptance-band.md), section "The gate ran
on sonnet, 2026-09-15". The usability run landed inside its band on both gated figures and
re-measured the one cell [section 2](#2-cells-where-a-skill-is-worse-than-the-generic-prompt) leaves
open; what it found is recorded there.
[E63 (dispatch run sets into results.json)](../../docs/internal/backlog/enhancements.md) pooled both
runs as run set `bench-2026-09-15`: `critique-clarity` 0.1.0's row and `critique-usability` 0.1.0's
row are now in `results.json` and in the generated per-lane tables under that run set. Read the
clarity row as the fidelity-gate failure it is, not as an ordinary measurement: it was also the
source of [ADR 0038 (consistency threshold v2)](../../docs/internal/decisions/0038-consistency-threshold-v2-per-tier-floors.md)'s
original 0.450 sonnet consistency floor, which that ADR's amendment of 2026-10-30 re-derived as 0.404.

**A fourth run directory followed on 2026-10-03, and it measures a skill no earlier run set saw.**
Workflow run `37091134037`, dispatched through `bench.yml` on commit `c442ba8`, measured
`critique-forms` 0.1.0 and the frozen baseline on both pinned tiers at k=5, in one run set. It is
committed as `bench/results/runs-dispatch-37091134037/`: 80 envelopes, 40 per arm, with no failed
cell, plus the baseline arm's 40 `.json.raw.txt` companions. Only the run directory was taken from
the result branch, as before.

**It is the first run directory to carry its own `results.json`.** Since the cheap half of
[E63 (dispatch run sets outside results.json)](../../docs/internal/backlog/enhancements.md) landed,
`bench.yml` writes a run's scores inside its run directory instead of over the committed file. This
one holds 12 entries under run set `bench-2026-10-03`. Rebuilding it from the 80 envelopes with
`build_results` reproduces every entry field for field. `contract/validate_envelopes.py` and the
scorer's envelope discovery both skip it by name.

**Its 12 entries joined the top-level `results.json` on 2026-10-06, the first dispatch run set
published there.** They waited for the ship verdict, because the documentation site's receipts page
renders every entry in `results.json` and does not read a skill's status. Adding them earlier would
have shown a skill registered `experimental` on the site. [ADR 0037](../../docs/internal/decisions/0037-critique-forms-ship-verdict.md) ruled SHIP, and the
same change moved the skill to `active` under [ADR 0036](../../docs/internal/decisions/0036-experimental-status-until-ship-verdict.md). The three earlier dispatch
directories stayed outside `results.json` for the reason "Known issues" gives, until
[E63 (dispatch run sets into results.json)](../../docs/internal/backlog/enhancements.md) pooled
them on 2026-10-29. These entries could join on 2026-10-06 because no earlier entry is in the
`forms` domain, so none of them shared a cell with another run set. The three from 2026-08-17 and
2026-09-15 could not join until every reader keyed cells on `run_set` as well, which E63's reader
half did on 2026-10-28; E63's dispatch half pooled them the next day.

**One fidelity finding travels with it.** In 10 of the 40 `critique-forms` envelopes, the scripted
lane differs from what `checks.py` emits for the same artifact. Sonnet dropped script findings in 6
runs. Haiku labeled judged-criterion findings as scripted in 3 runs, all on the clean form. Haiku
also HTML-escaped its location strings in 1 run, which no score notices. The likely cause and the
fix are
[E73 (make the merge step run the scripted lane itself)](../../docs/internal/backlog/enhancements.md).

**Four sonnet run directories followed on 2026-10-14, one for each skill no sonnet dispatch had
reached.** The maintainer approved them for the v0.2.0 exit gate, which asks for a Sonnet envelope
per skill through the shipped harness. Workflow runs `38673834829` (`critique-accessibility` 0.1.1),
`38673837025` (`critique-docs`), `38678419907` (`critique-argument`) and `38683363024`
(`critique-microcopy`) each measured one skill and the frozen baseline at k=5. The workflow log dates
them 2026-10-15 in UTC. They are committed as `bench/results/runs-dispatch-<run id>/`: 150 envelopes
in all, 40 per directory except argument's 30, with no failed cell. Each directory was verified
byte-identical to its result branch, and each result branch's only commit touched only that directory.

**Each carries its own `results.json`, and two of those files predate severity scoring.** The
accessibility and docs runs ran on commit `7e33112`, before
[E22 (severity_expected scoring)](../../docs/internal/backlog/enhancements.md) landed. Their files are
therefore results version 1.2.0 and carry no `severity_agreement`. The argument and microcopy runs
ran after it, and their files are 1.3.0. Rebuilding all four with today's `build_results` reproduces
every other field of every entry. The two older files are left as the harness wrote them, because a
run directory is immutable evidence.

**They fed no published number until 2026-10-29.** Each one shares its cell with a p3 or cal1
entry, which is the collision "Known issues" describes, so all four stayed outside `results.json`
until [E63 (dispatch run sets into results.json)](../../docs/internal/backlog/enhancements.md)
pooled them as run set `bench-2026-10-15` on 2026-10-29. Readers were already keyed on `run_set` by
then, from E63's reader half the day before, so the collision drops no row. Their figures are read
against the published bands in
[ADR 0031](../../docs/internal/decisions/0031-fidelity-gate-acceptance-band.md), in the section dated
2026-10-14. Microcopy lands inside on both gated figures, argument and accessibility each miss one,
and docs misses a band of zero width. The four directories are also the evidence base for
[E26 (consistency threshold v2)](../../docs/internal/backlog/enhancements.md). The accessibility
directory's row is also a source figure in
[ADR 0038 (consistency threshold v2)](../../docs/internal/decisions/0038-consistency-threshold-v2-per-tier-floors.md)'s
sonnet margin table, and it too is now in `results.json`.

**Which Claude Code CLI each dispatch ran under is inferred, not recorded.** Until 2026-10-15,
`bench.yml` installed `@anthropic-ai/claude-code` with no version, and npm's install step does not
print the version it resolves. The table below infers each version from npm's publish times: it is
the newest release published before the run's install step started, per the workflow log. That
inference assumes npm's `latest` tag pointed at the newest release at the time. The registry does
not keep a history of its tags, so the assumption cannot be checked.

| Run directory | Install step started (UTC) | Inferred CLI version |
|---|---|---|
| `runs-dispatch-31988100372` | 2026-08-17 02:28 | 2.1.233 |
| `runs-dispatch-34917562578` | 2026-09-15 01:31 | 2.1.272 |
| `runs-dispatch-34917728793` | 2026-09-15 01:33 | 2.1.272 |
| `runs-dispatch-37091134037` | 2026-10-03 02:50 | 2.1.288 |
| `runs-dispatch-38673834829` | 2026-10-15 02:58 | 2.1.300 |
| `runs-dispatch-38673837025` | 2026-10-15 02:58 | 2.1.300 |
| `runs-dispatch-38678419907` | 2026-10-15 03:51 | 2.1.300 |
| `runs-dispatch-38683363024` | 2026-10-15 04:48 | 2.1.300 |

`runs/` and `runs-cal1/` were not produced by `bench.yml`, so they have no install step to date
them, and their CLI version is not recorded anywhere. Since
[E28 (CLI version pin)](../../docs/internal/backlog/enhancements.md), `bench.yml` installs exactly
2.1.300, the version the four 2026-10-14 runs most probably used. Every run directory written after
that change also carries a `harness-provenance.txt`, which records the CLI version the run found
beside the pinned one, along with the harness commit, the skills, the tiers and k. The harness
writes that file before its first model call, so a run that fails part way still records what it
ran under.

**Fourteen dispatches measured E80 on 2026-12-19 and 2026-12-20, as run set `bench-2026-12-19`.**
The maintainer approved them as E80's paid re-measure. Each ran from commit `fd64fc4`, which moved
every skill's version, under the pinned CLI 2.1.300, at k=5, one directory per skill per tier:
`runs-dispatch-50541635004` and `50541643652` (`critique-docs`), `50547155994` and `50547166143`
(`critique-clarity`), `50555851146` and `50566189200` (`critique-accessibility`), `50569329639`
and `50571389812` (`critique-forms`), `50575842363` and `50580992136` (`critique-usability`),
`50586263142` and `50588022099` (`critique-microcopy`), and `50592151311` and `50595255958`
(`critique-argument`). The run set is labelled by the day it started, in UTC; its last dispatch
finished on 2026-12-20. Every directory holds its own `results.json` and `harness-provenance.txt`.
Thirteen completed every cell. `critique-docs` on haiku completed 37 of 40: three skill cells were
refused, and their responses are kept as `.refused.txt` (see Known issues).

**Four things changed between this run set and `bench-2026-10-28`, so no old-to-new difference is
E80's alone.** E80's lane slots changed what the bound keeps. `metadata.chain` was added to every
`SKILL.md`, which the model reads. The corpus re-plan of 2026-12-14 changed two artifacts each in
accessibility, clarity, forms and microcopy, and added two clarity artifacts. And Sonnet is recorded
as the alias `claude-sonnet-5`, which names no dated snapshot. Two checks separate some of this,
calling no model. On `clarity-003` and `clarity-004`, which the re-plan left unchanged, clarity's
location-level precision held: 0.383 to 0.379 on haiku and 0.364 to 0.382 on sonnet. So the fall
in clarity's pooled precision comes from the new and changed artifacts. And the bound removed no
finding from any `critique-argument` envelope in either run set, so argument's lower figures did not
come from E80.

## Limitations

Stated so no reader has to infer them from an absence.

- **The corpus is generated, not collected.** 23 artifacts produced by a deterministic seeded generator
  with agent-authored domain plugins. Every number here measures whether a skill finds defects **of a
  known kind, planted deliberately, in text of a known shape**. It does not measure performance on real
  documents, and it cannot measure whether the rubric is the right rubric. A generated corpus also
  risks a family resemblance between how a defect was planted and how the skill was told to look for
  it; that resemblance is unquantified.
- **Precision is conservative and is a lower bound.** A finding that is genuinely correct but was not
  planted is scored as a miss. Unplanted genuine findings are counted against precision and not
  adjudicated. The true precision of every skill is higher than the number published here by an unknown
  amount, and by more for the noisy skills than for the quiet ones.
- **The criterion-level baseline comparison cannot discriminate** (see
  [unflattering number 1](#1-the-baseline-comparison-honestly-measured)). Recall and precision against
  the baseline are pinned at zero by the criterion-matching rule; this is the reason the location-level
  cut exists. Location-level scoring answers the discrimination problem, not the deeper one:
  `bench/metrics/score_artifact_location` still requires a location, resolved by the same per-artifact
  tolerance the criterion-level metric uses, so it does not measure whether a finding's stated reasoning
  is any good, only whether it landed somewhere real.
- **Location-level recall and precision are new to this run set and unaudited against the same review
  the criterion-level numbers had.** They are computed by the identical scoring pipeline
  (`bench/metrics/`) from the same 460 committed envelopes, no new runs, and unit-tested
  (`bench/metrics/tests/test_score_location.py`), but they have not yet been through a P3-style
  self-audit of their own.
- **On `html`, location-level scoring rewards naming a container.** The
  [ADR 0015](../../docs/internal/decisions/0015-location-tolerance-per-artifact-type.md) tolerance
  credits a claim that resolves to an ancestor of the truth node at distance 1 or 2, so an emitter that
  points at enclosing elements collects credit that a precise emitter does not need. Measured on this
  run set, that window supplies 14 of `baseline-generic`'s 32 haiku accessibility matches and 16 of its
  66 sonnet matches, against 0 of 15 and 7 of 26 for `critique-accessibility`, and it is the whole of
  `baseline-generic`'s sonnet precision edge over `critique-usability`. The window is symmetric by
  construction and applies identically to both conditions; it nonetheless flatters volume, and every
  `html` location-level figure on this page should be read with that in mind. It does not reverse any
  verdict: see
  [ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md).
- **The post-calibration accessibility result spans two run sets.** `critique-accessibility` 0.1.1 is
  measured on `cal1-2026-08-01`; the baseline it beats is measured on `p3-2026-07-31`. The corpus
  bytes, the two pinned model IDs and k=5 are identical, and the baseline condition is frozen, so this
  is the intended comparison and not a substitution. It is still not one simultaneous run set, and the
  sonnet baseline cell (0.776 location recall) is the figure in that comparison a re-run could most
  plausibly move.
- **The accessibility corpus is unusually friendly to the fix that was made.** 0.1.1's first-choice
  anchor is the element's own `id`, and every artifact in this generated corpus carries ids on the
  elements its defects are planted on. The double-quoted CSS-path fallback, which is what real markup
  without ids would exercise, is barely reached here. **How much of the 0.176-to-0.988 gain survives on
  id-poor markup is not measured by this run set.** This is the generated-corpus limitation above in
  its sharpest specific form.
- **One cal1 envelope's scripted finding does not match the script.** In
  `runs-cal1/critique-accessibility/accessibility-001/haiku-r5.json` the WCAG-1.3.1 finding's `fix`
  reads `<h3>` where committed `checks.py` emits `<h5>`. Criterion, severity, location, evidence and
  violation match exactly, so no scored figure is affected, but a scripted-lane finding is supposed to
  be bit-for-bit what the script produced and this one is not. Separately, `<h3>` is the substantively
  correct fix for an h2-to-h4 skip, so `checks.py`'s `<h5>` wording looks like a latent defect of its
  own. Neither is fixed here. **Update, 0.1.1 hygiene pass:** the `checks.py` defect is now fixed. The
  fix string was built from a `prev_level`/`cur_level` pair left over from the heading-pair detection
  loop rather than recomputed for the skip actually being reported, so any heading after the skip (as
  `accessibility-001.html` has) silently corrupted the recommended level; `checks.py` now recomputes it
  from the reported skip pair and emits `<h3>` for this artifact, verified with a new regression test
  and a determinism double-run. The historical envelope cited above stays exactly as produced and was
  not edited; it is the one envelope in this run set that already read `<h3>`, and every sibling envelope
  in both `runs/` and `runs-cal1/` still reads the pre-fix `<h5>`, which is now explained rather than
  resolved.
- **Six clean artifacts, one per domain.** Every clean-artifact false-positive figure rests on a single
  artifact scored five times.
- **Small defect counts in three domains.** docs 6 planted defects, usability 7, argument 8. A recall of
  1.000 on docs/sonnet means 6 defect types found in all 5 runs, not 30 independent successes.
- **Severity agreement is not scored.** `severity_expected` is recorded in every manifest and read by
  nothing in v0.1. **Update, 2026-10-14:** results version 1.3.0 scores it as `severity_agreement`
  on matched pairs, with no new runs and no other figure moved. On the judged lane, the one that
  measures a model, haiku agrees less often than sonnet in every skill where they differ (for example
  `critique-argument`, 0.714 against 0.952). The scripted lane agrees at 1.000 everywhere by
  design. Both are in the per-lane table in [`../README.md`](../README.md).
- **Evidence quality is not scored.** Whether `evidence` quotes the artifact rather than characterizing
  it is a contract field obligation no metric checks.
- **Two tiers, one model family, one date.** Nothing here says how these skills behave on a frontier
  model, on a non-Anthropic model, or after either pinned tier changes behavior. These numbers decay.
- **k=5 carries real sampling noise.** `critique-argument` on haiku clears the stretch floor by 0.062,
  a margin a different set of five runs could plausibly move either way.
- **No human acceptance data.** The acceptance-rate measure in methodology section 8 requires
  disposition logs from real use, which v0.1.0 does not have.
- **Coverage gaps: none.** 460 of 460 cells filled, every artifact at k=5, zero envelopes quarantined
  for invalidity. This is the one place the run set has nothing to disclose.

## Judged-lane figures are derived

**No longer derived, as of 2026-10-14.** Results version 1.2.0 (2026-09-14) gave every entry a
`lane`, so `results.json` now carries a `judged` and a `scripted` entry beside each `overall` one,
and the judged and scripted figures in "The numbers" are fields in the committed file. Since
2026-10-14, `python -m bench.report table` also renders them, for every skill cell in every run
set, as the per-lane table in [`../README.md`](../README.md), and the `unit-python` CI job holds that
table to `results.json` with the same drift check as every other generated number. The hand-typed
table in "The numbers" is the P3 snapshot of those same entries: all 12 of its rows matched them
exactly when the generated table was added. The rest of this section is the history, kept as
written.

[`results.json`](results.json) carries one recall, precision, and consistency per
(skill, skill_version, model, domain) group, computed over **all** findings. Its schema fixes
`additionalProperties: false` on each entry and has no lane dimension, so judged-only and scripted-only
figures cannot be carried there without a schema change, which was out of scope for this run.

The judged and scripted columns above are therefore derived: each envelope's `findings[]` is filtered
to the target lane and passed to the same unmodified `bench.metrics.score` primitives
(`score_artifact`, `score_consistency`) that produce the committed numbers. Nothing else differs.
Recomputation is under [Reproduction](#reproduction).

This is the first exception in the repository to the rule stated in `bench/README.md` and in
`results.schema.json` that no number appears in any document here that is not present in a committed
`results.json`. It is flagged in
[ADR 0022](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md) as an open
item: v0.2 should add an optional lane dimension to the results schema so all three cuts are committed
and drift-checked like every other number.

## Reproduction

```
git clone https://github.com/product-on-purpose/critique-skills.git
cd critique-skills

# 1. Confirm the corpus is what the numbers were measured against.
python -m bench.generator verify --corpus bench/corpus
python -m bench.generator leak-check --corpus bench/corpus

# 2. Rescore the p3 half, in place. This used to require copying the tree and deleting
#    runs/steering/ first, because the probe set pooled into critique-clarity/sonnet. The probes
#    moved to bench/results/probes/ on 2026-09-14, outside the runs* glob, so there is nothing to
#    exclude: scoring bench/results/runs directly reproduces the committed numbers. Verified the
#    day of the move, all 24 entries byte-identical to the committed file.
#    Every entry carries recall_location and precision_location alongside the criterion-level
#    recall and precision, computed in the same pass from the same envelopes.
python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs \
    --out /tmp/results-p3.json --run-set p3-2026-07-31

# 3. Score the calibration run set. Its 2 entries are the critique-accessibility 0.1.1 rows.
#    runs-cal1 holds no probes either, so it is likewise scored in place.
python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-cal1 \
    --out /tmp/results-cal1.json --run-set cal1-2026-08-01

# 4. Score the critique-forms run set. Its 12 entries are the forms domain, both arms, both tiers.
#    The directory also holds the run's own results.json, which the scorer skips by name.
python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-dispatch-37091134037 \
    --out /tmp/results-forms.json --run-set bench-2026-10-03

# 4b. Score the E73 and E67 re-measure, run set bench-2026-10-28: all seven skills, both arms, both
#    tiers, one dispatch directory per skill per tier, each scored separately under the one label.
#    Its 84 entries are 28 cells of three lanes. Two directories from that re-measure are NOT
#    scored: runs-dispatch-40637244922 (critique-argument, haiku) and runs-dispatch-40645721512
#    (critique-clarity, haiku). They are committed as evidence of a merge.py defect, which
#    stringified 13 of 47 and 4 of 77 judged locations written as objects, such as
#    {"span": [28, 28]}, into text the scorer could not resolve. 40735091318 and 40735130172 re-ran
#    both cells after the fix. Two scored directories are partial: 40660992326 (critique-docs,
#    haiku) and 40699634145 (critique-usability, haiku) each hold 38 of 40 envelopes, because two
#    skill cells per run returned no judged-lane finding and the harness refused to score them.
for id in 40623563498 40623584034 40735091318 40637267814 40735130172 40645745187 40660992326 \
          40661025521 40668193007 40668223537 40684489740 40684518580 40699634145 40699671343; do
  python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-dispatch-$id \
      --out /tmp/results-$id.json --run-set bench-2026-10-28
done

# 4c. E63 (dispatch run sets into results.json) pooled three more run sets on 2026-10-29, each
#    scored the same way as step 4b, one call per directory: bench-2026-08-17
#    (runs-dispatch-31988100372), bench-2026-09-15 (runs-dispatch-34917562578 and
#    runs-dispatch-34917728793), and bench-2026-10-15 (runs-dispatch-38673834829,
#    runs-dispatch-38673837025, runs-dispatch-38678419907, runs-dispatch-38683363024).
python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-dispatch-31988100372 \
    --out /tmp/results-31988100372.json --run-set bench-2026-08-17
for id in 34917562578 34917728793; do
  python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-dispatch-$id \
      --out /tmp/results-$id.json --run-set bench-2026-09-15
done
for id in 38673834829 38673837025 38678419907 38683363024; do
  python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-dispatch-$id \
      --out /tmp/results-$id.json --run-set bench-2026-10-15
done

# 4d. Score E80's re-measure, run set bench-2026-12-19, the same way: one call per directory.
for id in 50541635004 50541643652 50547155994 50547166143 50555851146 50566189200 50569329639 \
          50571389812 50575842363 50580992136 50586263142 50588022099 50592151311 50595255958; do
  python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-dispatch-$id \
      --out /tmp/results-$id.json --run-set bench-2026-12-19
done

# 5. The committed results.json is the eight run sets' entry arrays concatenated, not merge-sorted
#    across run sets. The first 174 entries, p3 through bench-2026-10-28, are sorted by
#    (skill, skill_version, model, domain, run_set), which is the order build_results itself
#    emits within one run set, with run_set
#    "pooled-2026-07-31-to-2026-12-19" since 2026-12-20, when E80's 84 entries were appended last
#    in the order step 4d scores them ("pooled-2026-07-31-to-2026-10-28" before that, and previously the un-abbreviated "-plus-" chain of the four,
#    then seven, labels, which no longer fits the schema's 128-character limit with seven). The 42
#    entries E63 added on 2026-10-29 follow, in the order each directory was scored, not merged
#    into that sort.
#    Since bench-2026-10-28 the file holds baseline-generic 1.0.0 twice per (model, domain), once per
#    run set that ran it, so every reader keys a cell on run_set as well (E63), and a skill entry is
#    compared against the baseline from its own run set, or, for a run set that ran none (cal1),
#    the latest baseline measured on or before its date. The first three run sets are held
#    in one file because the repository's rule is that no number appears anywhere that is not in a
#    committed results.json, and because holding 0.1.0 and 0.1.1 side by side is what stops the
#    calibration overwriting the failure it fixed. python -m bench.metrics score cannot span more
#    than one run directory in a call, so this concatenation is the one assembly step not performed
#    by a committed command. Compare entries by (skill, skill_version, model, domain, lane), not by
#    position: within a cell, build_results emits the lanes judged, overall, scripted, while the 78
#    entries committed before 2026-10-06 list them overall, judged, scripted. Checked 2026-10-06:
#    all 90 entries are equal by that key.

# 6. Confirm the published tables have not drifted from the committed numbers.
python -m bench.report table --results bench/results/results.json --check
```

**Reproducing the scripted lane with no API key.** The dominant contributor to the accessibility
figures is deterministic and needs no model. `bench/corpus/accessibility/accessibility-001.html` no
longer holds the bytes cal1 measured; E67 (accessibility expansion) changed those bytes on
2026-10-27, and the pre-fix bytes are kept at `bench/corpus/_frozen/v1/accessibility/` for exactly
this reason (see `bench/corpus/_frozen/README.md`). `python
skills/critique-accessibility/scripts/checks.py
bench/corpus/_frozen/v1/accessibility/accessibility-001.html` emits the same findings, byte for byte,
that the cal1 envelopes carry on the scripted lane, in 39 of 40 cases (the exception is in
[Limitations](#limitations)), with one further caveat: WCAG-1.3.5 post-dates cal1. Today's
`checks.py`, run against those frozen bytes, also reports two WCAG-1.3.5 findings per artifact, on
the shared builder's pre-fix email and phone fields, that no cal1 envelope carries, because
WCAG-1.3.5 did not exist when cal1 was measured.

**Reproducing the exact-truth-node probe (cut B).** Monkeypatch `bench.metrics.resolve_html.is_hit` to
`lambda doc, resolved, truth: (lambda t: t is not None and any(c == t for c in resolved.candidates))(
resolve_html._resolve_truth_node(doc, truth))` and call `bench.metrics.__main__.build_results` over
each run directory once before the patch and once after. It writes nothing. It reproduces every cut-B
figure published in
[ADR 0026](../../docs/internal/decisions/0026-location-level-re-examination-of-baseline-gates.md),
which is the check that it is measuring what that ADR measured.

**Judged-lane and scripted-lane columns are now in the committed file** and need no recipe. Since
`results_version` 1.2.0 every cell carries three entries, one per `lane`: `overall`, `judged` and
`scripted`. `overall` is the cut every published figure reports and is what this file meant before
1.2.0. Read a lane column by filtering `entries[]` on `lane`.

The lanes partition, and that is checked rather than assumed: judged claims plus scripted claims
equal overall claims in all 30 cells, while the ground-truth denominator is identical across all
three, since a lane filter that moved it would mean the filter had reached the manifest. Both
invariants are asserted in `bench/metrics/tests/test_cli.py` against this committed file.

What the split shows is worth reading before the pooled numbers. On `critique-clarity` / haiku the
scripted lane scores **0.853** precision against the judged lane's **0.11**, pooling to the published
0.382. The deterministic lane carries the precision; the judged lane is where the weak axis actually
is. No published figure moved when this landed: all 26 overall-lane entries are byte-identical to
the pre-1.2.0 file.

## Known issues in the measurement tooling

- **OPEN: the markdown scorer says two identical line ranges disagree (E110).** A location such as
  `lines 23-27` covers several paragraphs, and `self_match` in `bench/metrics/resolve_markdown.py`
  needs one side to name a single paragraph or both to name a section, so such a location does not
  match even itself.
  Consistency reads low where a model cites ranges. In `bench-2026-12-19` a repair would move
  `critique-argument` on haiku from 0.201 to 0.270 and `critique-clarity` on haiku from 0.323 to
  0.324, and no other cell's consistency. The published figures are unrepaired, because a rescore
  that moves them needs the maintainer's ruling.
- **OPEN: one `bench-2026-12-19` envelope cannot have come from the committed output bound.**
  `runs-dispatch-50547166143/critique-clarity/clarity-003/haiku-r3.json` shows two judged findings
  below severity 3 and no scripted one, and its summary reports three suppressed. Its four sibling
  repetitions each show three scripted findings below severity 3. When `rank_and_bound` suppresses
  scripted findings, it keeps three, so this output is impossible under it. The other 296
  envelopes in the run set pass the same check. Skill cells keep no transcript, so the cause cannot
  be read back. The envelope is scored as written, because a run directory is immutable evidence, and
  it is why `critique-clarity`'s scripted lane reads 0.950 on haiku instead of 1.000.
- **OPEN: three `critique-docs` haiku cells in `bench-2026-12-19` were refused.** In
  `runs-dispatch-50541635004`, `docs-001` r2 and r4 and `docs-002` r3 returned only scripted
  findings, the same pattern the entry below describes for `bench-2026-10-28`. This time each
  refused response is kept beside its envelope path as `.refused.txt`. The cell's consistency covers
  29 pairs instead of 40.

- **RESOLVED 2026-10-28: `merge.py` stringified a judged location written as an object.** It turned each prose field into text with `str()`, so `{"span": [28, 28]}` reached the envelope as its Python repr, contract-valid and unresolvable. In `bench-2026-10-28` it hit 13 of 47 `critique-argument` Haiku judged findings and 4 of 77 `critique-clarity` Haiku ones, and no other cell in any run set. The merge now fails such a finding with a message naming the prose form. The two affected runs, `runs-dispatch-40637244922` and `runs-dispatch-40645721512`, stay committed and unscored; `runs-dispatch-40735091318` and `runs-dispatch-40735130172` replaced them. **Re-verified 2026-10-29 with no model call.** Twelve `bench-2026-10-28` directories were measured under the old `merge.py`. A check of their judged findings flagged any `location`, `evidence`, `violation` or `fix` that is not a string, or that reads as a repr (it opens with `{` or `[`, or carries a `'key':` pair). It flagged 0 of their 768 judged findings. The same check flagged 13 and 4 findings in the two superseded directories, which is the positive control: a check that only asked "is it a string" would have passed them, because the old merge had already made them strings. Across every committed `runs*` directory, repr-shaped locations number 17 of 2,416 judged findings, all of them in those two directories.

- **OPEN: four Haiku skill cells in `bench-2026-10-28` returned no judged-lane finding at all.** Two each in `runs-dispatch-40660992326` (`critique-docs`) and `runs-dispatch-40699634145` (`critique-usability`). The harness refused them as incomplete runs, so those two cells score 18 of 20 skill envelopes. No raw output was kept for a failed skill cell, so the cause is unknown. Whether this is a pattern under E73's critic protocol needs the next Haiku run to say.
  - **What the dispatch logs add, read 2026-10-29.** The job logs of both GitHub Actions runs name the four refused repetitions. In `critique-docs` they are `docs-001` r4 (planted judged criterion `DIATAXIS-HOWTO-GOAL`) and `docs-002` r3 (`DIATAXIS-TUTORIAL-ACTION`). In `critique-usability` they are `usability-001` r2 (`NNG-H8`) and `usability-002` r1 (`NNG-H5-CONFIRM`). Each envelope was contract-valid and carried scripted findings only. Each sibling repetition of those four artifacts emitted at least one judged finding: one or two per `critique-docs` run, and one to five per `critique-usability` run. The logs print nothing else about the four repetitions.
  - **Why the cause cannot be read back.** An envelope records no signal that its judged lane ran, so "the critic judged and found nothing" and "the critic never judged" produce the same file. Since E73, `merge.py` runs the scripted lane itself, so a critic that skipped its judged pass still yields a valid scripted-only envelope, and that is the case the refusal exists to catch. `bench/run_bench.py` keeps a `.raw.txt` for baseline cells only, and keeps nothing for a refused skill cell.
  - **What the refusal costs if these were genuine misses.** Each of the four artifacts plants one defect under its skill's judged criteria, so a genuine miss scores zero recall on it. Refusing such a run removes a miss from the cell and raises its published recall slightly. That is the mirror image of the clean-artifact bias that the comment above the check in `bench/run_bench.py` describes and that the check was rewritten to avoid. Recording the refused envelope and the CLI's final output for a refused skill cell would let the next run tell the two causes apart.
  - **The harness now keeps that record, from 2026-10-29.** A skill cell that fails with a response in hand writes it to `<tier>-r<n>.json.refused.txt` beside the envelope path it never got. That covers a scripted-only refusal and a run that returned no envelope. The file opens with the refusal message, followed by the CLI's full output, narration included. Staging, plugin-copy and home-directory paths in it are replaced with placeholders. Its name ends in `.txt`, so `bench.metrics`, `contract/validate_envelopes.py` and `bench.variance`, which all discover envelopes by `*.json`, never read it. No committed run has one yet; the next Haiku dispatch will.
  - **From 2026-11-12, two more records.** A cell whose envelope fails contract validation now keeps its `.refused.txt` too ([E77](../../docs/internal/backlog/enhancements.md)); before, that one failure path kept nothing. Every skill cell also writes `<tier>-r<n>.json.attempts.txt`, holding how many CLI calls it made, up to the harness's budget of three ([E81](../../docs/internal/backlog/enhancements.md)), and the run prints a per-skill total. A first-attempt success and a third-attempt success used to produce the same files. The count covers the harness's own retries only; a rewrite inside one CLI call, such as the model fixing an envelope that `merge.py` rejected, is still invisible. Baseline cells record no count, because they have no retry loop. No committed run has either file yet.

- **RESOLVED 2026-10-28: two readers kept one baseline per `(model, domain)`.** `bench/report.py` and `bench/variance.py`'s `--committed` check keyed cells without `run_set`, so the baseline re-run in `bench-2026-10-28` overwrote p3's. Both now key on `run_set` (E63, first branch).

- **RESOLVED 2026-09-14: `results.json` can say which run set an entry came from.** Every entry carries `run_set` as of `results_version` 1.2.0. Before that the file held a single top-level identifier, and because the committed file concatenates two run sets that identifier was the invented string `p3-2026-07-31-plus-cal1-2026-08-01`, describing no directory that has ever existed. The top-level field is retained as a label for the file; the per-entry field is the authoritative answer.


Reported, not fixed. Each affects how far a reader should trust the surrounding claims.

- **RESOLVED 2026-09-14: `contract/validate_envelopes.py` reaches these files.** This entry used to
  report that the discovery glob sat one level too shallow, so the CI schema job was exercising no
  envelope at all. The validator now discovers run roots by a `runs*` glob and walks them, CI's
  `schema` job runs it as `npm run validate:envelopes`, and it reports **541 files valid**. Kept as a
  resolved entry rather than deleted, because the surrounding claims were written while it was true.
- **RESOLVED 2026-09-14: scoring `bench/results/runs` directly now reproduces `results.json`.** The
  steering envelopes used to share identity fields with the main grid and pool into
  `critique-clarity` / sonnet / clarity, taking it to 22 scored runs and 51 consistency pairs, and
  the exclusion was a step in the reproduction recipe rather than a property of the layout. This
  entry proposed its own fix, "a separate top-level directory for probe run sets would make the
  mistake impossible", and that is what was done: probes moved to `bench/results/probes/`, outside
  the `runs*` glob the scorer and the validator discover by. `contract/validate_envelopes.py` was
  widened to `runs*` **and** `probes*` in the same change, so probes kept their schema check while
  losing their ability to contaminate a scored cell. **Verified rather than asserted**: scoring
  `bench/results/runs` in place produced all 24 p3 entries byte-identical to the committed file.
- **RESOLVED 2026-09-14: path drift in the generated block.** `bench.report table` built the path a
  reader is told to edit out of `run_set`, naming a directory that has never existed, while its
  sibling `bench.report scoreboard` in the same module hardcoded the correct
  `bench/results/results.json`. One of two generators in one file was right. The `table` generator now
  emits the same literal path, and both blocks were regenerated.
- **`results.json` cannot say which run set an entry came from.** The schema carries one `run_set` for
  the whole file and sets `additionalProperties: false`, so a file holding two run sets has to name
  both in one identifier and rely on `skill_version` to separate the rows. That works here only
  because the calibration changed a version. Two run sets of the *same* skill version could not be
  told apart in this format at all. A per-entry `run_set` belongs in the v0.2 schema alongside the
  lane dimension that [ADR 0022](../../docs/internal/decisions/0022-consistency-floor-overall-lane-min-core.md)
  already flagged.
- **RESOLVED 2026-10-29: seven committed run directories fed no entry in `results.json`, against a
  rule that says every committed run set does.** `bench/README.md` states that `results.json`
  "carries every computed number for every committed run set". `runs-dispatch-31988100372/` (haiku,
  2026-08-17), `runs-dispatch-34917562578/` and `runs-dispatch-34917728793/` (sonnet, 2026-09-15), and
  four sonnet directories from 2026-10-14 (`runs-dispatch-38673834829/`, `runs-dispatch-38673837025/`,
  `runs-dispatch-38678419907/` and `runs-dispatch-38683363024/`) were committed and schema-checked on
  every CI run, and none of them was in it; their figures were quoted in prose in
  [ADR 0031](../../docs/internal/decisions/0031-fidelity-gate-acceptance-band.md), this file and the
  changelog instead. They stayed out deliberately, for this reason: each shared
  `(skill, skill_version, model, domain)` with a p3 entry, and the readers of this file keyed cells on
  that identity alone, so adding them would have put two entries on one key for the first time, the
  collision shape of the dropped-row entry below. Closing it needed every reader to key on `run_set`
  as well, and a ruling on which run set a published table shows. Tracked as
  [E63 (dispatch run sets into results.json)](../../docs/internal/backlog/enhancements.md).
  An eighth directory, `runs-dispatch-37091134037/` (both tiers, 2026-10-03), was already in it, the
  first dispatch run set to join, on 2026-10-06; no earlier entry was in the `forms` domain, so its 12
  entries collided with nothing, as "Provenance" explains. **Resolution.** E63's reader half, on
  2026-10-28, keyed every reader of `results.json` on `run_set` as well as the four-field identity.
  Its dispatch half, on 2026-10-29, pooled the seven directories as three run sets,
  `bench-2026-08-17`, `bench-2026-09-15` and `bench-2026-10-15` (the maintainer's ruling: every
  published table still shows every run set, as before). `results.json` grew from 174 entries to 216
  and `variance.json` from 232 bands to 288; the first 174 entries and all 232 original bands are
  unchanged. Every pooled row is a superseded skill version, so no shipped-version figure, scoreboard
  row, or verdict in this file moved.
- **`bench/report.py` used to drop a row silently.** Its baseline-comparison tables keyed each
  `(domain, model)` cell by skill name alone, so two entries for the same skill at different versions
  collided and whichever was inserted first vanished from the comparison without any error. It was
  fixed in this pass to key on `(skill, skill_version)` and to render a version column, which is why
  the generated tables changed shape. Had it not been fixed, publishing the calibration would have
  deleted the 0.1.0 failure row from the very table that recorded it.
