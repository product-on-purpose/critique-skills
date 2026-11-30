---
title: scripts/tests
---

# scripts/tests

Two test suites live here side by side: a pytest suite for the Python tooling in `scripts/`
(`skill-selftest.py`), and a `node --test` suite for the Node spine in `scripts/` (the release tag
guard, the version manifest, release-notes extraction, and the generators). `npm test` ->
`node --test` discovers every `*.test.mjs` file under the repo root by default, so nothing extra is
needed to wire these into `npm test` or the CI `unit-node` job; run `python -m pytest` for the
Python half.

## Inventory (Node, `*.test.mjs`)

- `audit.test.mjs` - the dependency audit's dated exceptions: an unexcused high advisory fails, an
  exception excuses only the advisory it names and gates again on its expiry date, a dependent
  package is not counted as a second advisory, and every committed exception lasts at most 31 days.
- `check-tag-on-main.test.mjs` - the tag-on-main release guard (E106), against a real temporary git
  repository with a `main` branch and an unmerged side branch, each tagged: the tag on `main` passes,
  the tip of `main` passes, the side-branch tag fails, the same tag passes once its branch is merged,
  and an unresolvable `main` or commit exits 2 rather than passing. Cases from an adversarial
  review: a tag named `origin/main` cannot stand in for the remote branch, the no-argument call
  `release.yml` makes fails on a detached checkout of an off-main tag, `--tag` fails when the
  checkout is not the tagged commit, an annotated tag is peeled, and a ref starting with `-` is
  refused rather than read as a git option.
- `check-release-versions.test.mjs` - the release tag-vs-manifest version guard: passes when every
  manifest, including the two prose-pinned files, agrees with the tag, fails (and still reports
  every file) when one disagrees, fails naming both prose files when they are stale, fails on a
  prose file whose two pins disagree with each other, ignores an `actions/checkout` `# vX.Y.Z`
  comment near a real prose pin, fails clearly when a listed JSON or prose file is missing, and the
  usage/`GITHUB_REF_NAME`-fallback paths.
- `bump-version.test.mjs` - the version-bump tool (E98), run against a temp copy of every manifest
  file: a real run moves every entry and each reads back as the new version; a dry run lists every
  entry and writes nothing; the contract version and `library.json`'s skill versions never move;
  only the version characters change, with CRLF line endings kept; an entry that cannot be rewritten
  means nothing is written; a write that fails part way restores the files already written; and
  malformed versions, unknown or misspelled flags (`--dryrun`), and `--root` with no directory are
  usage errors (exit 2), so a typo can never turn a dry run into a live bump.
- `version-manifest.test.mjs` - the single version-bearing-file enumeration: shape and completeness
  of `lib/version-manifest.mjs` (three JSON `pointer` entries, two prose `pattern` entries), every
  listed file resolvable on disk, `readEntryVersions()` returning exactly one version per entry
  against the real repo, a live check that the real repo's version-bearing files currently agree
  with each other, a `pattern` matching nothing throwing by name, and a `pattern` entry's two pins
  deduping when they agree or returning both distinct versions when they disagree.
- `extract-release-notes.test.mjs` - the `RELEASE-NOTES.md` section extractor: returns the right
  section, fails on a missing heading, fails when a heading has no content under it (including
  whitespace-only content), and the output-path/`GITHUB_REF_NAME`-fallback paths.
- `gen-readme-catalog.test.mjs` - the README skill-catalog generator's `checkCatalogDrift()` /
  `writeCatalog()` exports against an isolated fixture (drift detection, regeneration, missing
  markers), plus an unconditional smoke test of the real `--check` against this repo (this
  generator has no toolkit dependency).
- `gen-index.test.mjs` - the INDEX.md generator wrapper's `--check`: fails loudly when
  `agent-skills-toolkit` is not resolvable (isolated fixture, environment-independent), plus a
  smoke test - skipped when no toolkit is resolvable locally - that the real `--check`'s exit code
  agrees with its own `checkIndexDrift()` verdict.
- `gen-plugin-manifest.test.mjs` - the native-manifest generator wrapper's `--check` (the "drift" CI
  job's entry point): the same toolkit-not-found and toolkit-available smoke coverage as
  `gen-index.test.mjs`, checking all six of its documented check sections print and that its exit
  code is consistent with them. It now expects seven sections, the seventh being the CONTRIBUTING.md
  job list (E101).
- `release-parity.test.mjs` - `lib/release-parity.mjs`, the drift check's sixth section: the
  committed `release.yml` re-runs every `ci.yml` command outside the jobs it excludes by name, a
  release that drops one fails naming the command and its job, and an excluded job's command alone
  missing passes. Added by E29 (release.yml's re-run parity).
- `contributing-jobs.test.mjs` - `lib/contributing-jobs.mjs`, the drift check's seventh section:
  the committed `CONTRIBUTING.md` names every `ci.yml` job apart from `ci-ok`, and the check fails
  on a missing job, an extra name, or missing markers. Added by E101 (guard SECURITY.md and
  CONTRIBUTING.md claims), after CONTRIBUTING.md was found naming 7 of the 9 jobs.
- `gen-index.filter.test.mjs` - unit tests for `lib/gen-index-filter.mjs`'s `dropPhantomRows()`
  (the INDEX.md phantom-link filter); not part of this task's scope, documented here for inventory
  completeness only.
- `gen-site.test.mjs` - the docs-site content generator. Pure helpers (path normalization, the
  route and output-path mapping plus the invariant that the two agree, link resolution across its
  four outcomes, fence-aware link rewriting, frontmatter parsing and emission) and the `SKILL.md`
  parser (both rubric sources including one with `url: null`, both criterion lanes, intro
  extraction, and the loud failures on a missing frontmatter block or scalar). Live checks against
  the real repository: `buildRouteMap()` routes nothing from `docs/internal/`, the shipped skills
  carry exactly **61 scripted and 64 judged criteria**, every criterion ID is unique and matches the
  grammar read from the frozen contract schema, and every skill version agrees with `library.json`.
  The 61/64/125 figures are hard-coded on purpose: a criterion moves only by a deliberate, versioned
  change, so a break there is the correct alarm that the README's hand-typed lane-split sentence has
  gone stale. Plus `check-generated-untracked.mjs` exercised against an isolated temp git
  repository in all three states: not ignored, ignored, and force-tracked. Also the benchmark
  results reader: both count shapes (numerator/denominator and total_pairs), the clean-FP rate that
  is not a ratio, the active-version cut that excludes the baseline and every superseded version
  while leaving both in the dataset, the published floors (0.343 consistency, 0.159 precision, 7.6
  clean-FP, from the bench-2026-10-28 re-measure), the baseline's structural criterion-level zeros, and
  the emitted receipts page: one row per measured cell, the inlined dataset, and the static table
  preceding the enhancer so the page works with JavaScript off. The floor figures are hard-coded for
  the same reason as 42/54/96: results.json changes only by a deliberate evidence merge.
- `site-guards.test.mjs` - the three ported 14.11 docs-site guards and their aggregate, against tiny
  `dist` fixtures. Each guard's pass and fail paths, plus the four robustness rules that silently
  turn a guard into one that always passes: an existing-but-empty `dist`, a wrong base path (which
  must FAIL, proving the guard consumes the base), a single-quoted `href`, and importing a guard
  without it exiting the process. Also the edit-link guard's tracked-ness check: a target that exists
  on disk but is gitignored must fail, because an edit link points at GitHub where only tracked files
  exist.
- `check-stale-checkpoints.test.mjs` - the stale version-promise sweep: a past-due promise warns
  with path, line, phrase and both versions, a future one does not, "until version X" and a missing
  patch parse, an allowlisted phrase is excused wherever it sits in the file, an empty-reason entry
  is an error, an unused entry is reported, `--strict` exits 1 only on an unallowlisted finding, and
  a missing `library.json` exits 2.
- `check-readme-figures.test.mjs` - the front-door envelope-count guard: every figure shape it
  claims to cover (prose, the badge value, the badge alt text), the disagreement path, the
  refuse-on-an-empty-tree precondition, a missing document, and a live check that the shipped
  `README.md` and `ROADMAP.md` agree with the committed tree.
- `check-readme-links.test.mjs` - the README front-door guard: a site link naming a route the
  manifest does not carry must fail, doors that disagree with the landing cards must fail, a
  missing door table must fail, plus a live assertion that the real README and the real landing
  page currently agree. The first fixture is a real defect this guard caught on its first run: the
  applied README linked twice to `/conformance/`, a page W5 deliberately did not build.
- `helpers/proc.mjs` - spawns a script under test as a child process (`runNode()`). Several scripts
  above run unconditional top-level code, including `process.exit()`, on module load - see the
  file's own header comment for why importing them directly into the test runner is unsafe.
- `helpers/tmp.mjs` - creates an `mkdtemp` fixture directory registered for cleanup via the test's
  own `TestContext#after` (`tempDir()`), and copies a file or whole directory into it
  (`copyInto()` / `copyDirInto()`) so a script that resolves paths relative to its own file location
  can be exercised against crafted fixtures without ever touching the real repo.

## Inventory (Python)

- `__init__.py` - package marker so `scripts/tests/` resolves against the repository root.
- `test_skill_selftest.py`, `test_skills_conformance.py` - pytest suite for `skill-selftest.py` and
  the plugin's conformance surface.
- `test_smoke_cases.py` - asserts `smoke.py`'s CASES table names every installed skill, each with an
  artifact on disk, so a new skill cannot ship outside the CI `smoke` job.
- `test_shipped_code_claims.py` - holds SECURITY.md's "What runs, and where" claim to the code. It
  parses every shipped `.py` file under `skills/` and `contract/` (tests excluded) with `ast` and
  fails on an import of `subprocess` or a network module, a call to `eval`, `exec` or
  `__import__`, or an `os` function that starts a process. It also checks that the scan covers the
  validator and all seven scripted lanes, so it cannot pass vacuously, and that its detector catches
  each forbidden shape and ignores look-alikes in strings and comments. Added by E101.
