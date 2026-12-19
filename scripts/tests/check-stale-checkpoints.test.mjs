// what-it-is:   unit tests for the stale version-promise sweep
// what-it-does: builds temp repos holding a library.json, a few scanned documents and an
//               allowlist, then checks what scripts/check-stale-checkpoints.mjs reports and exits
// why:          the sweep is a warning, so a regression in it fails silently; these tests hold its
//               edges: past-due warns, future does not, the allowlist excuses by phrase, an empty
//               reason is an error, an unused entry is reported, and --strict gates
// used-by:      "npm test" (node --test), .github/workflows/ci.yml's unit-node job
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { main, parseVersion, compareVersions, findPhrases } from "../check-stale-checkpoints.mjs";

function makeRepo({ roadmap, adr, allowlist, version = "0.3.0" }) {
  const root = mkdtempSync(join(tmpdir(), "stale-"));
  writeFileSync(join(root, "library.json"), JSON.stringify({ version }));
  if (roadmap !== undefined) writeFileSync(join(root, "ROADMAP.md"), roadmap);
  if (adr !== undefined) {
    mkdirSync(join(root, "docs", "internal", "decisions"), { recursive: true });
    writeFileSync(join(root, "docs", "internal", "decisions", "0001-x.md"), adr);
  }
  if (allowlist !== undefined) {
    mkdirSync(join(root, "scripts"), { recursive: true });
    writeFileSync(join(root, "scripts", "stale-checkpoints-allowlist.json"), JSON.stringify(allowlist));
  }
  return root;
}

function run(root, flags = []) {
  const lines = [];
  const orig = console.log;
  console.log = (s) => lines.push(String(s));
  try {
    const code = main(["--root", root, ...flags]);
    return { code, out: lines.join("\n") };
  } finally {
    console.log = orig;
    rmSync(root, { recursive: true, force: true });
  }
}

test("a past-due promise warns with path, line, phrase and both versions", () => {
  const root = makeRepo({ roadmap: "intro\nTelemetry does not begin until v0.3.0 ships.\n" });
  const { code, out } = run(root);
  assert.equal(code, 0);
  assert.match(out, /ROADMAP\.md:2: "until v0\.3\.0" names v0\.3\.0, current is v0\.3\.0/);
});

test("a future promise does not warn", () => {
  const { out } = run(makeRepo({ roadmap: "Not before v0.4.0 and until v1.0.\n" }));
  assert.match(out, /0 warning\(s\)/);
});

test("'until version X', 'not before' and a missing patch are handled", () => {
  const root = makeRepo({ roadmap: "wait until version 0.2 and not before v0.1.\n" });
  const { out } = run(root);
  assert.match(out, /"until version 0\.2" names v0\.2\.0/);
  assert.match(out, /"not before v0\.1" names v0\.1\.0/);
});

test("an allowlisted phrase is excused by text, wherever it sits in the file", () => {
  const allowlist = [{ path: "docs/internal/decisions/0001-x.md", match: "before v0.2", reason: "historical" }];
  const root = makeRepo({ adr: "a\n\n\nMeasure this before v0.2.\n", allowlist });
  const { code, out } = run(root, ["--strict"]);
  assert.equal(code, 0);
  assert.match(out, /0 warning\(s\), 1 allowlisted, 0 unused/);
});

test("an allowlist entry with an empty reason is an error and fails --strict", () => {
  const allowlist = [{ path: "docs/internal/decisions/0001-x.md", match: "before v0.2", reason: "  " }];
  const root = makeRepo({ adr: "before v0.2\n", allowlist });
  const { code, out } = run(root, ["--strict"]);
  assert.equal(code, 1);
  assert.match(out, /empty reason/);
});

test("an allowlist entry that matches nothing is reported as unused", () => {
  const allowlist = [{ path: "ROADMAP.md", match: "until v0.1", reason: "was historical" }];
  const { code, out } = run(makeRepo({ roadmap: "nothing here\n", allowlist }));
  assert.equal(code, 0);
  assert.match(out, /unused entry \(ROADMAP\.md: "until v0\.1"\)/);
});

test("--strict exits 1 on an unallowlisted finding and 0 without one", () => {
  assert.equal(run(makeRepo({ roadmap: "until v0.2.0\n" }), ["--strict"]).code, 1);
  assert.equal(run(makeRepo({ roadmap: "until v9.0.0\n" }), ["--strict"]).code, 0);
  assert.equal(run(makeRepo({ roadmap: "until v0.2.0\n" })).code, 0);
});

test("a missing library.json is a usage error", () => {
  const root = mkdtempSync(join(tmpdir(), "stale-"));
  const orig = console.error;
  console.error = () => {};
  try {
    assert.equal(main(["--root", root]), 2);
  } finally {
    console.error = orig;
    rmSync(root, { recursive: true, force: true });
  }
});

test("version helpers", () => {
  assert.deepEqual(parseVersion("v0.2"), [0, 2, 0]);
  assert.equal(compareVersions([0, 2, 0], [0, 10, 0]), -1);
  assert.equal(findPhrases("see v0.1 and before v0.1.x's gate")[0].phrase, "before v0.1");
});
