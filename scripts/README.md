---
title: scripts
---

# scripts

Repo tooling: the conformance gate wrapper, the manifest and README generators and their drift
checks, the release version guard and notes extractor, the per-skill template self-test, and their
shared library.

## Inventory

- `check.mjs` - the conformance gate entry point; wraps the toolkit's checks.
- `gen-plugin-manifest.mjs` - regenerates `.claude-plugin/plugin.json` from `library.json`; under
  `--check`, the CI "drift" job's entry point instead.
- `gen-readme-catalog.mjs` - regenerates `README.md`'s skill-catalog table from `library.json` and
  each shipped skill's own `SKILL.md` frontmatter; `--check` compares instead of writing, and `npm run gen -- --check` runs that comparison. The
  README's scoreboard has its own generator, `python -m bench.report scoreboard`, and the results
  table `python -m bench.report table` (see
  `bench/README.md`, "Results"); this script does not touch it.
- `gen-index.mjs` - regenerates the navigational `INDEX.md` from `library.json` plus component
  frontmatter; `--check` compares instead of writing. `gen-plugin-manifest.mjs` folds this in under
  `npm run gen` and its `--check` drift mode, so it is rarely invoked standalone.
- `check-release-versions.mjs` - the release tag-vs-manifest version guard; the CI "release" job's
  entry point.
- `bump-version.mjs` - moves the plugin version in every file `lib/version-manifest.mjs` lists, the
  same list the release guard reads: `node scripts/bump-version.mjs 0.3.1 --dry-run` prints the plan,
  and without `--dry-run` it writes. It edits text in place, so formatting and line endings survive,
  and it never touches the contract version or a skill's version. Run `npm run gen` afterwards,
  because the generated `INDEX.md` shows the version. Added by E98.
- `check-tag-on-main.mjs` - the release guard that the tagged commit is an ancestor of (or equal
  to) `refs/remotes/origin/main`, and with `--tag` that the checkout is that tag's commit.
  `release.yml` runs it first, before the suite. It exits 1 when the commit is not on `main`, and 2
  when git cannot resolve a ref, so a missing `origin/main` fails the release instead of passing
  it. Added by E106.
- `audit.mjs` - the CI "audit" job's entry point: `npm audit` at high severity for one tree (the root,
  or `--prefix site`), except advisories `audit-exceptions.json` excuses with a reason and an expiry
  date. An exception that has expired gates again.
- `audit-exceptions.json` - the dated exceptions `audit.mjs` reads: each names one advisory by GHSA
  id, the tree it applies to, why it cannot apply here, and when it expires (at most 31 days on).
- `extract-release-notes.mjs` - pulls one version's section out of `RELEASE-NOTES.md` for the GitHub
  release body.
- `skill-selftest.py` - validates one `skills/critique-<domain>/` directory against the S-04 skill
  template; see `docs/internal/skill-template.md`, "Self-test".
- `run-joint-routing.py` - the scorer for `evals/joint-routing.eval.json`. Loads this repo as a
  plugin with `claude --plugin-dir`, so all six skill descriptions are in context exactly as they
  are for a user, then puts one query at a time to a pinned model and records which skill comes
  back. Forced choice, `--k` repeats per query with the modal answer scored, because routing is
  stochastic. Run by hand; not in CI, because it calls a live model.
- `smoke.py` - the does-it-actually-run check, and the CI "smoke" job's entry point. Runs every
  skill's scripted lane on a real committed artifact and asserts the outcome for the environment:
  `--expect no-deps` (a fresh install, where each skill must fail naming the exact install command
  and printing no traceback) or `--expect ready` (dependencies installed, where each must emit a
  usable envelope). Stdlib only, because it has to run in the environment where the third-party
  dependency is missing.
- `site-base.mjs` - the one place the docs site's published base path (`/critique-skills`) is
  written down, exported as `BASE`. Not a runnable script: `site/astro.config.mjs` imports it, and
  the site's link and route guards will import the same value, so the build and the checks cannot
  disagree about where the site lives. See
  `docs/internal/decisions/0032-astro-site-conformance-position.md`.
- `gen-site.mjs` - generates the docs site's content tree: reads the four publishable Diataxis
  quadrants under `docs/` and writes a Starlight-shaped copy into `site/src/content/docs/`, with
  explicit frontmatter and every markdown link resolved at generation time (a published page
  becomes a site route, anything else in the repo becomes a GitHub URL). `docs/internal/` is never
  routed. Called by `site/astro.config.mjs` at config load, so every astro entrypoint regenerates.
- `check-generated-untracked.mjs` - asserts that every file `gen-site.mjs` emits is gitignored and
  untracked, which is what keeps the gitignored-and-rebuilt model from failing silently when a new
  emit directory is added.
- `check-site.mjs` - the one command that runs every docs-site guard against a built `site/dist`:
  the three ported 14.11 validators below plus `check-generated-untracked.mjs`. `check.mjs` runs it
  when a built site is present, and both CI jobs call it directly.
- `check-rendered-links.mjs` - the browser-broken-link guard. Resolves every intra-site href against
  the page's real served URL and asserts the target exists in `dist`, with fragments checked against
  the target page's element ids. A filesystem-correct link can still 404 in a browser, because pages
  build to `slug/index.html` and are served one URL level deeper than their source.
- `check-route-parity.mjs` - the guard against silently removing a published route. Diffs the built
  route set against `route-manifest.txt` and fails when a baseline route disappears; added routes are
  allowed. Run with `--update` to rewrite the baseline after an intentional removal.
- `verify-edit-links.mjs` - asserts every "Edit page" link in the built site points at a file that
  really exists, and fails when the total count collapses. This site is generator-heavy and
  Starlight's `editUrl` auto-derivation resolves to the gitignored generated tree, so this is the
  guard that keeps every generated page's explicit `editUrl` honest.
- `check-readme-links.mjs` - the guard on the README's front-door contract with the site: every
  documentation-site link in `README.md` must name a route in `route-manifest.txt`, and the README's
  three door labels must match the three `<Card title>` values on the site's landing page. Runs
  UNCONDITIONALLY from `check.mjs`, unlike the guards above, because it compares tracked files
  against a tracked manifest and needs no build.
- `check-readme-figures.mjs` - the guard on every hand-typed run-envelope count in `README.md` and
  `ROADMAP.md`, including both halves of the shields.io badge. It counts the committed envelopes on
  disk and fails when any typed figure disagrees. Written because the scoreboard block beside these
  figures is generated and drift-checked while the figures themselves were hand-typed, and six of
  them said 502 while the tree held 541. Runs UNCONDITIONALLY from `check.mjs`, for the same reason
  as the link guard above: tracked prose against a tracked tree, no build needed.
- `check-stale-checkpoints.mjs` - the sweep for version promises that are past due. Scans
  `ROADMAP.md`, the ADRs, the release plans and `docs/explanation/` for "until vX.Y", "before vX.Y"
  and "not before vX.Y" (also "until version X.Y") and warns when the named version is at or below
  the `version` in `library.json`. A WARNING, not a gate: it exits 0 unless `--strict` is passed,
  and `check.mjs` runs it as a non-fatal step. Run it alone with `npm run check:stale`. Historical
  text that names a past version legitimately is excused in `stale-checkpoints-allowlist.json`, one
  `{path, match, reason}` entry each, keyed on the phrase rather than a line number; an empty reason
  is an error and an entry that matches nothing is reported as unused. Limit: it reads line by
  line, so a phrase wrapped across two lines is missed.
- `stale-checkpoints-allowlist.json` - the excused phrases `check-stale-checkpoints.mjs` reads: each
  entry names one file, the exact phrase, and the reason the phrase is historical rather than a
  broken promise. It held three entries when E107 shipped.
- `route-manifest.txt` - the committed baseline `check-route-parity.mjs` diffs against: one line per
  built route. Regenerate with `node scripts/check-route-parity.mjs --update` and commit it in the
  same change as the route removal that made it necessary, with the reason in the message.
- `lib/` - shared helpers used by the scripts above.
- `tests/` - two suites: `node --test` coverage for the Node spine above, and the pytest suite for
  the Python tooling here (`skill-selftest.py`); see `tests/README.md` for the inventory.
- `__init__.py` - package marker so `scripts/` resolves against the repository root.
