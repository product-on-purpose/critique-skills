# AGENTS.md

Agent navigation entrypoint for this plugin.

## What this is

`critique-skills` is an Advanced Skill Library Standard plugin (`tier: convergent` at v0.1.0) of
rubric-cited, machine-parseable critique skills: structured review of interfaces, documents, and
writing that reports measured, evidence-graded findings against a defect rubric instead of
freeform opinion. See `library.json` for the authoritative name, version, and tier.

## Canonical facts

- **Plugin identity and component index:** `library.json` (root). The single source of truth for
  name, version, tier, prefix, and the components inventory. `.claude-plugin/plugin.json` is
  generated from it; never hand-edit the generated file.
- **Decisions log (locked scope, naming, architecture choices):** `docs/internal/decisions/`
  (MADR-format ADRs) and, for the originating planning session, `_local/initial-plan/00-README.md`
  (gitignored, not part of the shipped repo).
- **Release plans:** `docs/internal/release-plans/`.
- **Change history:** `CHANGELOG.md` (full technical history) and `RELEASE-NOTES.md` (curated,
  user-facing summary); the two are kept distinct.
- **Human-facing overview:** `README.md`.

## Components

- **Skills:** `critique-accessibility` (v0.2.1, 27 of WCAG 2.2's 55 A and AA criteria after E67;
  calibrated at v0.1.1 after P3 measurement, see ADR 0027 and ADR 0028; 0.2.1 carries 0.2.0's
  measured figures under ADR 0044), `critique-argument`, `critique-clarity` and
  `critique-microcopy` (v0.1.2 each, carrying their 0.1.1 figures under ADR 0044, microcopy's by a
  recorded exception), `critique-docs`, `critique-forms`, `critique-usability` (v0.1.1 each, the
  first version measured with E73's merge step running the scripted lane itself) (all
  `skills/critique-*`, `active`).
  `critique-forms` was registered `experimental` until its ship verdict and moved to `active` on
  2026-10-06 (see [ADR 0036](docs/internal/decisions/0036-experimental-status-until-ship-verdict.md)
  and [ADR 0037](docs/internal/decisions/0037-critique-forms-ship-verdict.md)). A skill added after
  it follows the same path. The toy fixture at
  `skills/_template-fixture` is a scaffolding sample, not a shipped skill, and is deliberately not
  registered in `library.json`.
- **Subagents:** `critique-critic` (`agents/critique-critic.md`, v0.1.0, `active`, Claude-only) - the
  clean-context critic every `critique-<domain>` skill delegates to.
- **Workflows:** `critique-revision-loop` (`_workflows/critique-revision-loop.md`, v0.1.0, `active`,
  Claude-only) - N4 (the revision-loop chain): critique, dispositions, a stop-check, and a revision
  brief, then re-critique and compare on a second invocation. Its deterministic steps are
  `skills/_shared/revision_loop.py`. It never writes the artifact
  ([ADR 0040](docs/internal/decisions/0040-revision-loop-pauses-with-a-revision-brief.md)).
- **Chain contract:** `agents/_chain-permitted.yaml` permits the seven `critique-<domain>` to
  `critique-critic` edges. Each edge has an eval set in `evals/`, and
  `skills/_shared/tests/test_revision_loop_evals.py` executes every case.
- **Commands:** none yet.

## Checks

The gate is the single command a contributor or CI runs to validate this plugin against the
`agent-skills-toolkit` Standard. It wraps the toolkit rather than vendoring its checks (Pattern A);
see `docs/internal/decisions/` for the gate-wiring ADR.

```
node scripts/check.mjs [<plugin-path>] [--strict] [--mode local|published-verdict] [--profile <name>]
```

- `<plugin-path>` - defaults to this repo's root.
- `--strict` - grade against the full live Standard instead of the pinned `standard` version.
- `--mode local|published-verdict` - `published-verdict` clamps overridable findings to at least
  `warn`, for a verdict meant to be published as-is.
- `--profile <name>` - select a named severity profile from `askit.config.json`, if present.

Equivalent: `npm run check`.

Requires a local checkout of `agent-skills-toolkit` next to this repo, or `AGENT_SKILLS_TOOLKIT`
set to one:

```
git clone https://github.com/product-on-purpose/agent-skills-toolkit.git ../agent-skills-toolkit
```

Regenerate the native manifest from `library.json` after any manifest change:

```
node scripts/gen-plugin-manifest.mjs
```

Equivalent: `npm run gen`.

### CI (`.github/workflows/ci.yml`)

Every push and pull request against `main` runs nine jobs, each a single command with zero
validation logic in the workflow itself (Standard sec 4.1/4.4), except `audit`, which runs two:
the root tree and the site tree are separate dependency graphs and only one of them was ever
checked. Every command below is exactly what the workflow runs and reproduces the same result
locally. A tenth job, `ci-ok`, runs no command and
is described under the table. Node matrix: `22.12.0` and `24`. Python:
`3.12`. `unit-python` and `smoke` also run on `windows-latest` and on Python `3.14`, three legs each, because
the maintainer works on Windows and E84 (the Windows output crash) shipped past a Linux-only CI (E100). See `docs/internal/release-plans/plan_v0.1.0/S-07_ci-pipeline/spec.md` for the acceptance
criteria and `docs/internal/decisions/0011-gate-wiring-toolkit-wrapper.md` for the toolkit-checkout
prerequisite `npm run check` and `npm run gen -- --check` share.

| Job | Command |
|---|---|
| conformance | `npm run check` |
| unit-python | `python -m pytest` |
| unit-node | `npm test` |
| schema | `npm run validate:envelopes` |
| corpus | `python -m bench.generator verify --corpus bench/corpus` |
| drift | `npm run gen -- --check` |
| audit | `node scripts/audit.mjs`, then `node scripts/audit.mjs --prefix site` |
| smoke | `python scripts/smoke.py --expect no-deps`, then `python scripts/smoke.py --expect ready` |
| build-site | `node scripts/check-site.mjs` |

**`ci-ok` is the only check branch protection on `main` requires, and it is the one job in the
file that checks nothing about this repository.** It depends on the nine above and reports whether
they passed. It exists because every other job reports a matrix-expanded name (`conformance (Node
24)`), so requiring them directly means naming all eighteen, and bumping the Node matrix strands the
old names: branch protection waits forever for a context nothing emits, and every pull request
blocks on a check that cannot report. One stable name lets the matrix change without anyone
remembering to edit a setting that lives outside the repository. Two properties make it real rather
than decorative, and `npm run gen -- --check` fails if either lapses: it must depend on every job in
`ci.yml`, since a job missing from its `needs` is gated by nothing, and it must keep its job-level
`if: always()`, since without it GitHub skips the job when a dependency fails and branch protection
counts a skipped check as a passing one. See
[ADR 0033](docs/internal/decisions/0033-aggregate-ci-gate.md).

**`audit` is `npm audit --audit-level=high` with one addition: a dated exception list.**
`scripts/audit.mjs` fails on every high or critical advisory except one that
`scripts/audit-exceptions.json` names with a reason and an expiry date, and it fails again on that
date. It exists because an advisory with no fixed version anywhere (GHSA-ch52-4w7c-c8xp, in a
package Astro uses only at build time) failed every branch on 2026-10-02, and plain `npm audit` can
only be passed or failed as a whole. An exception lasts at most 31 days, which
`scripts/tests/audit.test.mjs` enforces, so keeping one longer takes a deliberate renewal. The list
has been empty since 2026-10-22, when `http-cache-semantics` 4.3.0 fixed that advisory; an empty
list is the normal state, not a missing file.

**`build-site` builds the documentation site and runs its guards without deploying anything.** It
runs the same recipe as `deploy-pages.yml` so a green pull request predicts a green deploy, which it
cannot do if the two builds diverge. `node scripts/check-site.mjs` runs the three ported link and
route validators plus the generated-tree guard against the built `site/dist`; run it locally after
`cd site && npm ci && npm run build`. `node scripts/check.mjs` also runs it when a built site is
present, and says so when one is not.

**`smoke` answers a question no other job asks: does this plugin run for someone who just installed
it?** Every other job installs dependencies before it runs anything, so none of them sees what
`/plugin install` delivers, which is a git clone and nothing else. That gap shipped a real defect:
`contract/validate.py` imported `jsonschema` at module load, `/plugin install` does not run `pip`,
and a fresh install answered step 2 of every skill's protocol with a raw traceback while 784 tests
passed and the gate was clean. The job asserts both user states in order on one runner, first with
no dependencies (every skill must fail naming the exact install command, with no traceback), then
with them (every skill must emit a usable envelope). Asserting only the second would have missed the
defect the job exists because of.

A command whose target does not exist yet (no bench results, no bench corpus) succeeds vacuously
with a message saying so, rather than failing on an artifact nobody has built yet; each script's
own docstring says which future effort replaces the vacuous path. `unit-node` (`npm test` ->
`node --test`) is not on that vacuous list: `scripts/tests/*.test.mjs` covers the release tag
guard, the version manifest, release-notes extraction, and a smoke test per generator `--check`
mode (`scripts/tests/README.md` has the current inventory).

`npm run gen -- --check` also fails when `README.md`'s skill-catalog table differs from
`library.json`; regenerate it with `npm run gen:catalog`. The hand-authored skill shelf above that
table is not generated, so a version move edits it by hand, along with its anchors.

`npm run gen -- --check` also enforces that every command in the table above appears in this file:
edit both together, or the `drift` job fails (S-07 CI-pipeline spec, AC-5). It holds
`CONTRIBUTING.md`'s prose list of CI jobs, between its `ci-jobs` markers, to `ci.yml` the same way,
so a new job means editing three places: `ci.yml`, this table and that list (E101).

`SECURITY.md`'s claim about what shipped code does is held to the code rather than trusted:
`scripts/tests/test_shipped_code_claims.py` fails if shipped code under `skills/` or `contract/`
imports `subprocess` or a network module or calls `eval` or `exec` (E101).

`node scripts/check.mjs` ends with a warning-only section, also `npm run check:stale`, that lists
any "until vX", "before vX" or "not before vX" phrase in ROADMAP.md, the ADRs, the release plans or
`docs/explanation/` whose version has already shipped (E107). It never fails the gate; `--strict`
does. Historical text goes in `scripts/stale-checkpoints-allowlist.json`, each entry with a reason.

### Bench (`.github/workflows/bench.yml`)

`workflow_dispatch` only; never runs on push or PR (judged-lane runs cost money and are
non-deterministic). Reproduce a dispatch locally:

```
python bench/run_bench.py --skills all --k 5 --tiers "" --dry-run
```

Drop `--dry-run` for a live run. **That needs no API key**, and you must not add one: the harness
reaches the model through the Claude Code CLI, which authenticates from a Claude subscription
([ADR 0030](docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md)). A live run
does need the `claude` CLI on `PATH`, and it always passes `--model` explicitly, because a benchmark
that inherits the caller's model measures nothing reproducible.

The CLI version is pinned for the same reason. `bench.yml` installs exactly `PINNED_CLI_VERSION`
from `bench/run_bench.py`, and `bench/tests/test_bench_workflow.py` fails if the two disagree. A
local run under a different version proceeds with a warning. Every live run writes
`harness-provenance.txt` into its `--out-dir` before the first model call, naming the CLI version
it ran under. To move the pin, change both places in one commit and say so in the next run set's
provenance note.

A live run never hands the CLI this working tree. Each skill cell loads a fresh copy of the plugin
without `bench/` or any `examples` directory, so the skill under test cannot read an answer key. A
cell that modifies or deletes a file in its copy fails. A run in which anything outside `--out-dir`
changed in the live tree fails before scoring
([ADR 0030](docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md), amended
2026-10-15).

Point every live run at a fresh `--out-dir`. `bench/results/runs*/` is immutable measurement
evidence; the harness refuses an `--out-dir` that already holds envelopes for exactly that reason.
`--out-dir` defaults to `bench/results/runs`, so a live run that omits it is refused:

```
python bench/run_bench.py --skills critique-clarity --k 5 --tiers "" --out-dir bench/results/runs-local
```

A dispatch names its own directory. `bench.yml` writes to `bench/results/runs-dispatch-<run id>`
unless its `out_dir` input says otherwise, which is what makes a live dispatch possible at all: it
passed no `--out-dir` until v0.1.6 and so exited at the immutability guard before its first model
call. `bench/tests/test_bench_workflow.py` holds that contract.

See `bench/README.md` for the corpus, metrics, and results design, and
`docs/explanation/the-benchmark-harness.md` for what the harness does step by step and which of its
steps touch a model at all.

### Variance and the fidelity gate's acceptance band

`bench/results/results.json` pools every k=5 repetition into one figure per cell, so no published
number carries a spread. `bench/results/variance.json` supplies it, and with it the threshold
[ADR 0030](docs/internal/decisions/0030-replace-the-api-key-in-the-bench-harness.md)'s fidelity gate
needs to be failable at all. Regenerate it from committed evidence, calling no model:

```
python -m bench.variance --corpus bench/corpus \
  --runs bench/results/runs --run-set p3-2026-07-31 \
  --runs bench/results/runs-cal1 --run-set cal1-2026-08-01 \
  --runs bench/results/runs-dispatch-37091134037 --run-set bench-2026-10-03 \
  --runs bench/results/runs-dispatch-40623563498 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40623584034 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40735091318 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40637267814 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40735130172 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40645745187 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40660992326 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40661025521 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40668193007 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40668223537 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40684489740 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40684518580 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40699634145 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-40699671343 --run-set bench-2026-10-28 \
  --runs bench/results/runs-dispatch-31988100372 --run-set bench-2026-08-17 \
  --runs bench/results/runs-dispatch-34917562578 --run-set bench-2026-09-15 \
  --runs bench/results/runs-dispatch-34917728793 --run-set bench-2026-09-15 \
  --runs bench/results/runs-dispatch-38673834829 --run-set bench-2026-10-15 \
  --runs bench/results/runs-dispatch-38673837025 --run-set bench-2026-10-15 \
  --runs bench/results/runs-dispatch-38678419907 --run-set bench-2026-10-15 \
  --runs bench/results/runs-dispatch-38683363024 --run-set bench-2026-10-15 \
  --runs bench/results/runs-dispatch-50541635004 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50541643652 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50547155994 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50547166143 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50555851146 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50566189200 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50569329639 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50571389812 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50575842363 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50580992136 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50586263142 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50588022099 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50592151311 --run-set bench-2026-12-19 \
  --runs bench/results/runs-dispatch-50595255958 --run-set bench-2026-12-19 \
  --committed bench/results/results.json --out bench/results/variance.json
```

`--committed` is what makes the output trustworthy: the command refuses to emit a band unless
pooling every repetition reproduces `results.json` exactly, and refuses equally if no cell matched
anything at all. Omitting it produces an unverified file and says so.

Add a run set to this command when its entries join `results.json`. One run set can span several
dispatch directories under one label, as `bench-2026-10-28` and `bench-2026-12-19` each span
fourteen (one per skill per tier), because each directory holds distinct cells. Two directories from that re-measure are deliberately
absent: `runs-dispatch-40637244922` and `runs-dispatch-40645721512`, the first `critique-argument`
and `critique-clarity` Haiku runs, superseded after a `merge.py` defect (see
`bench/results/README.md`). Since variance version 1.1.0,
each cell-metric draws from its own seeded random stream, so adding a run set adds bands and moves
no existing one.

The gate specification, the measured bands, and what they do not cover are in
[ADR 0031](docs/internal/decisions/0031-fidelity-gate-acceptance-band.md). Two results worth knowing
before planning any re-run: **haiku's bands are 2.3x wider than sonnet's**, so the cheap tier is the
weak test, and **consistency cannot be banded by this method**, so neither consistency floor has
an uncertainty estimate (0.409 on sonnet and 0.323 on haiku, per
[ADR 0038](docs/internal/decisions/0038-consistency-threshold-v2-per-tier-floors.md), amended
2026-12-20). `critique-argument` on haiku reads 0.201, 0.122 below its floor, which blocks no
release because argument is a stretch skill.

### Release (`.github/workflows/release.yml`)

Triggered by pushing a tag matching `v*`. Before anything else, it fails unless the tagged commit
is already on `main` (E106), so a tag pushed from an unmerged branch publishes nothing. The checkout
uses `fetch-depth: 0`, because a shallow checkout has no history to test that against. Reproduce
the guard locally, after `git fetch origin`:

```
node scripts/check-tag-on-main.mjs v0.3.0
```

The guard catches a tag pushed by mistake. It cannot stop someone with push rights who means to
bypass it, because a tag runs the `release.yml` of its own commit, and it cannot stop `main` or a
tag moving after it runs. Those need repository rulesets restricting who may create `v*` tags,
which are settings the maintainer owns.

It then re-runs every command in the CI table above except
`build-site`'s. A release publishes no site, and `deploy-pages.yml` already builds and guards the site
from `main` with that job's recipe. `smoke` runs first, before any `pip install`, because its first
assertion is the state a new user is in. The workflow then guards
that the tag equals every version-bearing manifest, listed once in
`scripts/lib/version-manifest.mjs` so the guard and the version-bump tool cannot drift apart.
That list covers three JSON files and two prose pages that pin the plugin version inline
(`docs/how-to/gate-in-ci.md`, `examples/recipes/gate-in-ci.md`), the gap PR 102 (the E53 gate
recipe) recorded. Move every one of them in a release PR with the bump tool (E98), then regenerate
`INDEX.md`, which shows the version:

```
node scripts/bump-version.mjs 0.3.1 --dry-run
```

Drop `--dry-run` to write, then run `npm run gen`. Reproduce the guard locally against the tag you
are about to push:

```
node scripts/check-release-versions.mjs v0.1.0
```

It then extracts that version's `RELEASE-NOTES.md` section into the release body, failing clearly if
the section is missing or empty rather than publishing the whole changelog. Reproduce locally:

```
node scripts/extract-release-notes.mjs v0.1.0
```

<!-- More checks land here as later phases add them (skills, evals, docs generation). Append new
     commands below this line; do not reorder the gate command above. -->
