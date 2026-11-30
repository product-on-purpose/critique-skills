#!/usr/bin/env node
// what-it-is:   the sweep for version promises that are past due
// what-it-does: scans ROADMAP.md, the ADRs, the release plans and docs/explanation for
//               "until vX.Y", "before vX.Y" and "not before vX.Y" phrases, and warns when the named
//               version is at or below the current version in library.json
// why:          a forward-looking promise outlives the release it names. ROADMAP.md said telemetry
//               "does not begin until v0.3.0" after v0.3.0 had shipped, and nothing noticed
// used-by:      scripts/check.mjs (non-fatal warning step), `npm run check:stale`, E107
//
// Usage:  node scripts/check-stale-checkpoints.mjs [--strict] [--root <dir>]
// Exit:   0 by default, even with warnings. With --strict: 1 on any unallowlisted finding, and 1 on
//         an allowlist entry with an empty reason. 2 on a usage or read error.
//
// Allowlist: scripts/stale-checkpoints-allowlist.json, an array of {path, match, reason}. `match`
// is the matched phrase lowercased (not a line number), so edits elsewhere in the file do not
// break the entry. An entry that matches nothing is reported as stale.
//
// Limits: the scan is line by line, so a phrase wrapped across two lines is missed. "until version
// 0.2" (with the word "version") is handled; "v0.1.x" counts as 0.1.0. Past-tense prose that
// merely mentions a version after "before" is flagged too, which is what the allowlist is for.
import { readFileSync, existsSync, readdirSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const DEFAULT_ROOT = resolve(HERE, "..");
const PHRASE = /\b(?:not before|until|before)\s+(?:version\s+|v)(\d+)\.(\d+)(?:\.(\d+))?/gi;

export function parseVersion(text) {
  const m = /^v?(\d+)\.(\d+)(?:\.(\d+))?/.exec(String(text).trim());
  return m ? [Number(m[1]), Number(m[2]), Number(m[3] ?? 0)] : null;
}

export function compareVersions(a, b) {
  for (let i = 0; i < 3; i++) if (a[i] !== b[i]) return a[i] < b[i] ? -1 : 1;
  return 0;
}

function walk(dir, out = []) {
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) walk(p, out);
    else if (name.endsWith(".md")) out.push(p);
  }
  return out;
}

export function scanFiles(root) {
  const files = [];
  if (existsSync(join(root, "ROADMAP.md"))) files.push(join(root, "ROADMAP.md"));
  for (const d of ["docs/internal/decisions", "docs/internal/release-plans", "docs/explanation"]) {
    walk(join(root, d), files);
  }
  return files.sort();
}

/** Every version-promise phrase in `text`, with its 1-based line. */
export function findPhrases(text) {
  const found = [];
  text.split(/\r?\n/).forEach((line, i) => {
    for (const m of line.matchAll(PHRASE)) {
      const named = [Number(m[1]), Number(m[2]), Number(m[3] ?? 0)];
      found.push({ line: i + 1, phrase: m[0], key: m[0].toLowerCase().replace(/\s+/g, " "), named });
    }
  });
  return found;
}

/**
 * @returns {{findings, allowed, staleEntries, errors}}  findings are unallowlisted past-due
 * promises; allowed are allowlisted ones; staleEntries are allowlist entries that matched nothing.
 */
export function sweep({ root, current, allowlist }) {
  const errors = [];
  const used = new Set();
  for (const [i, e] of allowlist.entries()) {
    if (!e || typeof e.path !== "string" || typeof e.match !== "string") {
      errors.push(`allowlist entry ${i}: needs string "path" and "match"`);
    } else if (typeof e.reason !== "string" || e.reason.trim() === "") {
      errors.push(`allowlist entry ${i} (${e.path}: "${e.match}"): empty reason`);
    }
  }
  const findings = [];
  const allowed = [];
  for (const file of scanFiles(root)) {
    const rel = relative(root, file).split("\\").join("/");
    for (const f of findPhrases(readFileSync(file, "utf8"))) {
      if (compareVersions(f.named, current) > 0) continue;
      const idx = allowlist.findIndex((e) => e && e.path === rel && e.match?.toLowerCase() === f.key);
      const item = { path: rel, ...f };
      if (idx >= 0) {
        used.add(idx);
        allowed.push(item);
      } else findings.push(item);
    }
  }
  const staleEntries = allowlist.filter((e, i) => e && !used.has(i));
  return { findings, allowed, staleEntries, errors };
}

const fmt = (v) => `v${v.join(".")}`;

export function main(argv) {
  const strict = argv.includes("--strict");
  const ri = argv.indexOf("--root");
  const root = ri >= 0 ? resolve(argv[ri + 1] ?? "") : DEFAULT_ROOT;
  let current;
  let allowlist;
  try {
    current = parseVersion(JSON.parse(readFileSync(join(root, "library.json"), "utf8")).version);
    if (!current) throw new Error("library.json has no parseable version");
    const ap = join(root, "scripts", "stale-checkpoints-allowlist.json");
    allowlist = existsSync(ap) ? JSON.parse(readFileSync(ap, "utf8")) : [];
  } catch (e) {
    console.error(`stale-checkpoint sweep: ${e.message}`);
    return 2;
  }
  const { findings, allowed, staleEntries, errors } = sweep({ root, current, allowlist });
  for (const f of findings) {
    console.log(`${f.path}:${f.line}: "${f.phrase}" names ${fmt(f.named)}, current is ${fmt(current)}`);
  }
  for (const e of staleEntries) {
    console.log(`allowlist: unused entry (${e.path}: "${e.match}") matches nothing; remove it`);
  }
  for (const e of errors) console.log(`allowlist error: ${e}`);
  console.log(
    `stale-checkpoint sweep: ${findings.length} warning(s), ${allowed.length} allowlisted, ` +
      `${staleEntries.length} unused allowlist entr${staleEntries.length === 1 ? "y" : "ies"}`,
  );
  return strict && (findings.length > 0 || errors.length > 0) ? 1 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exit(main(process.argv.slice(2)));
}
