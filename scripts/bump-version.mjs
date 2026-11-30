#!/usr/bin/env node
// what-it-is:   the version-bump tool the version manifest has always promised (E98)
// what-it-does: rewrites the plugin version in every file scripts/lib/version-manifest.mjs lists:
//               the top-level "version" field of each JSON entry, and every pinned occurrence a
//               prose entry's pattern captures. It edits text in place, so line endings, key order
//               and formatting stay exactly as they were, and then re-reads every entry through
//               readEntryVersions() to prove the result. --dry-run prints the plan and writes nothing.
// why:          a release edited five files by hand, and the release guard
//               (check-release-versions.mjs) notices a missed one only after the tag is pushed.
//               Reading the same enumeration the guard reads means the two cannot disagree about
//               which files carry the version.
// used-by:      maintainers cutting a release (v0.4.0 plan, package P4); scripts/tests/bump-version.test.mjs
//
// Usage:  node scripts/bump-version.mjs <version> [--dry-run] [--root <dir>]
//         <version> is X.Y.Z, with or without a leading "v".
// Exit:   0 on success (or a clean dry run), 1 if an entry cannot be rewritten or does not read
//         back as the new version, 2 on a usage error.
//
// Generated files are not edited here: INDEX.md shows the version but is generated from
// library.json, so run `npm run gen` after a bump (it needs the agent-skills-toolkit checkout);
// `npm run gen -- --check` fails until you do.
//
// Never touched: contract/critique-contract.schema.json's contract_version, which is versioned
// independently of the plugin (ADR 0013, contract/README.md "Versioning and extension"), and skill
// versions in library.json's components, which move only with a re-measure. The JSON rewrite
// targets the top-level "version" key alone, and a deep comparison afterwards fails the run if any
// other value in the file changed.
import { readFileSync, writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { VERSION_MANIFESTS, readEntryVersions } from "./lib/version-manifest.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const DEFAULT_ROOT = resolve(HERE, "..");
// SemVer 2.0.0 numeric identifiers: no leading zeros, so "01.2.3" is a usage error.
const SEMVER = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;

/** "v0.3.1" or "0.3.1" -> "0.3.1"; null when it is not X.Y.Z. */
export function normalizeVersion(raw) {
  if (typeof raw !== "string") return null;
  const v = raw.startsWith("v") ? raw.slice(1) : raw;
  return SEMVER.test(v) ? v : null;
}

/**
 * Rewrite a JSON entry's top-level "version" value in `text`, preserving every other byte.
 * Only a top-level pointer of "version" is supported, which is every JSON entry the manifest lists.
 * Throws if the key cannot be found exactly once at the top level, or if anything else changed.
 */
export function rewriteJsonVersion(text, pointer, next) {
  if (pointer !== "version") {
    throw new Error(`only the top-level "version" pointer is supported, got "${pointer}"`);
  }
  const before = JSON.parse(text);
  // A top-level key sits at exactly one level of indentation (two spaces in every manifest file);
  // nested "version" keys, such as library.json's skill components, sit deeper and do not match.
  const re = /^( {2}"version"\s*:\s*")([^"\\]*)(")/gm;
  const hits = [...text.matchAll(re)];
  if (hits.length !== 1) {
    throw new Error(`expected exactly one top-level "version" key, found ${hits.length}`);
  }
  const out = text.replace(re, (_m, open, _old, close) => `${open}${next}${close}`);
  const after = JSON.parse(out);
  const expected = { ...before, version: next };
  if (JSON.stringify(after) !== JSON.stringify(expected)) {
    throw new Error("rewriting the version changed some other value; refusing to write");
  }
  return out;
}

/**
 * Rewrite every version a prose entry's pattern captures. The pattern has one capturing group, the
 * version; the text around it is kept byte for byte.
 */
export function rewritePatternVersions(text, pattern, next) {
  const re = new RegExp(pattern, "gd");
  const hits = [...text.matchAll(re)];
  if (hits.length === 0) throw new Error(`pattern ${pattern} matched nothing`);
  let out = "";
  let cursor = 0;
  for (const m of hits) {
    const [start, end] = m.indices[1];
    out += text.slice(cursor, start) + next;
    cursor = end;
  }
  return out + text.slice(cursor);
}

/**
 * Plan (and, unless dryRun, apply) the bump in `root`.
 * @returns {{status: number, lines: string[]}}
 */
export function bump({ root, next, dryRun }) {
  const lines = [];
  const writes = [];
  let status = 0;
  for (const entry of VERSION_MANIFESTS) {
    const abs = resolve(root, entry.file);
    let current;
    let text;
    try {
      current = readEntryVersions(entry, root);
      text = readFileSync(abs, "utf8");
      const out = entry.pointer
        ? rewriteJsonVersion(text, entry.pointer, next)
        : rewritePatternVersions(text, entry.pattern, next);
      writes.push({ abs, out, entry });
      const label = current.length === 1 ? current[0] : `${current.join(", ")} (disagreeing)`;
      lines.push(`${dryRun ? "would set" : "set"}: ${entry.file} ${label} -> ${next}`);
    } catch (e) {
      lines.push(`error: ${entry.file}: ${e.message}`);
      status = 1;
    }
  }
  if (status !== 0) {
    lines.push("bump-version: nothing written, because an entry could not be rewritten");
    return { status, lines };
  }
  if (dryRun) {
    lines.push(`bump-version: dry run, ${writes.length} file(s) would change; nothing written`);
    return { status, lines };
  }
  // Write every file, and if any write fails, put back the ones already written, so a failure
  // never leaves the manifests disagreeing with each other.
  const originals = writes.map((w) => readFileSync(w.abs, "utf8"));
  const done = [];
  try {
    for (const w of writes) {
      writeFileSync(w.abs, w.out, "utf8");
      done.push(w);
    }
  } catch (e) {
    for (const w of done) writeFileSync(w.abs, originals[writes.indexOf(w)], "utf8");
    lines.push(`error: writing failed (${e.message}); ${done.length} file(s) restored, nothing changed`);
    return { status: 1, lines };
  }
  for (const w of writes) {
    const got = readEntryVersions(w.entry, root);
    if (got.length !== 1 || got[0] !== next) {
      lines.push(`error: ${w.entry.file} reads back as ${got.join(", ")}, not ${next}`);
      status = 1;
    }
  }
  lines.push(
    status === 0
      ? `bump-version: ${writes.length} file(s) in ${root} now carry ${next}. Next, in that checkout: ` +
          `npm run gen (INDEX.md is generated and shows the version), then ` +
          `node scripts/check-release-versions.mjs v${next}`
      : "bump-version: written, but a file did not read back as the new version",
  );
  return { status, lines };
}

const USAGE = "usage: node scripts/bump-version.mjs <X.Y.Z> [--dry-run] [--root <dir>]";

/**
 * Strict argument parsing. An unknown or misspelled flag (such as "--dryrun") is a usage error,
 * never silently ignored: ignoring it would turn an intended dry run into a live bump.
 * @returns {{next: string, dryRun: boolean, root: string} | {error: string}}
 */
export function parseArgs(argv) {
  let dryRun = false;
  let root = DEFAULT_ROOT;
  const positional = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--dry-run") dryRun = true;
    else if (a === "--root") {
      const value = argv[i + 1];
      if (value === undefined || value === "" || value.startsWith("--")) return { error: "--root needs a directory" };
      root = resolve(value);
      i++;
    } else if (a.startsWith("-")) return { error: `unknown option ${a}` };
    else positional.push(a);
  }
  if (positional.length !== 1) return { error: "give exactly one version" };
  const next = normalizeVersion(positional[0]);
  if (next === null) return { error: `"${positional[0]}" is not X.Y.Z` };
  return { next, dryRun, root };
}

export function main(argv) {
  const parsed = parseArgs(argv);
  if ("error" in parsed) {
    console.error(`${USAGE}\n  ${parsed.error}`);
    return 2;
  }
  const { next, dryRun, root } = parsed;
  const { status, lines } = bump({ root, next, dryRun });
  for (const line of lines) (line.startsWith("error") ? console.error : console.log)(line);
  return status;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exit(main(process.argv.slice(2)));
}
