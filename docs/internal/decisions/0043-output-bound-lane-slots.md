# 0043 - The output bound gives each lane its own slots below severity 3

## TL;DR
- **Decision:** below severity 3, the five output-bound slots are split by lane. Scripted
  findings fill at most three, ranked as before. Judged findings fill the rest, and they may also
  take scripted slots the scripted lane leaves empty. Spare judged slots never pass back to the
  scripted lane. Every severity 3 and 4 finding is still kept, and "at most five below severity 3"
  still holds, so contract rule 8 does not change.
- **Ruled:** by the maintainer on 2026-11-26, as E80 option C. Built 2026-11-30 in
  `skills/_shared/envelope.py` (`rank_and_bound`, `SCRIPTED_SLOTS_BELOW_SEVERITY_3 = 3`).
- **Status:** Accepted and measured. The paid re-measure ran on 2026-12-19 and 2026-12-20 as run
  set `bench-2026-12-19`, every skill's version moved with it, and the maintainer ruled on
  2026-12-20 to merge it as measured. The scripted lane reads 1.000 consistency in 13 of 14
  cells; the exception is one `critique-clarity` haiku envelope the committed bound cannot have
  produced (see ADR 0038's 2026-12-20 amendment).

- **Status:** Accepted
- **Date:** ruled 2026-11-26, built and recorded 2026-11-30, open questions ruled 2026-12-14,
  measured 2026-12-20
- **Deciders:** Jonathan Prisant (the ruling). Drafted by Claude from the E80 backlog entry, the
  walk record of 2026-11-26, and `skills/_shared/envelope.py` on `main` at `f46b532`.

## Builds on

- [E80 (output-bound ranking)](../backlog/enhancements.md), which this ADR records the ruling and
  build for.
- [0038 - Consistency threshold v2, per-tier floors](0038-consistency-threshold-v2-per-tier-floors.md),
  whose 2026-10-30 amendment attributes the scripted lane's shortfall below 1.000 to this bound
  and leaves the question undecided.
- [E54 (cross-library composition)](../backlog/enhancements.md), whose live run is the reverse
  failure: 68 scripted findings filled every slot, so the envelope showed no judged finding.

## Context

Before this decision the bound ranked every finding below severity 3 by severity, criterion and
location, with no lane term, and kept the first five. That fails in two directions.

1. **A judged finding can displace a scripted one.** Judged findings vary between repetitions, so
   which scripted findings survive the bound varied too. The scripted lane is deterministic, and
   its measured consistency was below 1.000 only because of the bound (ADR 0038's amendment).
2. **Scripted findings can hide every judged one.** In E54's live run, the five slots all went to
   scripted findings, and the envelope did not say which lane was suppressed.

## Options the ruling weighed

- **A. Keep the lane-blind rule.** Fixes neither failure.
- **B. Rank scripted ahead of judged.** Makes the scripted lane deterministic, but guarantees E54's
  failure on any run with five or more scripted findings below severity 3.
- **C. Lane slots (chosen).** Fixes both. Scripted findings are always the same three, whatever the
  judged lane did, and judged findings always get at least two.

## Consequences

- **Determinism.** The emitted scripted set depends only on the scripted findings.
  `skills/_shared/tests/test_envelope.py` holds this by varying the judged count from 0 to 10.
- **A standalone scripted run shows at most three below severity 3.** The other two slots stay
  empty. This follows the ruling as written: spare judged slots never pass to the scripted lane,
  and a scripted run has no judged lane to take them. The gate is unaffected, because
  `summary.by_severity` counts everything found, and `summary.suppressed_count` reports the rest.
  This reading was not discussed in the 2026-11-26 walk; the maintainer confirmed it on
  2026-12-14 (see Rulings on the open questions).
- **Measured recall can fall by construction.** Measured on `main` at `f46b532` with no model call,
  five corpus artifacts carry more than three scripted findings below severity 3. Under three
  scripted slots, 7 planted defects the scripted lane detects today are no longer emitted:
  `WCAG-2.5.3` in accessibility-001, `PLAIN-HEADINGS` and `PLAIN-JARGON` in clarity-001,
  `PLAIN-PARAGRAPH` and `PLAIN-PRONOUNS` in clarity-002, `FORMS-SPLIT-ENTITY` in forms-003, and
  `NNG-EM-TIMING` in microcopy-001. The corpus generator budgets for five below-severity-3 slots
  (`bench/generator/domains/clarity.py`, "Output bound budget"). A re-measure that ships this
  bound would report those as misses, which is a corpus-budget effect, not a skill regression.
  The maintainer ruled on 2026-12-14 to re-plan these artifacts before the re-measure (see
  Rulings on the open questions).
- **Committed example envelopes predate the rule.** Nine of them hold more than three scripted
  findings below severity 3. That covers six goldens: accessibility golden-01, clarity golden-01,
  forms golden-01, 03 and 05, and microcopy golden-01. It also covers `examples/forms/envelope.json`,
  `examples/microcopy/envelope.json`, and the recorded live run
  `examples/recipes/cross-library-prd/envelope.json`. Goldens are contract-validated, not compared
  with live output, so no test fails. The live run is evidence and stays as recorded. The others
  are regenerated when this build merges, after the other held skill fixes add their own goldens.

## Rulings on the open questions (2026-12-14)

The maintainer ruled both questions this build left open on 2026-12-14. The walk record is
`_local/decisions/2026-12-14_walk_e80-lane-slot-rulings.md` (local only).

1. **A standalone scripted run keeps three slots (option A).** One rule holds for every run, so a
   merged envelope's scripted findings equal the standalone envelope's. Five was not a free choice:
   `rank_and_bound` sees only the findings list, so it cannot tell a run with no judged lane from a
   judged lane that found nothing below severity 3. Five would need a run-type flag; without one, a
   merged run would flip between five and three scripted findings across repetitions. This affects
   9 of 49 standalone envelopes, as measured on `main` at `f46b532` on 2026-11-30.
2. **The corpus is re-planned (option A), with two new clarity artifacts.** No planted defect may be
   unemittable by construction. Clarity could not meet that in place: it has 13 scripted plants below
   severity 3 and only 9 slots across its three seeded artifacts. So the maintainer ruled a second
   time, the same day, to add `clarity-005` and `clarity-006` rather than drop a plant. The seven
   plants moved as follows. `WCAG-2.5.3` went to accessibility-003, `FORMS-SPLIT-ENTITY` to
   forms-002, and `NNG-EM-TIMING` to microcopy-003. `PLAIN-HEADINGS` and `PLAIN-JARGON` went to
   clarity-005, and `PLAIN-PARAGRAPH` and `PLAIN-PRONOUNS` to clarity-006. Every criterion is still
   planted once, and the corpus grows from 28 to 30 scored artifacts.
   Eight artifacts changed bytes. Following the E67 (accessibility expansion) precedent, their old
   bytes are frozen under `bench/corpus/_frozen/v2/`, and 359 committed envelopes bind to them. The
   budget is now `bench/tests/test_corpus_output_budget.py`, which runs each skill's scripted lane on
   every live artifact. The re-plan calls no model and is PR 210, which lands before Gate G2. Its
   costs are threefold. The changed and new artifacts start new cells rather than pooling with
   earlier run sets. The generic baseline needs re-running on them in P3. And P3 measures two more
   clarity artifacts.

The seven defects and five artifacts named under Consequences were re-derived on 2026-12-14 on
`main` at `69abb7b`, and again with the held E82, E85 and E86 checks. All four measurements agree.

## What this decision does not cover

- The 3-and-2 split is unmeasured. The re-measure is its test, against ADR 0038's floors.
- Contract rule 8 still says "at most five below severity 3". No lane rule is added to the
  validator, because the committed bench envelopes legitimately hold five scripted findings.
