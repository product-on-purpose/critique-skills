// what-it-is:   pure assertion that CONTRIBUTING.md's list of CI jobs names exactly the jobs ci.yml
//               declares, apart from the aggregate gate
// what-it-does: reads the backticked job names between CONTRIBUTING.md's
//               <!-- ci-jobs:start --> and <!-- ci-jobs:end --> markers and compares them, as a set,
//               with every job key in ci.yml other than ci-ok
// why:          CONTRIBUTING.md listed seven jobs after ci.yml had nine (smoke and build-site were
//               missing), because AGENTS.md's CI table was guarded and this twin was typed by hand
//               (E101). The stale number always lands in the unguarded copy.
// used-by:      scripts/gen-plugin-manifest.mjs --check (ci.yml's "drift" job),
//               scripts/tests/contributing-jobs.test.mjs
//
// No toolkit dependency, so it is unit-testable without a local agent-skills-toolkit checkout.

import { findCiJobs, GATE_JOB } from "./ci-gate.mjs";

export const START_MARKER = "<!-- ci-jobs:start -->";
export const END_MARKER = "<!-- ci-jobs:end -->";

/** The backticked names between the markers, or null when either marker is missing. */
export function findListedJobs(contributingText) {
  const start = contributingText.indexOf(START_MARKER);
  const end = contributingText.indexOf(END_MARKER);
  if (start === -1 || end === -1 || end < start) return null;
  const between = contributingText.slice(start + START_MARKER.length, end);
  return [...between.matchAll(/`([A-Za-z0-9_-]+)`/g)].map((m) => m[1]);
}

/**
 * Compare CONTRIBUTING.md's job list with ci.yml. Returns { ok, messages } in the same shape as the
 * other drift sections, without the "gen --check:" prefix, which the caller adds.
 */
export function checkContributingJobs(ciText, contributingText) {
  const ciJobs = findCiJobs(ciText);
  if (ciJobs === null) {
    return { ok: false, messages: ["CONTRIBUTING.md job-list check failed: ci.yml has no top-level jobs: key."] };
  }
  const expected = ciJobs.filter((job) => job !== GATE_JOB);
  const listed = findListedJobs(contributingText);
  if (listed === null) {
    return {
      ok: false,
      messages: [
        `CONTRIBUTING.md job-list check failed: the ${START_MARKER} ... ${END_MARKER} block naming the CI jobs is missing (E101).`,
      ],
    };
  }
  const listedSet = new Set(listed);
  const expectedSet = new Set(expected);
  const missing = expected.filter((job) => !listedSet.has(job));
  const extra = [...listedSet].filter((job) => !expectedSet.has(job));
  if (missing.length > 0 || extra.length > 0) {
    const messages = ["CONTRIBUTING.md job-list check failed: its CI job list disagrees with ci.yml (E101):"];
    if (missing.length > 0) messages.push(`  - in ci.yml, not listed: ${missing.join(", ")}`);
    if (extra.length > 0) messages.push(`  - listed, not a ci.yml job: ${extra.join(", ")}`);
    return { ok: false, messages };
  }
  return {
    ok: true,
    messages: [`CONTRIBUTING.md lists all ${expected.length} ci.yml job(s) apart from ${GATE_JOB}.`],
  };
}
