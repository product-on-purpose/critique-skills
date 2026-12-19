# 0044 - Carry a version's scores forward when the benchmark sees no change

## TL;DR
- **Decision:** A skill version may show the figures measured on an earlier version, without a paid
  re-measure, when nothing the benchmark sees has changed. Two conditions define that:
  1. **The scripted lane's output is identical** on every document the earlier version's figures
     were scored on.
  2. **Nothing the model is given has changed:** the skill's `SKILL.md` apart from its `version`
     line, its `references/`, and `agents/critique-critic.md`.

  The carried figures are always labelled with the version they were measured on.
- **First use:** E82, E85 and E86 ship with patch version moves and carried figures. E80, which
  changes what every skill shows, waits for a re-measure that it would actually inform.
- **Ruled:** by the maintainer on 2026-12-18, as option E of Gate G2 in the
  [v0.4.0 plan](../release-plans/plan_v0.4.0/plan.md).
- **Status:** Accepted (2026-12-18).

- **Status:** Accepted
- **Date:** 2026-12-18
- **Deciders:** Jonathan Prisant (the ruling). Drafted by Claude from the held PRs' corpus
  comparisons, `scripts/gen-site.mjs`'s version filters, and the fingerprints recorded below.

## Builds on

- [0023 - v0.1.0 measurement basis](0023-v0.1.0-measurement-basis-two-pinned-tiers-k5.md), which
  ties every published figure to the pinned models, k=5, and a version.
- [0041 - The merge step runs the scripted lane itself](0041-merge-runs-the-scripted-lane-itself.md),
  which makes the scripted lane in every scored envelope the skill's own `checks.py` output. That is
  what lets condition 1 be checked without a model.
- The v0.4.0 plan's rule that "a change to what a shipped skill reports needs a version move", and
  that a version move needs new results because `scripts/gen-site.mjs` shows only active-version
  figures. This ADR amends the second half of that rule. The first half, the version move, is
  unchanged.

## Context

Three fixes were built and held for a shared paid re-measure (Gate G2):
- E82: non-prose markdown read as prose ([PR 199](https://github.com/product-on-purpose/critique-skills/pull/199)).
- E85: a `background:` shorthand holding `var()` ([PR 150](https://github.com/product-on-purpose/critique-skills/pull/150)).
- E86: microcopy grading out-of-format input ([PR 195](https://github.com/product-on-purpose/critique-skills/pull/195)).

Each changes what a skill reports on real input, so each moves a version. None changes what the
skill reports on the benchmark's documents, because none of those documents holds a table, a CSS
variable or an out-of-format message. A re-measure of those three skills would reproduce the same
scripted output, plus the run-to-run variance of the model. It would cost about 12 hours of
dispatches, by E96's estimate, and inform nothing.

E80 is different. It changes which findings every skill's envelope shows, which is exactly what the
benchmark scores. Its re-measure would carry information.

## Decision

1. **A version may carry the figures forward** from the most recent version measured before it,
   when both conditions in the TL;DR hold. It still moves its version number, so a version still
   names one behaviour.
2. **The figures are never copied or rewritten.** `bench/results/results.json` and every envelope
   stay exactly as measured. `bench/carried-forward.json` maps the active version to the measured
   one, and readers apply that mapping when they display figures. Every carried figure is labelled
   with its measured version.
3. **Each entry is checked on every CI run.** `bench/tests/test_carried_forward.py` checks these
   things for every entry:
   - It recomputes the scripted lane's fingerprint on the measured documents and compares it with
     the recorded one. The documents are found by the `run.artifact_sha256` values in the committed
     envelopes, and each hash is located in the live or frozen corpus. The fingerprint covers both
     the raw findings, which the merge step pools with the judged lane, and what the output bound
     keeps of them, which `checks.py` prints.
   - It hashes what the model is given and compares that with the recorded value.
   - It hashes the shared scoring pipeline, `skills/_shared/merge.py`, `envelope.py` and
     `findings.py`, and compares that with the recorded value. A change there can move a scored
     figure without moving any skill's own output. E80's lane slots are one: on 2026-12-18 its
     branch fails this check while passing the other two.
   - It checks that the entry names the active version.

   If a later change alters any fingerprint, the test fails. The version then needs a re-measure,
   or the entry has to go.
4. **An exception is recorded, never implied.** Where the maintainer accepts a change to what the
   model is given, the entry carries an `exception` field saying what changed and why it was
   accepted. The displayed label then reads "carried by exception".

## The first entries

| Skill | Active version | Measured version | Fingerprint on measured documents | Exception |
|---|---|---|---|---|
| `critique-accessibility` | 0.2.1 | 0.2.0 | identical on all 5 | none |
| `critique-argument` | 0.1.2 | 0.1.1 | identical on all 3 | none |
| `critique-clarity` | 0.1.2 | 0.1.1 | identical on all 4 | none |
| `critique-microcopy` | 0.1.2 | 0.1.1 | identical on all 4 | E86 adds one paragraph to `SKILL.md` |

The scripted fingerprints were computed on 2026-12-18 twice: once with `main`'s code at
`a9f019a`, and once with each fix's branch code. The two agreed for every skill. The bounded
output and the pipeline fingerprint were added the same day, after the merges, and recorded from
`main` at `5b631a4`, where no fix had touched the pipeline files.

**E86's exception, accepted on 2026-12-18.** E86 adds a paragraph to `critique-microcopy`'s
`SKILL.md`. The paragraph tells the model to report an input that is in neither microcopy format
instead of grading it. The model reads that paragraph on every run, so condition 2 does not hold.
On the benchmark's documents the paragraph's trigger never fires: E86's corpus comparison found 0
of 8 documents classed as unreadable. The maintainer accepted the carry with that caveat stated.

## What the guard does not see

- **Pipeline changes made before the carry.** The pipeline fingerprint is recorded on the carry
  date, so it guards from then on. Between the 2026-10-28 measurement and the first carry, three
  changes touched those files without a re-measure: E84 (UTF-8 output on a Windows pipe), E88
  (UTF-16 input) and the contract 1.1.0 build. Every skill's published figures already rest on
  those changes moving no scored output, carried or not, and a carried version inherits that
  premise unchanged.
- **The judged lane's run-to-run variance.** A re-measure would draw new samples from the model,
  and its figures would move within the bands in `bench/results/variance.json`. A carry keeps the
  measured sample. That is the point of it, not a gap.
- **A change to the scoring code itself.** A change under `bench/metrics/` rescores every skill,
  carried or not, and is a rescore decision of its own.

## Consequences

- **`metadata.chain` waits for the next measured version move.** The 2026-11-13 D6 ruling kept the
  key out of skill frontmatter because `critique-critic` reads `SKILL.md` in full, so adding it
  changes what the model is given. Under this ADR, adding it now would break condition 2 for every
  carried skill. The v0.4.0 plan's step that lands it "with each version move" now means "with the
  next measured one".
- **A carried version inherits the measured version's limits.** That covers the documents, the
  pinned models and the run set the figures came from. The site says which version measured them,
  so a reader can find those limits.
- **E80 stays held.** [PR 194](https://github.com/product-on-purpose/critique-skills/pull/194) waits
  for the re-measure it needs, which is now Gate G2's only purpose.
- **Carrying twice in a row is allowed, but the label must name the measured version.** It must
  never name the version the figures were carried from.

## What this does not decide

- When E80's re-measure runs. That is still Gate G2, and it needs the maintainer's go.
- Whether to cut a release carrying these versions. That needs the maintainer's yes to tag.
