// what-it-is:   unit tests for scripts/check-tag-on-main.mjs (E106)
// what-it-does: builds a real temporary git repository with a main branch and a side branch, tags
//               a commit on each, and checks that the guard passes the tag on main, fails the tag
//               on the side branch, and fails (rather than passes) when it cannot resolve a ref
// why:          a guard tested only on the happy path is decoration; the case that matters is a tag
//               pushed from an unmerged branch
// used-by:      "npm test" (node --test), .github/workflows/ci.yml's unit-node job
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { checkTagOnMain, main } from "../check-tag-on-main.mjs";
import { tempDir } from "./helpers/tmp.mjs";

function git(cwd, ...args) {
  const r = spawnSync("git", args, { cwd, encoding: "utf8" });
  if (r.status !== 0) throw new Error(`git ${args.join(" ")} failed: ${r.stderr}`);
  return r.stdout.trim();
}

/** A repo with main: A <- B (tag v1.0.0, merged) and side: B <- C (tag v9.9.9, never merged). */
function fixtureRepo(t) {
  const repo = tempDir(t, "tag-on-main-");
  git(repo, "init", "-q", "-b", "main");
  git(repo, "config", "user.email", "test@example.invalid");
  git(repo, "config", "user.name", "test");
  git(repo, "config", "commit.gpgsign", "false");
  git(repo, "config", "tag.gpgsign", "false");
  const commit = (name) => {
    writeFileSync(join(repo, `${name}.txt`), name);
    git(repo, "add", "-A");
    git(repo, "commit", "-q", "-m", name);
  };
  commit("a");
  commit("b");
  git(repo, "tag", "v1.0.0");
  git(repo, "checkout", "-q", "-b", "side");
  commit("c");
  git(repo, "tag", "v9.9.9");
  git(repo, "checkout", "-q", "main");
  commit("d");
  return repo;
}

test("a tag on main passes", (t) => {
  const repo = fixtureRepo(t);
  const result = checkTagOnMain({ repo, commit: "v1.0.0", main: "main" });
  assert.equal(result.status, 0, result.message);
});

test("the tip of main itself passes", (t) => {
  const repo = fixtureRepo(t);
  assert.equal(checkTagOnMain({ repo, commit: "main", main: "main" }).status, 0);
});

test("a tag on an unmerged branch fails, saying why", (t) => {
  const repo = fixtureRepo(t);
  const result = checkTagOnMain({ repo, commit: "v9.9.9", main: "main" });
  assert.equal(result.status, 1);
  assert.match(result.message, /is not on main/);
});

test("the same tag passes once its branch is merged", (t) => {
  const repo = fixtureRepo(t);
  git(repo, "merge", "-q", "--no-edit", "side");
  assert.equal(checkTagOnMain({ repo, commit: "v9.9.9", main: "main" }).status, 0);
});

test("an unresolvable main ref fails the release instead of passing it", (t) => {
  const repo = fixtureRepo(t);
  const result = checkTagOnMain({ repo, commit: "v1.0.0", main: "origin/main" });
  assert.equal(result.status, 2);
  assert.match(result.message, /cannot resolve "origin\/main"/);
});

test("an unresolvable commit is a usage error", (t) => {
  const repo = fixtureRepo(t);
  assert.equal(checkTagOnMain({ repo, commit: "v0.0.0-missing", main: "main" }).status, 2);
});

/** The fixture plus a remote-tracking ref, as release.yml's fetch-depth: 0 checkout has. */
function fixtureWithRemote(t) {
  const repo = fixtureRepo(t);
  git(repo, "update-ref", "refs/remotes/origin/main", "main");
  return repo;
}

// The cases below came from an adversarial review of the first version.

test("a tag named origin/main cannot stand in for the remote branch", (t) => {
  const repo = fixtureWithRemote(t);
  git(repo, "tag", "origin/main", "v9.9.9");
  // The default main ref is spelled refs/remotes/origin/main, so the tag is never consulted.
  const result = checkTagOnMain({ repo, commit: "v9.9.9" });
  assert.equal(result.status, 1, result.message);
});

test("the no-argument call release.yml makes fails on a detached checkout of an off-main tag", (t) => {
  const repo = fixtureWithRemote(t);
  git(repo, "checkout", "-q", "--detach", "v9.9.9");
  t.mock.method(console, "log", () => {});
  t.mock.method(console, "error", () => {});
  assert.equal(main(["--tag", "v9.9.9", "--repo", repo]), 1);
  git(repo, "checkout", "-q", "--detach", "v1.0.0");
  assert.equal(main(["--tag", "v1.0.0", "--repo", repo]), 0);
});

test("--tag fails when the checkout is not the tagged commit", (t) => {
  const repo = fixtureWithRemote(t);
  const result = checkTagOnMain({ repo, commit: "HEAD", tag: "v1.0.0" });
  assert.equal(result.status, 1);
  assert.match(result.message, /not the commit being released/);
  assert.equal(checkTagOnMain({ repo, commit: "HEAD", tag: "v0.0.0-missing" }).status, 2);
});

test("an annotated tag is peeled to its commit", (t) => {
  const repo = fixtureWithRemote(t);
  git(repo, "tag", "-a", "v2.0.0", "-m", "annotated", "main");
  git(repo, "checkout", "-q", "--detach", "v2.0.0");
  assert.equal(checkTagOnMain({ repo, tag: "v2.0.0" }).status, 0);
});

test("a ref that starts with a dash is refused, not passed to git as an option", (t) => {
  const repo = fixtureWithRemote(t);
  assert.equal(checkTagOnMain({ repo, commit: "--all" }).status, 2);
  assert.equal(checkTagOnMain({ repo, commit: "HEAD", main: "-x" }).status, 2);
});

test("command-line parsing", (t) => {
  const repo = fixtureRepo(t);
  t.mock.method(console, "log", () => {});
  t.mock.method(console, "error", () => {});
  assert.equal(main(["v1.0.0", "--main", "main", "--repo", repo]), 0);
  assert.equal(main(["v9.9.9", "--main", "main", "--repo", repo]), 1);
  assert.equal(main(["--main"]), 2);
  assert.equal(main(["--bogus"]), 2);
  assert.equal(main(["a", "b", "--repo", repo]), 2);
});
