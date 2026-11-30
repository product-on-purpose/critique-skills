#!/usr/bin/env node
// what-it-is:   the release guard that a tag must sit on main (E106)
// what-it-does: asks git whether the commit being released is an ancestor of (or equal to) the main
//               branch, and fails the release when it is not. With --tag, it first checks that the
//               commit being released is the commit that tag points at.
// why:          release.yml checks that the tag equals every version manifest and re-runs the
//               suite, but nothing checked where the tag points. A `v*` tag pushed from an unmerged
//               branch would publish a release of code main never reviewed, and a release is the
//               one action here that reaches every installer.
// used-by:      .github/workflows/release.yml ("Guard - the tagged commit must be on main"),
//               scripts/tests/check-tag-on-main.test.mjs
//
// Usage:  node scripts/check-tag-on-main.mjs [<commit-ish>] [--tag <name>] [--main <ref>] [--repo <dir>]
//         <commit-ish> defaults to HEAD, which is the tagged commit in release.yml's checkout.
//         --tag <name> also requires <commit-ish> to be the commit refs/tags/<name> points at;
//         release.yml passes the pushed tag, so a checkout of anything else fails.
//         --main defaults to refs/remotes/origin/main, spelled out in full so that a tag or a local
//         branch named "origin/main" cannot stand in for it. release.yml checks out with
//         fetch-depth: 0, because a shallow checkout holds no history to test ancestry against.
// Exit:   0 when the commit is on main, 1 when it is not (or is not the tagged commit), 2 on a
//         usage error or when git cannot resolve a ref. A missing origin/main fails the release
//         rather than passing it.
//
// What it does not stop: a person with push rights can still push a tag whose own release.yml
// predates this guard, or move main or a tag after the guard has run. Those need repository
// rulesets (restrict who may create `v*` tags, block tag updates and force-pushes to main), which
// are settings, not code. This guard catches the accident: a tag pushed from the wrong branch.
import { spawnSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const DEFAULT_MAIN = "refs/remotes/origin/main";

function git(repo, args) {
  const r = spawnSync("git", args, { cwd: repo, encoding: "utf8" });
  if (r.error) return { status: 2, stdout: "", stderr: `cannot run git: ${r.error.message}` };
  return { status: r.status ?? 2, stdout: (r.stdout ?? "").trim(), stderr: (r.stderr ?? "").trim() };
}

/** Resolve a ref to a commit sha (peeling an annotated tag), or null when git cannot. */
function resolveCommit(repo, ref) {
  // A ref that starts with "-" would be read by git as an option.
  if (typeof ref !== "string" || ref === "" || ref.startsWith("-")) return null;
  const r = git(repo, ["rev-parse", "--verify", "--quiet", "--end-of-options", `${ref}^{commit}`]);
  return r.status === 0 && /^[0-9a-f]{40,64}$/.test(r.stdout) ? r.stdout : null;
}

/**
 * @returns {{status: 0|1|2, message: string}}
 */
export function checkTagOnMain({ repo = process.cwd(), commit = "HEAD", main = DEFAULT_MAIN, tag = null } = {}) {
  const sha = resolveCommit(repo, commit);
  if (!sha) return { status: 2, message: `cannot resolve "${commit}" to a commit` };
  if (tag !== null) {
    const tagSha = resolveCommit(repo, `refs/tags/${tag}`);
    if (!tagSha) return { status: 2, message: `cannot resolve tag "${tag}" (refs/tags/${tag})` };
    if (tagSha !== sha) {
      return {
        status: 1,
        message:
          `error: "${commit}" is ${sha.slice(0, 12)}, but tag ${tag} points at ${tagSha.slice(0, 12)}; ` +
          "the checkout is not the commit being released.",
      };
    }
  }
  const mainSha = resolveCommit(repo, main);
  if (!mainSha) {
    return {
      status: 2,
      message: `cannot resolve "${main}"; fetch it (release.yml checks out with fetch-depth: 0)`,
    };
  }
  const r = git(repo, ["merge-base", "--is-ancestor", sha, mainSha]);
  if (r.status === 0) {
    return { status: 0, message: `ok: ${sha.slice(0, 12)} is on ${main} (${mainSha.slice(0, 12)})` };
  }
  if (r.status === 1) {
    return {
      status: 1,
      message:
        `error: ${sha.slice(0, 12)} is not on ${main} (${mainSha.slice(0, 12)}). ` +
        "A release tag must point at a commit already merged to main; aborting before publishing.",
    };
  }
  return { status: 2, message: `git merge-base failed: ${r.stderr || `exit ${r.status}`}` };
}

const USAGE =
  "usage: node scripts/check-tag-on-main.mjs [<commit-ish>] [--tag <name>] [--main <ref>] [--repo <dir>]";

export function main(argv) {
  const opts = { commit: "HEAD", main: DEFAULT_MAIN, repo: process.cwd(), tag: null };
  const positional = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--main" || a === "--repo" || a === "--tag") {
      const value = argv[i + 1];
      if (value === undefined || value === "" || value.startsWith("-")) {
        console.error(`${USAGE}\n  ${a} needs a value`);
        return 2;
      }
      opts[a.slice(2)] = value;
      i++;
    } else if (a.startsWith("-")) {
      console.error(`${USAGE}\n  unknown option ${a}`);
      return 2;
    } else positional.push(a);
  }
  if (positional.length > 1) {
    console.error(USAGE);
    return 2;
  }
  if (positional.length === 1) opts.commit = positional[0];
  const { status, message } = checkTagOnMain(opts);
  (status === 0 ? console.log : console.error)(message);
  return status;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exit(main(process.argv.slice(2)));
}
