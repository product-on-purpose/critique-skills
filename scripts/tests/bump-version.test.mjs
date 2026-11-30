// what-it-is:   unit tests for scripts/bump-version.mjs (E98)
// what-it-does: runs the bump against a temp copy of every file the version manifest lists, and
//               checks that a real run moves every entry, a dry run writes nothing, nested skill
//               versions and the contract version never move, formatting and line endings survive,
//               and a usage error exits 2
// why:          a release edited five version-bearing files by hand, and the release guard notices
//               a missed one only after the tag is pushed
// used-by:      "npm test" (node --test), .github/workflows/ci.yml's unit-node job
import { test } from "node:test";
import assert from "node:assert/strict";
import { chmodSync, readFileSync, writeFileSync } from "node:fs";
import { resolve, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { VERSION_MANIFESTS, readEntryVersions } from "../lib/version-manifest.mjs";
import {
  bump,
  main,
  normalizeVersion,
  parseArgs,
  rewriteJsonVersion,
  rewritePatternVersions,
} from "../bump-version.mjs";
import { tempDir, copyInto } from "./helpers/tmp.mjs";

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const SCHEMA = "contract/critique-contract.schema.json";

/** A temp root holding a copy of every manifest file plus the contract schema. */
function fixtureRoot(t) {
  const root = tempDir(t, "bump-version-");
  for (const { file } of VERSION_MANIFESTS) copyInto(join(root, file), join(REPO_ROOT, file));
  copyInto(join(root, SCHEMA), join(REPO_ROOT, SCHEMA));
  return root;
}

const currentVersion = () => JSON.parse(readFileSync(join(REPO_ROOT, "library.json"), "utf8")).version;

test("a real run moves every manifest entry, and every entry reads back as the new version", (t) => {
  const root = fixtureRoot(t);
  const { status, lines } = bump({ root, next: "9.8.7", dryRun: false });
  assert.equal(status, 0, lines.join("\n"));
  for (const entry of VERSION_MANIFESTS) {
    assert.deepEqual(readEntryVersions(entry, root), ["9.8.7"], entry.file);
  }
  assert.equal(lines.filter((l) => l.startsWith("set: ")).length, VERSION_MANIFESTS.length);
});

test("a dry run lists every entry and writes nothing", (t) => {
  const root = fixtureRoot(t);
  const before = VERSION_MANIFESTS.map(({ file }) => readFileSync(join(root, file), "utf8"));
  const { status, lines } = bump({ root, next: "9.8.7", dryRun: true });
  assert.equal(status, 0);
  for (const { file } of VERSION_MANIFESTS) {
    assert.ok(lines.some((l) => l.startsWith(`would set: ${file} `)), `${file} missing from the plan`);
  }
  const after = VERSION_MANIFESTS.map(({ file }) => readFileSync(join(root, file), "utf8"));
  assert.deepEqual(after, before);
});

test("the contract version and library.json's skill versions never move", (t) => {
  const root = fixtureRoot(t);
  const schemaBefore = readFileSync(join(root, SCHEMA), "utf8");
  const libBefore = JSON.parse(readFileSync(join(root, "library.json"), "utf8"));
  bump({ root, next: "9.8.7", dryRun: false });
  assert.equal(readFileSync(join(root, SCHEMA), "utf8"), schemaBefore);
  const libAfter = JSON.parse(readFileSync(join(root, "library.json"), "utf8"));
  assert.deepEqual(libAfter, { ...libBefore, version: "9.8.7" });
});

test("only the version characters change: formatting and CRLF line endings survive", (t) => {
  const root = fixtureRoot(t);
  const file = join(root, "library.json");
  const crlf = readFileSync(file, "utf8").replace(/\r?\n/g, "\r\n");
  writeFileSync(file, crlf, "utf8");
  bump({ root, next: "9.8.7", dryRun: false });
  const after = readFileSync(file, "utf8");
  assert.equal(after, crlf.replace(`"version": "${currentVersion()}"`, '"version": "9.8.7"'));
});

test("rewriteJsonVersion refuses a file with no top-level version and ignores nested ones", () => {
  assert.throws(() => rewriteJsonVersion('{\n  "a": {\n    "version": "1.0.0"\n  }\n}\n', "version", "2.0.0"), /exactly one/);
  const text = '{\n  "version": "1.0.0",\n  "c": {\n    "version": "1.0.0"\n  }\n}\n';
  assert.equal(
    rewriteJsonVersion(text, "version", "2.0.0"),
    '{\n  "version": "2.0.0",\n  "c": {\n    "version": "1.0.0"\n  }\n}\n',
  );
});

test("rewritePatternVersions replaces every pin and nothing near it", () => {
  const pattern = "(?:ref: v|pins `v)(\\d+\\.\\d+\\.\\d+)";
  const text = "pins `v0.3.0`.\n  uses: actions/checkout@abc # v7.0.1\n  ref: v0.3.0\n";
  assert.equal(
    rewritePatternVersions(text, pattern, "0.3.1"),
    "pins `v0.3.1`.\n  uses: actions/checkout@abc # v7.0.1\n  ref: v0.3.1\n",
  );
  assert.throws(() => rewritePatternVersions("nothing here", pattern, "0.3.1"), /matched nothing/);
});

test("a failing entry writes nothing at all", (t) => {
  const root = fixtureRoot(t);
  writeFileSync(join(root, "docs/how-to/gate-in-ci.md"), "no pin left\n", "utf8");
  const pkgBefore = readFileSync(join(root, "package.json"), "utf8");
  const { status, lines } = bump({ root, next: "9.8.7", dryRun: false });
  assert.equal(status, 1);
  assert.match(lines.join("\n"), /error: docs\/how-to\/gate-in-ci\.md/);
  assert.equal(readFileSync(join(root, "package.json"), "utf8"), pkgBefore);
});

test("version parsing and usage errors", (t) => {
  assert.equal(normalizeVersion("v0.3.1"), "0.3.1");
  assert.equal(normalizeVersion("0.3.1"), "0.3.1");
  assert.equal(normalizeVersion("0.3"), null);
  assert.equal(normalizeVersion("0.3.1-rc1"), null);
  const root = fixtureRoot(t);
  const errors = [];
  t.mock.method(console, "error", (m) => errors.push(m));
  assert.equal(main(["--root", root]), 2);
  assert.equal(main(["0.3", "--root", root]), 2);
  assert.equal(main(["0.3.1", "0.3.2", "--root", root]), 2);
  assert.ok(errors.every((m) => /^usage:/.test(m)));
});

// Found by an adversarial review: a misspelled flag was ignored, so an intended dry run wrote.
test("a misspelled or unknown flag is a usage error and writes nothing", (t) => {
  const root = fixtureRoot(t);
  const before = readFileSync(join(root, "library.json"), "utf8");
  t.mock.method(console, "error", () => {});
  assert.equal(main(["9.8.7", "--dryrun", "--root", root]), 2);
  assert.equal(main(["9.8.7", "-n", "--root", root]), 2);
  assert.equal(readFileSync(join(root, "library.json"), "utf8"), before);
});

test("--root with no directory is a usage error, not the current directory", () => {
  assert.match(parseArgs(["9.8.7", "--root"]).error, /--root needs a directory/);
  assert.match(parseArgs(["9.8.7", "--root", "--dry-run"]).error, /--root needs a directory/);
  assert.equal(normalizeVersion("01.2.3"), null);
  assert.equal(normalizeVersion("1.02.3"), null);
  assert.deepEqual(parseArgs(["v0.3.1", "--dry-run"]).next, "0.3.1");
});

test("a write that fails part way restores the files already written", (t) => {
  const root = fixtureRoot(t);
  const target = join(root, ".claude-plugin/plugin.json");
  const before = VERSION_MANIFESTS.map(({ file }) => readFileSync(join(root, file), "utf8"));
  // Restored in finally, not t.after: tempDir's cleanup hook was registered first and runs first.
  chmodSync(target, 0o444);
  let result;
  try {
    let threw = false;
    try {
      writeFileSync(target, readFileSync(target, "utf8"));
    } catch {
      threw = true;
    }
    if (!threw) {
      t.skip("this platform lets the test write a read-only file (running as root?)");
      return;
    }
    result = bump({ root, next: "9.8.7", dryRun: false });
  } finally {
    chmodSync(target, 0o644);
  }
  const { status, lines } = result;
  assert.equal(status, 1);
  assert.match(lines.join("\n"), /restored, nothing changed/);
  const after = VERSION_MANIFESTS.map(({ file }) => readFileSync(join(root, file), "utf8"));
  assert.deepEqual(after, before);
});
