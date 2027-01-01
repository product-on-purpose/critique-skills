// what-it-is:   unit tests for the Astro Starlight site content generator and its untracked guard
// what-it-does: (1) exercises the pure helpers of scripts/gen-site.mjs by importing them directly
//               (path normalization, the route and output-path mapping and the invariant between
//               them, link resolution across all four outcomes, fence-aware link rewriting,
//               frontmatter parsing and emission); (2) smoke-tests buildRouteMap() against the
//               real repo, which is what would catch docs/internal/ becoming routable; (3) runs
//               scripts/check-generated-untracked.mjs against an isolated temp git repository in
//               both its failing and passing states
// why:          the link resolver is the load-bearing piece of site plan decision 2.3 (rewrite at
//               generation time, no remark plugin) and it is a pure function, so it is both the
//               likeliest place for a bug and the cheapest place to test one. The route/output
//               invariant has already failed once in development: a slug override moved the route
//               while leaving the file where it was, which emits links to a page that does not
//               exist and is invisible until something crawls the built dist
// used-by:      "npm test" (node --test), .github/workflows/ci.yml's unit-node job
import { test } from "node:test";
import assert from "node:assert/strict";
import { writeFileSync, mkdirSync, readFileSync, existsSync } from "node:fs";
import { resolve, dirname, basename } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { runNode } from "./helpers/proc.mjs";
import { tempDir, copyInto } from "./helpers/tmp.mjs";
import {
  QUADRANTS,
  SLUG_OVERRIDES,
  CRITERIA_ROUTE,
  RECEIPTS_ROUTE,
  EXTRA_ROUTES,
  generate,
  loadResults,
  activeCut,
  scoreVersions,
  carryFor,
  loadCarried,
  isBaseline,
  tierOf,
  countText,
  valueText,
  escapeHtml,
  exampleRoutes,
  criterionPattern,
  parseSkill,
  extractIntro,
  loadSkills,
  normalizePosix,
  parseFrontmatter,
  stripLeadingH1,
  yamlString,
  emitFrontmatter,
  routeFor,
  outputPathFor,
  buildRouteMap,
  resolveLink,
  rewriteLinks,
  countWord,
  workedExamplePath,
  criterionRubric,
  synthesizedRubrics,
  criteriaExplorerLines,
} from "../gen-site.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(HERE, "..", "..");
const BASE = "/critique-skills";
const BLOB = "https://github.com/product-on-purpose/critique-skills/blob/main";
const TREE = "https://github.com/product-on-purpose/critique-skills/tree/main";

/** A route map standing in for the real one, so resolver tests do not depend on docs/ contents. */
const ROUTES = new Map([
  ["docs/reference/README.md", "/reference/"],
  ["docs/reference/critique-contract.md", "/reference/critique-contract/"],
  ["docs/how-to/gate-in-ci.md", "/how-to/gate-in-ci/"],
  ["docs/explanation/the-benchmark-harness.md", "/explanation/benchmark-harness/"],
]);

// --- path normalization -----------------------------------------------------

test("normalizePosix resolves . and .. and drops empty segments", () => {
  assert.equal(normalizePosix("docs/reference/./critique-contract.md"), "docs/reference/critique-contract.md");
  assert.equal(normalizePosix("docs/how-to/../reference/severity-scale.md"), "docs/reference/severity-scale.md");
  assert.equal(normalizePosix("docs/reference//../../contract/README.md"), "contract/README.md");
});

test("normalizePosix returns null when a path escapes its root", () => {
  assert.equal(normalizePosix("docs/../../elsewhere.md"), null);
  assert.equal(normalizePosix("../outside.md"), null);
});

// --- routes and output paths ------------------------------------------------

test("routeFor maps a quadrant README to the section index and a page to its slug", () => {
  assert.equal(routeFor("docs/how-to/README.md"), "/how-to/");
  assert.equal(routeFor("docs/how-to/gate-in-ci.md"), "/how-to/gate-in-ci/");
});

test("routeFor applies a slug override", () => {
  assert.equal(routeFor("docs/explanation/the-benchmark-harness.md"), "/explanation/benchmark-harness/");
});

test("outputPathFor puts a section index inside its directory, not beside it", () => {
  // <section>.md would also serve /<section>/, but `autogenerate: { directory }` reads the
  // directory, so the overview page has to live inside it.
  assert.equal(outputPathFor("/how-to/"), "/how-to/index.md");
  assert.equal(outputPathFor("/how-to/gate-in-ci/"), "/how-to/gate-in-ci.md");
});

test("every emitted file name agrees with the route it is served at", () => {
  // The invariant a slug override can silently break: if the route says
  // /explanation/benchmark-harness/ while the file is still the-benchmark-harness.md, every
  // link the generator emits to that page 404s.
  for (const [source, route] of buildRouteMap()) {
    const out = outputPathFor(route);
    const segments = route.split("/").filter(Boolean);
    const expected = segments.length === 1 ? "index.md" : `${segments[segments.length - 1]}.md`;
    assert.equal(basename(out), expected, `${source} -> ${route} emitted at ${out}`);
  }
});

// --- link resolution --------------------------------------------------------

test("resolveLink leaves external, mailto, protocol-relative and bare-fragment targets alone", () => {
  for (const href of ["https://diataxis.fr/", "http://example.com", "mailto:a@b.c", "//cdn.example/x.js", "#a-heading"]) {
    const result = resolveLink(href, "docs/reference", ROUTES);
    assert.equal(result.href, href);
    assert.equal(result.kind, "external");
  }
});

test("resolveLink turns a published sibling into a base-absolute site route", () => {
  const result = resolveLink("critique-contract.md", "docs/reference", ROUTES);
  assert.deepEqual(result, { href: `${BASE}/reference/critique-contract/`, kind: "route" });
});

test("resolveLink resolves across quadrants and preserves the fragment verbatim", () => {
  const result = resolveLink("../reference/critique-contract.md#envelope-walkthrough", "docs/how-to", ROUTES);
  assert.equal(result.href, `${BASE}/reference/critique-contract/#envelope-walkthrough`);
  assert.equal(result.kind, "route");
});

test("resolveLink honours a slug override, so the link matches the emitted file", () => {
  const result = resolveLink("the-benchmark-harness.md", "docs/explanation", ROUTES);
  assert.equal(result.href, `${BASE}/explanation/benchmark-harness/`);
});

test("resolveLink sends a repo file outside the published tree to a GitHub blob URL", () => {
  assert.equal(
    resolveLink("../../contract/critique-contract.schema.json", "docs/reference", ROUTES).href,
    `${BLOB}/contract/critique-contract.schema.json`,
  );
  assert.equal(
    resolveLink("../../bench/results/README.md", "docs/explanation", ROUTES).href,
    `${BLOB}/bench/results/README.md`,
  );
});

test("resolveLink sends docs/internal/ to GitHub rather than routing an ADR", () => {
  const result = resolveLink("../internal/decisions/0016-contract-enforcement-boundary.md", "docs/reference", ROUTES);
  assert.equal(result.href, `${BLOB}/docs/internal/decisions/0016-contract-enforcement-boundary.md`);
  assert.equal(result.kind, "github");
});

test("resolveLink uses a tree URL for a directory target", () => {
  const result = resolveLink("../../bench/corpus/", "docs/explanation", ROUTES);
  assert.equal(result.href, `${TREE}/bench/corpus/`);
});

test("resolveLink reports a target that escapes the repo root and changes nothing", () => {
  const result = resolveLink("../../../elsewhere.md", "docs/reference", ROUTES);
  assert.equal(result.kind, "unresolved");
  assert.equal(result.href, "../../../elsewhere.md");
});

// --- link rewriting ---------------------------------------------------------

test("rewriteLinks rewrites inline links, image links and link titles", () => {
  const { body } = rewriteLinks(
    [
      "See [the contract](critique-contract.md).",
      "![diagram](../../docs/assets/x.png)",
      'A [titled link](critique-contract.md "The contract").',
    ].join("\n"),
    "docs/reference",
    ROUTES,
  );
  assert.match(body, /\[the contract\]\(\/critique-skills\/reference\/critique-contract\/\)/);
  assert.match(body, /!\[diagram\]\(https:\/\/github\.com\/[^)]*\/blob\/main\/docs\/assets\/x\.png\)/);
  assert.match(body, /\[titled link\]\(\/critique-skills\/reference\/critique-contract\/ "The contract"\)/);
});

test("rewriteLinks rewrites reference-style link definitions", () => {
  const { body } = rewriteLinks("[contract]: critique-contract.md", "docs/reference", ROUTES);
  assert.equal(body, `[contract]: ${BASE}/reference/critique-contract/`);
});

test("rewriteLinks leaves fenced code blocks untouched", () => {
  const source = [
    "Before [a link](critique-contract.md).",
    "```markdown",
    "[a link](critique-contract.md)",
    "```",
    "~~~md",
    "[another](critique-contract.md)",
    "~~~",
    "After [a link](critique-contract.md).",
  ].join("\n");
  const { body } = rewriteLinks(source, "docs/reference", ROUTES);
  const lines = body.split("\n");
  assert.equal(lines[2], "[a link](critique-contract.md)", "inside a backtick fence");
  assert.equal(lines[5], "[another](critique-contract.md)", "inside a tilde fence");
  assert.match(lines[0], /\/critique-skills\/reference\/critique-contract\//);
  assert.match(lines[7], /\/critique-skills\/reference\/critique-contract\//);
});

test("rewriteLinks collects targets that escape the repo root", () => {
  const { unresolved } = rewriteLinks("[x](../../../y.md)", "docs/reference", ROUTES);
  assert.deepEqual(unresolved, ["../../../y.md"]);
});

// --- frontmatter ------------------------------------------------------------

test("parseFrontmatter splits the block from the body and unquotes scalars", () => {
  const { meta, body } = parseFrontmatter(
    ['---', 'title: "Severity scale"', "description: The shared 0-4 scale", "audience: both", "---", "", "# Severity scale", "", "Body."].join("\n"),
  );
  assert.equal(meta.title, "Severity scale");
  assert.equal(meta.description, "The shared 0-4 scale");
  assert.equal(meta.audience, "both");
  assert.match(body, /^\s*# Severity scale/);
});

test("parseFrontmatter returns the whole text as the body when there is no frontmatter", () => {
  const { meta, body } = parseFrontmatter("# Just a heading\n\nText.");
  assert.deepEqual(meta, {});
  assert.equal(body, "# Just a heading\n\nText.");
});

test("stripLeadingH1 drops only the leading H1", () => {
  assert.equal(stripLeadingH1("# Title\n\nBody.\n\n# Later\n"), "Body.\n\n# Later\n");
  assert.equal(stripLeadingH1("Body first.\n\n# Not leading\n"), "Body first.\n\n# Not leading\n");
});

test("yamlString escapes quotes and backslashes", () => {
  assert.equal(yamlString('a "quoted" value'), '"a \\"quoted\\" value"');
  assert.equal(yamlString("a\\path"), '"a\\\\path"');
});

test("emitFrontmatter always writes an explicit editUrl and omits an absent description", () => {
  const withUrl = emitFrontmatter({ title: "T", description: "D", editUrl: "https://x/y" });
  assert.equal(withUrl, ['---', 'title: "T"', 'description: "D"', 'editUrl: "https://x/y"', '---'].join("\n"));

  const aggregate = emitFrontmatter({ title: "T", editUrl: false });
  assert.equal(aggregate, ["---", 'title: "T"', "editUrl: false", "---"].join("\n"));
  assert.doesNotMatch(aggregate, /description:/);
});

// --- the real repo ----------------------------------------------------------

test("buildRouteMap covers every publishable doc and routes no internal one", () => {
  const routes = buildRouteMap();
  assert.ok(routes.size >= 13, `expected at least 13 routed docs, got ${routes.size}`);
  for (const source of routes.keys()) {
    // The load-bearing half, and the one that must never relax: governance docs are not routed.
    assert.ok(!source.startsWith("docs/internal/"), `${source} must never be routed (standard 14.1)`);
    if (!source.startsWith("docs/")) continue; // W3 widened the map beyond docs/: skills, agents
    const quadrant = source.split("/")[1];
    assert.ok(QUADRANTS.includes(quadrant), `${source} is in an unpublished quadrant`);
  }
  for (const [source, slug] of Object.entries(SLUG_OVERRIDES)) {
    assert.ok(routes.has(source), `slug override for ${source} names a file that is not routed`);
    assert.ok(routes.get(source).endsWith(`/${slug}/`), `override ${slug} not applied to ${source}`);
  }
});

// --- check-generated-untracked.mjs ------------------------------------------

/**
 * Build an isolated git repository holding the generator, its base module, the guard, and one
 * source doc. The scripts resolve their root as resolve(HERE, ".."), so the fixture mirrors the
 * real layout: <root>/scripts/*.mjs and <root>/docs/<quadrant>/README.md.
 */
const GITIGNORE_FIXTURE = [
  "site/src/content/docs/how-to/",
  "site/src/content/docs/reference/",
  "site/src/content/docs/receipts/",
  "site/src/content/docs/examples/",
  "site/src/content/docs/getting-started/",
  "site/src/content/docs/contributing/",
  "site/src/content/docs/releases/",
  "site/src/content/docs/skills/critique-*.md",
].join("\n") + "\n";

function buildGuardFixture(t) {
  const root = tempDir(t, "gen-site-guard-");
  for (const name of ["gen-site.mjs", "site-base.mjs", "check-generated-untracked.mjs"]) {
    copyInto(resolve(root, "scripts", name), resolve(REPO_ROOT, "scripts", name));
  }
  // The real contract schema, because the generator reads the criterion-ID grammar out of it
  // rather than carrying a copy. Copied whole so the fixture cannot drift from the frozen file.
  copyInto(
    resolve(root, "contract", "critique-contract.schema.json"),
    resolve(REPO_ROOT, "contract", "critique-contract.schema.json"),
  );
  writeFileSync(
    resolve(root, "library.json"),
    JSON.stringify({
      components: {
        skills: [
          { name: "critique-fixture", path: "skills/critique-fixture", version: "0.1.0", status: "active" },
          { name: "critique-gated", path: "skills/critique-gated", version: "0.1.0", status: "gated" },
        ],
      },
    }),
    "utf8",
  );
  mkdirSync(resolve(root, "skills", "critique-fixture"), { recursive: true });
  writeFileSync(
    resolve(root, "skills", "critique-fixture", "SKILL.md"),
    [
      "---",
      "name: critique-fixture",
      'description: "Reviews fixtures. Use when testing."',
      "metadata:",
      "  version: 0.1.0",
      "license: Apache-2.0",
      "rubric_sources:",
      "  - id: OPENSTD",
      '    citation: "An Open Standard (2020)"',
      "    url: https://example.invalid/std",
      "    accessed: 2026-07-31",
      "    operationalization: open-standard",
      "checks:",
      "  scripted:",
      "    - OPENSTD-ALPHA",
      "  judged:",
      "    - OPENSTD-BETA",
      "---",
      "",
      "# critique-fixture",
      "",
      "Intro.",
      "",
    ].join("\n"),
    "utf8",
  );
  mkdirSync(resolve(root, "bench", "results"), { recursive: true });
  // The generator reads the committed benchmark results, so the fixture needs a minimal, valid
  // one. Values are arbitrary; only the shape matters here.
  writeFileSync(
    resolve(root, "bench", "results", "results.json"),
    JSON.stringify({
      run_set: "fixture",
      generated_at: "2026-01-01T00:00:00Z",
      results_version: "1.1.0",
      entries: [
        {
          skill: "critique-fixture",
          skill_version: "0.1.0",
          model: "claude-haiku-4-5-20251001",
          domain: "fixture",
          artifact_type: "markdown-prose",
          artifacts_scored: 2,
          unresolvable_claims: 0,
          recall: { "value": 0.5, "numerator": 1, "denominator": 2 },
          precision: { "value": 0.5, "numerator": 1, "denominator": 2 },
          recall_location: { "value": 0.5, "numerator": 1, "denominator": 2 },
          precision_location: { "value": 0.5, "numerator": 1, "denominator": 2 },
          clean_fp_rate: { value: 0.0, numerator: 0, denominator: 1 },
          consistency: { value: 0.5, artifacts_with_pairs: 1, total_pairs: 2 },
          consistency_exact: { value: 0.5, artifacts_with_pairs: 1, total_pairs: 2 },
        },
      ],
    }),
    "utf8",
  );
  writeFileSync(
    resolve(root, "bench", "results", "README.md"),
    ["# P3 results", "", "Narrative."].join("\n"),
    "utf8",
  );
  writeFileSync(
    resolve(root, "bench", "results", "verdicts.md"),
    ["# Verdicts", "", "Verdicts."].join("\n"),
    "utf8",
  );
  writeFileSync(resolve(root, "bench", "README.md"), ["# The bench", "", "Design."].join("\n"), "utf8");
  mkdirSync(resolve(root, "agents"), { recursive: true });
  writeFileSync(
    resolve(root, "agents", "critique-critic.md"),
    ["---", "name: critique-critic", 'description: "The critic."', "---", "", "# critique-critic", "", "Body."].join("\n"),
    "utf8",
  );
  mkdirSync(resolve(root, "docs", "how-to"), { recursive: true });
  writeFileSync(
    resolve(root, "docs", "how-to", "README.md"),
    ["---", "title: How-to guides", "description: Recipes", "---", "", "# How-to guides", "", "Body."].join("\n"),
    "utf8",
  );
  // Every source EXTRA_ROUTES routes has to exist: the generator now refuses to emit a page for a
  // source that does not, which is what caught this fixture routing seven documents it lacked.
  for (const name of ["QUICKSTART", "CONTRIBUTING", "SECURITY", "RELEASE-NOTES", "CHANGELOG", "ROADMAP"]) {
    writeFileSync(resolve(root, `${name}.md`), [`# ${name}`, "", "Body."].join("\n"), "utf8");
  }
  mkdirSync(resolve(root, "examples", "fixture"), { recursive: true });
  writeFileSync(
    resolve(root, "examples", "README.md"),
    ["---", "title: Examples", "---", "", "# Examples", "", "Body."].join("\n"),
    "utf8",
  );
  writeFileSync(
    resolve(root, "examples", "fixture", "README.md"),
    ["---", "title: A worked example", "---", "", "# A worked example", "", "Body."].join("\n"),
    "utf8",
  );

  const init = spawnSync("git", ["init", "--quiet"], { cwd: root, encoding: "utf8" });
  assert.equal(init.status, 0, `git init failed: ${init.stderr}`);
  return root;
}

test("check-generated-untracked fails when a generated file is not gitignored", (t) => {
  const root = buildGuardFixture(t);
  const { status, stderr } = runNode(resolve(root, "scripts", "check-generated-untracked.mjs"), [], { cwd: root });
  assert.equal(status, 1);
  assert.match(stderr, /NOT gitignored/);
  assert.match(stderr, /site\/src\/content\/docs\/how-to\/index\.md/);
});

test("check-generated-untracked passes once the emitting directory is ignored", (t) => {
  const root = buildGuardFixture(t);
  writeFileSync(resolve(root, ".gitignore"), GITIGNORE_FIXTURE, "utf8");
  const { status, stdout, stderr } = runNode(resolve(root, "scripts", "check-generated-untracked.mjs"), [], { cwd: root });
  assert.equal(status, 0, stderr);
  assert.match(stdout, /all gitignored, none tracked/);
});

test("check-generated-untracked fails when a generated file is tracked", (t) => {
  const root = buildGuardFixture(t);
  writeFileSync(resolve(root, ".gitignore"), GITIGNORE_FIXTURE, "utf8");
  // Generate first, then force the emitted page into the index past its own ignore rule, which
  // is exactly the state this guard exists to catch.
  runNode(resolve(root, "scripts", "gen-site.mjs"), [], { cwd: root });
  const add = spawnSync("git", ["add", "--force", "site/src/content/docs/how-to/index.md"], { cwd: root, encoding: "utf8" });
  assert.equal(add.status, 0, `git add failed: ${add.stderr}`);

  const { status, stderr } = runNode(resolve(root, "scripts", "check-generated-untracked.mjs"), [], { cwd: root });
  assert.equal(status, 1);
  assert.match(stderr, /TRACKED by git/);
});

// --- SKILL.md parsing (W3) --------------------------------------------------

/** A SKILL.md frontmatter exercising every shape the real six use, including `url: null`. */
const FIXTURE_SKILL = [
  "---",
  "name: critique-fixture",
  'description: "Reviews fixtures. Use when testing. See critique-sibling for the other half."',
  "metadata:",
  "  version: 0.2.0",
  "license: Apache-2.0",
  "rubric_sources:",
  "  - id: OPENSTD",
  '    citation: "An Open Standard (2020)"',
  "    url: https://example.invalid/std",
  "    accessed: 2026-07-31",
  "    operationalization: open-standard",
  "  - id: BOOK",
  '    citation: "Someone, A. (2003). A Printed Book. ISBN 1-2-3."',
  "    url: null",
  "    accessed: 2026-07-31",
  "    operationalization: paraphrased",
  "checks:",
  "  scripted:",
  "    - OPENSTD-1.4.11",
  "    - OPENSTD-ALPHA",
  "  judged:",
  "    - BOOK-BETA",
  "---",
  "",
  "# critique-fixture",
  "",
  "Intro prose stating the artifact claim.",
  "",
  "## Contract",
  "",
  "Agent-facing protocol that must not reach the page.",
  "",
].join("\n");

test("parseSkill reads both rubric sources, including one with url: null", () => {
  const skill = parseSkill(FIXTURE_SKILL, "skills/critique-fixture/SKILL.md");
  assert.equal(skill.name, "critique-fixture");
  assert.equal(skill.version, "0.2.0");
  assert.equal(skill.license, "Apache-2.0");
  assert.equal(skill.rubricSources.length, 2);
  assert.deepEqual(skill.rubricSources[0], {
    id: "OPENSTD",
    citation: "An Open Standard (2020)",
    url: "https://example.invalid/std",
    accessed: "2026-07-31",
    operationalization: "open-standard",
  });
  // `url: null` is the convention for a printed source and must normalize to empty, never to
  // the literal string "null", which would render as a link to a four-character path.
  assert.equal(skill.rubricSources[1].id, "BOOK");
  assert.equal(skill.rubricSources[1].url, "");
  assert.equal(skill.rubricSources[1].citation, "Someone, A. (2003). A Printed Book. ISBN 1-2-3.");
});

test("parseSkill reads both criterion lanes, dotted IDs included", () => {
  const skill = parseSkill(FIXTURE_SKILL, "skills/critique-fixture/SKILL.md");
  // A lane that comes back empty is the failure this asserts against: two different stop-regex
  // bugs in development each returned [] for every lane, and the generator happily emitted six
  // skill pages carrying no criteria at all.
  assert.deepEqual(skill.scripted, ["OPENSTD-1.4.11", "OPENSTD-ALPHA"]);
  assert.deepEqual(skill.judged, ["BOOK-BETA"]);
});

test("parseSkill throws on a missing frontmatter block and on a missing scalar", () => {
  assert.throws(() => parseSkill("# no frontmatter\n", "x/SKILL.md"), /no frontmatter/);
  assert.throws(
    () => parseSkill(["---", "name: x", "---", "", "body"].join("\n"), "x/SKILL.md"),
    /no description/,
  );
});

test("parseSkill reads the version from metadata only, and names a top-level one as misplaced", () => {
  // Standard sec 3.7 puts it under metadata (toolkit U16, an error from Standard 0.14).
  const topLevel = FIXTURE_SKILL.replace("metadata:\n  version: 0.2.0", "version: 0.2.0");
  assert.notEqual(topLevel, FIXTURE_SKILL);
  assert.throws(() => parseSkill(topLevel, "x/SKILL.md"), /top level; Standard sec 3\.7/);
  const absent = FIXTURE_SKILL.replace("metadata:\n  version: 0.2.0\n", "");
  assert.notEqual(absent, FIXTURE_SKILL);
  assert.throws(() => parseSkill(absent, "x/SKILL.md"), /no metadata\.version/);
  // A deeper key named version under metadata is not the skill's version.
  const nested = FIXTURE_SKILL.replace("  version: 0.2.0", "  source:\n    version: 9.9.9");
  assert.throws(() => parseSkill(nested, "x/SKILL.md"), /no metadata\.version/);
});

test("extractIntro keeps the prose above the first H2 and drops the protocol below it", () => {
  const { body } = parseSkill(FIXTURE_SKILL, "skills/critique-fixture/SKILL.md");
  const intro = extractIntro(body);
  assert.equal(intro, "Intro prose stating the artifact claim.");
  assert.doesNotMatch(intro, /Contract/);
  assert.doesNotMatch(intro, /must not reach the page/);
});

test("criterionPattern comes from the frozen contract schema, not a copy of it", () => {
  const pattern = criterionPattern();
  // The exact bug this guards: a hand-typed [A-Z][A-Z0-9-]* silently drops every dotted WCAG ID.
  assert.ok(pattern.test("WCAG-1.4.11"), "dotted IDs must match");
  assert.ok(pattern.test("DIATAXIS-HEADING-DEPTH"));
  assert.ok(pattern.test("NNG-EM-CONSTRUCTIVE"));
  assert.ok(!pattern.test("lowercase-id"));
  assert.ok(!pattern.test("NOHYPHEN"));

  const schema = JSON.parse(
    readFileSync(resolve(REPO_ROOT, "contract", "critique-contract.schema.json"), "utf8"),
  );
  assert.equal(pattern.source, schema.$defs.criterionId.pattern);
});

// --- the real skills --------------------------------------------------------

test("the shipped skills carry exactly 61 scripted and 64 judged criteria", () => {
  // Hard-coded on purpose. In this repository a criterion is added, removed, or moved between
  // lanes only by a deliberate, versioned change to a skill, so this test breaking is the
  // correct alarm and not friction: it means the site's headline figure moved and the README's
  // hand-typed sentence ("61 run as deterministic scripts and 64 require judgment") is stale.
  // Moved from 42, 54 and 96 when critique-forms went active (ADR 0037), adding 18 and 6.
  // Moved from 60, 60 and 120 when critique-accessibility added five criteria (E67), adding 1
  // scripted (WCAG-1.3.5) and 4 judged.
  const skills = loadSkills();
  assert.equal(skills.length, 7);
  const scripted = skills.reduce((n, s) => n + s.scripted.length, 0);
  const judged = skills.reduce((n, s) => n + s.judged.length, 0);
  assert.equal(scripted, 61, "scripted lane");
  assert.equal(judged, 64, "judged lane");
  assert.equal(scripted + judged, 125, "total criteria");
});

test("every shipped criterion ID is unique and matches the contract grammar", () => {
  const pattern = criterionPattern();
  const seen = new Set();
  for (const skill of loadSkills()) {
    for (const id of [...skill.scripted, ...skill.judged]) {
      assert.ok(pattern.test(id), `${id} (${skill.name}) does not match the contract grammar`);
      assert.ok(!seen.has(id), `${id} is declared twice`);
      seen.add(id);
    }
  }
  assert.equal(seen.size, 125);
});

test("every skill version agrees with library.json", () => {
  const library = JSON.parse(readFileSync(resolve(REPO_ROOT, "library.json"), "utf8"));
  const active = new Map(
    library.components.skills.filter((s) => s.status === "active").map((s) => [s.name, s.version]),
  );
  const skills = loadSkills();
  assert.equal(skills.length, active.size);
  for (const skill of skills) {
    assert.equal(skill.version, active.get(skill.name), `${skill.name} version`);
  }
});

test("every shipped rubric source has a citation, and a url only when one exists", () => {
  for (const skill of loadSkills()) {
    assert.ok(skill.rubricSources.length > 0, `${skill.name} declares no rubric source`);
    for (const src of skill.rubricSources) {
      assert.ok(src.citation, `${skill.name}/${src.id} has no citation`);
      assert.ok(src.accessed, `${skill.name}/${src.id} has no accessed date`);
      assert.notEqual(src.url, "null", `${skill.name}/${src.id} kept the literal string null`);
      if (src.url) assert.match(src.url, /^https:\/\//, `${skill.name}/${src.id} url`);
    }
  }
});

// --- criteria explorer attribution (E72) ------------------------------------------------

test("criterionRubric credits each shipped ID shape to the rubric that owns it", () => {
  assert.deepEqual(criterionRubric("WCAG-1.4.3", [{ id: "WCAG" }]), { id: "WCAG", synthesized: false });
  assert.deepEqual(criterionRubric("NNG-EM-TIMING", [{ id: "NNG-EM" }]), { id: "NNG-EM", synthesized: false });
  // critique-usability: no source id prefixes NNG-H3-..., so the source sharing its first segment does.
  assert.deepEqual(criterionRubric("NNG-H3-DEADEND", [{ id: "NNG-HEURISTICS" }, { id: "NNG-SEVERITY" }]), {
    id: "NNG-HEURISTICS",
    synthesized: false,
  });
});

test("criterionRubric prefers the longest source id that prefixes the criterion", () => {
  assert.equal(criterionRubric("NNG-EM-TIMING", [{ id: "NNG" }, { id: "NNG-EM" }]).id, "NNG-EM");
});

test("criterionRubric credits a synthesized namespace to its rubric, never to the first listed source", () => {
  // The E72 defect: this used to return BAYMARD, the first of critique-forms' sixteen sources.
  assert.deepEqual(criterionRubric("FORMS-INPUT-TYPE", [{ id: "BAYMARD" }, { id: "GOOGLE" }]), {
    id: "FORMS",
    synthesized: true,
  });
});

test("every critique-forms criterion resolves to FORMS, and no other skill's to a synthesized rubric", () => {
  const forms = parseSkill(
    readFileSync(resolve(REPO_ROOT, "skills", "critique-forms", "SKILL.md"), "utf8"),
    "skills/critique-forms/SKILL.md",
  );
  for (const id of [...forms.scripted, ...forms.judged]) {
    assert.deepEqual(criterionRubric(id, forms.rubricSources), { id: "FORMS", synthesized: true }, id);
  }
  assert.deepEqual(synthesizedRubrics(forms), ["FORMS"]);
  for (const skill of loadSkills().filter((s) => s.name !== "critique-forms")) {
    assert.deepEqual(synthesizedRubrics(skill), [], skill.name);
  }
});

test("the criteria explorer names a synthesized rubric, points to its rows, and counts its skills", () => {
  const plain = {
    name: "critique-plain",
    route: "/skills/critique-plain/",
    dir: "skills/critique-plain",
    version: "0.1.0",
    scripted: ["SRC-ONE"],
    judged: [],
    rubricSources: [{ id: "SRC", citation: "A source.", url: "", accessed: "2026-01-01", operationalization: "verbatim" }],
  };
  const synth = {
    name: "critique-synth",
    route: "/skills/critique-synth/",
    dir: "skills/critique-synth",
    version: "0.1.0",
    scripted: ["SYN-A"],
    judged: ["SYN-B"],
    rubricSources: ["PUB1", "PUB2", "PUB3"].map((id) => ({
      id,
      citation: `${id} citation.`,
      url: "",
      accessed: "2026-01-01",
      operationalization: "paraphrased",
    })),
  };
  const text = criteriaExplorerLines([plain, synth]).join("\n");
  assert.match(text, /counted from the two `SKILL\.md` frontmatters/);
  assert.match(text, /\| `SYN-A` \| scripted \| `SYN` \|/);
  assert.match(text, /\| `SYN-B` \| judged \| `SYN` \|/);
  assert.doesNotMatch(text, /\| `SYN-[AB]` \| \w+ \| `PUB1` \|/);
  assert.match(text, /`SYN`, synthesized from 3 sources/);
  assert.match(text, /\[`references\/SYN\.md`\]\(https:\/\/github\.com\/[^)]+\/skills\/critique-synth\/references\/SYN\.md\)/);
  assert.match(text, /`SYN` is not a source\./);
  // The single-source skill reads exactly as before.
  assert.match(text, /1 criteria, from `SRC`\. \[Skill page\]/);
  assert.match(text, /\| `SRC-ONE` \| scripted \| `SRC` \|/);
  assert.match(text, /^\| Source \| Citation \| Operationalization \|$/m);
});

test("a skill page links its worked example only when one exists", () => {
  assert.equal(workedExamplePath({ name: "critique-accessibility" }), "examples/accessibility/README.md");
  // critique-forms went active with no walkthrough; an unconditional link would 404 on GitHub.
  assert.equal(workedExamplePath({ name: "critique-nonexistent" }), null);
});

test("countWord spells small counts and falls back to digits", () => {
  assert.equal(countWord(6), "six");
  assert.equal(countWord(7), "seven");
  assert.equal(countWord(13), "13");
});

test("the route map routes every shipped skill and the critic subagent", () => {
  const skills = loadSkills();
  const routes = buildRouteMap(skills);
  for (const skill of skills) {
    assert.equal(routes.get(skill.path), `/skills/${skill.name}/`);
  }
  for (const [source, extra] of Object.entries(EXTRA_ROUTES)) {
    assert.equal(routes.get(source), extra.route);
  }
  // The criteria explorer is an aggregate with no source file, so it is deliberately absent.
  assert.ok(![...routes.values()].includes(CRITERIA_ROUTE));
  assert.equal(outputPathFor(CRITERIA_ROUTE), "/reference/criteria.md");
});

test("a skill page resolves to the file the gitignore claims the generator owns", () => {
  for (const skill of loadSkills()) {
    const out = outputPathFor(skill.route);
    assert.match(out, /^\/skills\/critique-[\w-]+\.md$/, `${skill.name} -> ${out}`);
  }
});

// --- results.json (W4) ------------------------------------------------------

/** The active version of each shipped skill, as library.json ships it. */
function activeVersionMap() {
  return new Map(loadSkills().map((skill) => [skill.name, skill.version]));
}

/** The version whose measured figures each shipped skill shows: its own, or a carried one (ADR 0044). */
function scoredVersionMap() {
  return scoreVersions(activeVersionMap(), loadCarried());
}

test("loadResults reads the committed benchmark file and its provenance", () => {
  const results = loadResults();
  // 72 since E63 pooled the seven older dispatch directories (14 overall-lane entries) on 2026-10-29,
  // and 100 since E80's re-measure added run set bench-2026-12-19 (28 overall-lane entries).
  assert.equal(results.entries.length, 100);
  assert.equal(results.runSet, "pooled-2026-07-31-to-2026-12-19");
  assert.ok(results.generatedAt, "generated_at");
  assert.ok(results.resultsVersion, "results_version");
});

test("activeCut drops the baseline and every superseded version, and nothing else", () => {
  const results = loadResults();
  const active = activeCut(results.entries, scoredVersionMap());
  assert.equal(active.length, 14);
  assert.ok(active.every((e) => !isBaseline(e)), "no baseline row survives the cut");
  // Since bench-2026-10-28 every skill has a superseded version in the dataset. Each must stay
  // OUT of the floors while staying IN the table: critique-accessibility's 0.1.0-to-0.1.1
  // comparison is the page's strongest section, so filtering at load rather than here would
  // delete it.
  assert.ok(
    !active.some((e) => e.skill === "critique-accessibility" && e.skill_version === "0.1.0"),
    "superseded accessibility must not reach the floor strip",
  );
  assert.ok(
    results.entries.some((e) => e.skill === "critique-accessibility" && e.skill_version === "0.1.0"),
    "superseded accessibility must stay in the dataset",
  );
});

test("countText handles both count shapes and refuses to phrase a rate as a ratio", () => {
  assert.equal(countText({ numerator: 83, denominator: 85 }, "recall_location"), "83 of 85");
  // consistency compares pairs of runs, so it carries total_pairs rather than a numerator.
  assert.equal(countText({ artifacts_with_pairs: 4, total_pairs: 40 }, "consistency"), "40 pairs");
  // clean_fp_rate's pair is not matched-out-of-total: "47 of 5" is nonsense.
  assert.equal(countText({ numerator: 47, denominator: 5 }, "clean_fp_rate"), "47 across 5 clean");
  assert.equal(countText({}, "recall"), "");
});

test("valueText keeps clean_fp_rate as a two-place rate and everything else at three places", () => {
  assert.equal(valueText("recall_location", { value: 0.9755 }), "0.976");
  assert.equal(valueText("clean_fp_rate", { value: 9.4 }), "9.40");
});

test("escapeHtml closes the attribute and element injection routes", () => {
  assert.equal(escapeHtml('a"b<c>d&e'), "a&quot;b&lt;c&gt;d&amp;e");
});

test("the published floors are what the committed evidence says they are", () => {
  // Hard-coded for the same reason as 42/54/96: results.json changes only by a deliberate merge of
  // new run evidence, so a break here is the correct alarm that the site's headline worst-case
  // figures moved and every document quoting them needs re-reading.
  const active = activeCut(loadResults().entries, scoredVersionMap());
  const worst = (key) => Math.min(...active.map((e) => e[key].value));
  // bench-2026-12-19 (the E80 re-measure): consistency and criterion-level recall are
  // critique-argument on haiku; both precision floors are critique-usability on sonnet. Under
  // bench-2026-10-28 they were 0.343, 0.159 and 0.633 (recall then critique-usability on haiku).
  assert.equal(worst("consistency"), 0.201, "consistency floor");
  assert.equal(worst("precision"), 0.167, "criterion-level precision floor");
  assert.equal(worst("precision_location"), 0.167, "location-level precision floor");
  assert.equal(worst("recall"), 0.625, "criterion-level recall floor");
  // 7.6 is critique-forms on sonnet since bench-2026-12-19, with critique-usability on sonnet at
  // 7.2. It was 7.6 on usability under bench-2026-10-28, and 9.8 on forms before E73's merge step.
  assert.equal(Math.max(...active.map((e) => e.clean_fp_rate.value)), 7.6, "worst clean-FP rate");
});

test("the baseline scores exactly zero at criterion level, which is structural", () => {
  // The baseline emits prose findings carrying no criterion ID, so no finding it produces can
  // match at the criterion level whatever it says. The page explains this in place; if a future
  // baseline ever scores non-zero here, that explanation is wrong and must be rewritten.
  const baseline = loadResults().entries.filter(isBaseline);
  // 49 since bench-2026-12-19 added 14 baseline overall-lane entries, one per skill per tier.
  assert.equal(baseline.length, 49);
  for (const entry of baseline) {
    assert.equal(entry.precision.value, 0, `${entry.domain}/${entry.model} precision`);
    assert.equal(entry.recall.value, 0, `${entry.domain}/${entry.model} recall`);
    assert.ok(entry.recall_location.value >= 0, "location-level scores are the real comparison");
  }
});

test("tierOf reduces a pinned model id to its tier", () => {
  assert.equal(tierOf({ model: "claude-haiku-4-5-20251001" }), "haiku");
  assert.equal(tierOf({ model: "claude-sonnet-5" }), "sonnet");
});

// --- the emitted receipts page ----------------------------------------------

test("the receipts page carries every measured cell, the data, and the enhancer", () => {
  // generate() is idempotent and writes only into the gitignored content tree, which every build
  // rewrites anyway; this is the same thing check-generated-untracked.mjs does.
  const { files } = generate({ quiet: true });
  const repoOut = `site/src/content/docs${outputPathFor(RECEIPTS_ROUTE)}`;
  assert.ok(files.includes(repoOut), "the receipts page is emitted");

  const page = readFileSync(resolve(REPO_ROOT, repoOut), "utf8");
  const results = loadResults();

  const rows = page.match(/<tr[^>]*data-skill=/g) ?? [];
  assert.equal(rows.length, results.entries.length, "one row per measured cell");

  assert.match(page, /id="receipts-data"/, "the dataset travels with the page");
  assert.match(page, /editUrl: false/, "an aggregate page has no single source to edit");

  // Progressive enhancement: the table must be complete before any script runs, so the page works
  // with JavaScript off and Pagefind can index the figures.
  const tableAt = page.indexOf("<table id=\"receipts-table\">");
  const scriptAt = page.indexOf("id=\"receipts-data\"");
  assert.ok(tableAt !== -1 && scriptAt > tableAt, "the static table precedes the data and enhancer");

  // Accessibility, on the site that ships critique-accessibility.
  assert.equal((page.match(/<label for="receipts-/g) ?? []).length, 3);
  assert.equal((page.match(/<select id="receipts-/g) ?? []).length, 3);
  assert.match(page, /<caption>/);
  assert.match(page, /aria-live="polite"/);
});

test("every skill page carries its own active version's measured rows, and no other", () => {
  generate({ quiet: true });
  const results = loadResults();
  const scored = scoredVersionMap();
  const carried = loadCarried();
  for (const skill of loadSkills()) {
    const page = readFileSync(
      resolve(REPO_ROOT, `site/src/content/docs${outputPathFor(skill.route)}`),
      "utf8",
    );
    const measuredVersion = scored.get(skill.name);
    const expected = results.entries.filter(
      (e) => e.skill === skill.name && e.skill_version === measuredVersion,
    );
    // ADR 0044: a carried version's strip names the version that measured it.
    if (carryFor(skill.name, activeVersionMap(), carried)) {
      assert.ok(
        page.includes(`Measured on version ${measuredVersion}, and carried forward to version ${skill.version}`),
        `${skill.name} strip does not say its figures were carried`,
      );
    }
    assert.ok(expected.length > 0, `${skill.name} has no measured cell`);
    assert.match(page, /## What it measured/, `${skill.name} stat strip`);
    for (const entry of expected) {
      assert.ok(
        page.includes(entry.recall_location.value.toFixed(3)),
        `${skill.name} is missing its ${tierOf(entry)} recall figure`,
      );
    }
    // A page headed v0.1.1 must not carry a v0.1.0 row.
    const superseded = results.entries.filter(
      (e) => e.skill === skill.name && e.skill_version !== measuredVersion,
    );
    for (const entry of superseded) {
      const strip = page.slice(page.indexOf("## What it measured"), page.indexOf("## Elsewhere"));
      assert.ok(
        !strip.includes(`| ${entry.skill_version} |`),
        `${skill.name} strip leaked superseded ${entry.skill_version}`,
      );
    }
  }
});

// --- the narrative wings (W5) -----------------------------------------------

test("outputPathFor makes a route an index when another route nests under it", () => {
  const all = ["/examples/", "/examples/docs/", "/examples/docs/artifact/", "/examples/accessibility/"];
  // A directory route with something beneath it has to be <dir>/index.md, or the nested page and
  // the overview cannot both exist.
  assert.equal(outputPathFor("/examples/docs/", all), "/examples/docs/index.md");
  assert.equal(outputPathFor("/examples/docs/artifact/", all), "/examples/docs/artifact.md");
  // ...and one with nothing beneath it stays a leaf. critique-accessibility ships no artifact
  // file, so /examples/accessibility/ has no children, and a directory there would be empty.
  assert.equal(outputPathFor("/examples/accessibility/", all), "/examples/accessibility.md");
});

test("a single-segment route is always an index, children or not", () => {
  // Load-bearing beyond tidiness: .gitignore lists these as DIRECTORIES, so a sibling
  // tutorials.md would not be ignored and would fail the untracked guard.
  assert.equal(outputPathFor("/tutorials/", ["/tutorials/"]), "/tutorials/index.md");
  assert.equal(outputPathFor("/receipts/", []), "/receipts/index.md");
});

test("stripLeadingH1 steps over a leading anchor and still removes the heading", () => {
  // ROADMAP.md opens with <a id="roadmap-top"></a> before its H1. The anchor is a live link
  // target so it has to survive; the H1 duplicates the frontmatter title so it has to go.
  const body = ['<a id="roadmap-top"></a>', "", "# Roadmap", "", "Sequence, not schedule."].join("\n");
  const stripped = stripLeadingH1(body);
  assert.match(stripped, /roadmap-top/, "the anchor survives");
  assert.doesNotMatch(stripped, /^#\s+Roadmap/m, "the duplicated heading goes");
});

test("stripLeadingH1 removes nothing from a document that does not open with a heading", () => {
  assert.equal(stripLeadingH1("Prose first.\n\n# Later\n"), "Prose first.\n\n# Later\n");
});

test("exampleRoutes maps each README to its directory and every other file to a leaf", () => {
  const routes = exampleRoutes();
  assert.equal(routes.get("examples/README.md"), "/examples/");
  assert.equal(routes.get("examples/docs/README.md"), "/examples/docs/");
  assert.equal(routes.get("examples/docs/artifact.md"), "/examples/docs/artifact/");
  assert.equal(routes.get("examples/recipes/gate-in-ci.md"), "/examples/recipes/gate-in-ci/");
  // A nested folder under recipes/ routes the same way: E54's sibling PRD becomes a leaf page.
  assert.equal(
    routes.get("examples/recipes/cross-library-prd/prd.md"),
    "/examples/recipes/cross-library-prd/prd/",
  );
  // Discovered, not listed: every markdown file under examples/ is routed.
  assert.equal(routes.get("examples/docs/fixed.md"), "/examples/docs/fixed/");
  assert.equal(routes.size, 24);
});

test("every routed source exists, and a missing one fails the build rather than emitting a stub", () => {
  const routes = buildRouteMap();
  for (const source of routes.keys()) {
    assert.ok(
      existsSync(resolve(REPO_ROOT, source)),
      `${source} is routed but is not on disk`,
    );
  }
});

test("the site's own root docs are all routed", () => {
  const routes = buildRouteMap();
  for (const source of ["QUICKSTART.md", "CONTRIBUTING.md", "SECURITY.md", "RELEASE-NOTES.md", "CHANGELOG.md", "ROADMAP.md"]) {
    assert.ok(routes.has(source), `${source} should be published`);
  }
  // README.md is deliberately NOT routed: the landing page is a different document (route map 5.1).
  assert.ok(!routes.has("README.md"), "README.md must not be generated into the site");
});


// ADR 0044: a skill version that carries an earlier version's measured figures.

test("scoreVersions maps a carried skill to its measured version and leaves the rest", () => {
  const active = new Map([
    ["critique-a", "0.1.2"],
    ["critique-b", "0.3.0"],
  ]);
  const carried = [
    { skill: "critique-a", version: "0.1.2", measured_version: "0.1.1" },
    { skill: "critique-b", version: "0.2.9", measured_version: "0.2.8" },
  ];
  const scored = scoreVersions(active, carried);
  assert.equal(scored.get("critique-a"), "0.1.1");
  assert.equal(scored.get("critique-b"), "0.3.0", "an entry for a version that does not ship is ignored");
  assert.equal(active.get("critique-a"), "0.1.2", "the active map is not mutated");
});

test("carryFor finds only the entry for the version that ships", () => {
  const active = new Map([["critique-a", "0.1.2"]]);
  const entry = { skill: "critique-a", version: "0.1.2", measured_version: "0.1.1" };
  assert.equal(carryFor("critique-a", active, [entry]), entry);
  assert.equal(carryFor("critique-a", new Map([["critique-a", "0.1.3"]]), [entry]), undefined);
});

test("activeCut over the carried map keeps the measured version's cells in the floors", () => {
  const results = loadResults();
  const active = activeVersionMap();
  const committed = loadCarried();
  const scored = scoreVersions(active, committed);
  // Carry one more skill, on top of whatever the committed file already carries.
  const [skill, measured] = [...scored.entries()].find(([name]) => !committed.some((e) => e.skill === name));
  const carried = [...committed, { skill, version: "99.0.0", measured_version: measured }];
  const moved = new Map(active).set(skill, "99.0.0");
  const cut = activeCut(results.entries, scoreVersions(moved, carried));
  assert.ok(cut.some((e) => e.skill === skill && e.skill_version === measured), "carried cells stay in the floors");
  assert.equal(cut.length, activeCut(results.entries, scored).length);
});
