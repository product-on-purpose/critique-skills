---
title: scripts/lib
---

# scripts/lib

Shared helpers for the repo tooling in `scripts/`.

## Inventory

- `resolve-toolkit.mjs` - finds a local `agent-skills-toolkit` checkout for `check.mjs` and
  `gen-plugin-manifest.mjs` to invoke.
- `version-manifest.mjs` - the single enumeration of every version-bearing file in this repo,
  consumed by `check-release-versions.mjs` (the release guard) and `bump-version.mjs` (the
  version-bump tool, E98), so the two always agree about which files carry the version.
- `ci-gate.mjs` - parses `.github/workflows/ci.yml` and asserts that its `ci-ok` gate job depends on
  every other job in the file and still carries `if: always()`; consumed by
  `gen-plugin-manifest.mjs --check` (the "drift" job). Has no toolkit dependency, so it is
  unit-testable without a local `agent-skills-toolkit` checkout.
- `release-parity.mjs` - asserts that `.github/workflows/release.yml` re-runs every command in
  `ci.yml` except those of the jobs it names in `RELEASE_EXCLUDED_JOBS`, each with a reason;
  consumed by `gen-plugin-manifest.mjs --check` (the "drift" job). Has no toolkit dependency, so
  it is unit-testable without a local `agent-skills-toolkit` checkout.
- `contributing-jobs.mjs` - asserts that the backticked job names between `CONTRIBUTING.md`'s
  `<!-- ci-jobs:start -->` and `<!-- ci-jobs:end -->` markers are exactly the jobs `ci.yml`
  declares, apart from `ci-ok`; consumed by `gen-plugin-manifest.mjs --check` (the "drift" job).
  Has no toolkit dependency. Added by E101, because the list had drifted to 7 of 9 jobs.
- `gen-index-filter.mjs` - drops any INDEX.md bullet-list row (or link-plus-prose segment) whose
  linked path does not exist on disk; post-processes the toolkit gen-index generator's boilerplate
  sections in `gen-index.mjs`. Has no toolkit dependency, unlike `resolve-toolkit.mjs`'s consumers,
  so it is unit-testable without a local `agent-skills-toolkit` checkout.
