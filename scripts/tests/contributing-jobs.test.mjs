// what-it-is:   unit tests for scripts/lib/contributing-jobs.mjs
// what-it-does: holds the committed CONTRIBUTING.md's CI job list to the committed ci.yml, and
//               proves the check fails when a job is missing, when an extra name is listed, and
//               when the markers are gone
// why:          CONTRIBUTING.md named 7 of ci.yml's 9 jobs while AGENTS.md's guarded table named
//               all of them (E101); a guard that never fails is decoration
// used-by:      "npm test" (node --test), .github/workflows/ci.yml's unit-node job
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { checkContributingJobs, findListedJobs, START_MARKER, END_MARKER } from "../lib/contributing-jobs.mjs";

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const REAL_CI = readFileSync(resolve(REPO_ROOT, ".github", "workflows", "ci.yml"), "utf8");
const REAL_CONTRIBUTING = readFileSync(resolve(REPO_ROOT, "CONTRIBUTING.md"), "utf8");

const CI = `on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  alpha:
    runs-on: ubuntu-latest
  beta:
    runs-on: ubuntu-latest
  ci-ok:
    needs: [alpha, beta]
`;

const listing = (names) => `Jobs (${START_MARKER}${names.map((n) => `\`${n}\``).join(", ")}${END_MARKER}).`;

test("the committed CONTRIBUTING.md lists every ci.yml job apart from ci-ok", () => {
  const result = checkContributingJobs(REAL_CI, REAL_CONTRIBUTING);
  assert.ok(result.ok, result.messages.join("\n"));
});

test("matching lists pass, and on: or permissions: keys are not read as jobs", () => {
  const result = checkContributingJobs(CI, listing(["alpha", "beta"]));
  assert.ok(result.ok, result.messages.join("\n"));
  assert.match(result.messages[0], /lists all 2 ci\.yml job\(s\) apart from ci-ok/);
});

test("a ci.yml job missing from the list fails, naming it", () => {
  const result = checkContributingJobs(CI, listing(["alpha"]));
  assert.equal(result.ok, false);
  assert.match(result.messages.join("\n"), /in ci\.yml, not listed: beta/);
});

test("a listed name that is not a ci.yml job fails, naming it", () => {
  const result = checkContributingJobs(CI, listing(["alpha", "beta", "gamma"]));
  assert.equal(result.ok, false);
  assert.match(result.messages.join("\n"), /listed, not a ci\.yml job: gamma/);
});

test("missing markers fail rather than pass vacuously", () => {
  const result = checkContributingJobs(CI, "Jobs: `alpha`, `beta`.");
  assert.equal(result.ok, false);
  assert.match(result.messages[0], /is missing/);
  assert.equal(findListedJobs("no markers here"), null);
});

test("names outside the markers are ignored", () => {
  assert.deepEqual(findListedJobs(`\`ci-ok\` ${listing(["alpha"])} \`zeta\``), ["alpha"]);
});
