"""The shared scripted-lane CLI every skill's `scripts/checks.py` calls
into. Owns argument parsing, artifact loading, envelope assembly,
contract validation, and `--gate` exit codes, so a skill's checks.py is
never more than: import this, write one check function, call
`run_scripted_lane`.

See docs/internal/skill-template.md, "Wiring scripts/checks.py", for the
full worked example a pipeline agent copies.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from typing import Callable, Sequence

from skills._shared.artifact import Artifact, ArtifactError, load_artifact
from skills._shared.envelope import assemble_envelope
from skills._shared.findings import RawFinding
from skills._shared.gate import MissingDependencyError, gate_exit_code, validate_document
from skills._shared.stdio import write_json

CheckFn = Callable[[Artifact], Sequence[RawFinding]]


class _UsageError(Exception):
    """An argument error, raised in place of argparse's own exit.

    argparse exits 2 on a bad argument, and 2 is the contract's gate code
    for "severity-3 findings above the threshold", so a mistyped flag
    under --gate would read in CI as a real quality failure (E87). Raising
    instead lets `run_scripted_lane` return 4 under --gate and 1 without,
    the same convention contract/validate.py's CLI uses.
    """


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # type: ignore[override]
        raise _UsageError(message)


def build_parser(skill_name: str) -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="checks.py",
        description=(
            f"{skill_name} scripted-lane checks: one artifact in, one "
            "contract-valid run envelope out, on stdout."
        ),
    )
    parser.add_argument("artifact", help="Path to the artifact to check.")
    parser.add_argument(
        "--gate",
        action="store_true",
        help="Exit with critique-contract gate codes (0/1/2/3/4) instead of 0/1.",
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=None,
        help="Severity-3 threshold for --gate. Defaults to 0.",
    )
    parser.add_argument(
        "--repo-root",
        default=None,
        help=(
            "Repository root the artifact path is relativized against. "
            "Defaults to the current working directory; override only "
            "when checks.py is not being run from the repository root."
        ),
    )
    return parser


def run_scripted_lane(
    *,
    skill_name: str,
    skill_version: str,
    rubrics: Sequence[str],
    check_fn: CheckFn,
    argv: Sequence[str] | None = None,
    now: Callable[[], datetime] | None = None,
) -> int:
    """The entire body of a skill's `scripts/checks.py` `main()`.

    `check_fn` receives the loaded `Artifact` and returns the
    `RawFinding`s its scripted checks detected, in any order; everything
    after that (id assignment, ranking, bounding, the run record, the
    summary, printing, and the `--gate` exit code) is identical across
    every skill and lives here.

    `now` exists only so tests can pin the timestamp; a real invocation
    always uses the wall clock. Because `run.timestamp` is a real
    instant by contract, it is the one field the "same artifact, same
    output bytes" determinism claim does not cover; see
    docs/internal/skill-template.md, "What determinism does and does not
    cover".

    Returns the process exit code; callers pass this straight to
    `sys.exit`.
    """
    parser = build_parser(skill_name)
    try:
        args = parser.parse_args(argv)
    except _UsageError as exc:
        print(f"usage error: {exc}", file=sys.stderr)
        return 4 if _argv_requests_gate(argv) else 1

    if args.threshold is not None and args.threshold < 0:
        # severity_3_threshold is a count with a schema minimum of 0. Left
        # unchecked, a negative value reached the envelope builder and was
        # reported as "checks.py produced an invalid envelope" (exit 3),
        # blaming the skill for the caller's argument.
        print(
            f"usage error: --threshold must be 0 or greater, got {args.threshold}",
            file=sys.stderr,
        )
        return 4 if args.gate else 1

    try:
        artifact = load_artifact(args.artifact, repo_root=args.repo_root)
    except ArtifactError as exc:
        print(f"usage error: {exc}", file=sys.stderr)
        return 4 if args.gate else 1

    try:
        return _run(
            skill_name=skill_name,
            skill_version=skill_version,
            rubrics=rubrics,
            check_fn=check_fn,
            artifact=artifact,
            args=args,
            now=now,
        )
    except MissingDependencyError as exc:
        # The scripted lane is step 2 of every skill's protocol, so this is the first command an
        # agent runs after a fresh install. Report the remedy, not an import traceback.
        print(str(exc), file=sys.stderr)
        return 4 if args.gate else 1


def _run(
    *,
    skill_name: str,
    skill_version: str,
    rubrics: Sequence[str],
    check_fn: CheckFn,
    artifact: Artifact,
    args: argparse.Namespace,
    now: Callable[[], datetime] | None = None,
) -> int:
    """The part of `run_scripted_lane` that can need the contract validator."""

    try:
        raw_findings = list(check_fn(artifact))
    except MissingDependencyError:
        raise
    except Exception as exc:  # noqa: BLE001  (any check bug, reported as one line)
        # A check function that raises is a bug in the skill, the same class
        # as an invalid envelope below, so it takes the same code: 3 under
        # --gate. Without this, the exception escaped as a traceback and
        # Python's own exit code 1, which --gate reserves for severity 4.
        print(
            f"internal error: {skill_name} checks raised {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return 3 if args.gate else 1

    timestamp = (now or _utc_now)().strftime("%Y-%m-%dT%H:%M:%SZ")
    threshold = args.threshold if args.threshold is not None else 0

    envelope = assemble_envelope(
        skill=skill_name,
        skill_version=skill_version,
        artifact_path=artifact.path,
        artifact_sha256=artifact.sha256,
        model="none",  # no judged lane ran; "none" is the contract's own convention for this case
        timestamp=timestamp,
        rubrics=rubrics,
        raw_findings=raw_findings,
        severity_3_threshold=threshold,
    )

    result = validate_document(envelope)
    if not result.ok:
        # A scripted lane that produces an invalid envelope is a bug in
        # the skill's check function, not a usage error; still exit
        # non-gate-clean so CI catches it rather than shipping a broken
        # envelope silently.
        for issue in result.errors:
            print(f"internal error: checks.py produced an invalid envelope: {issue}", file=sys.stderr)
        return 3 if args.gate else 1

    write_json(envelope, sort_keys=True)

    if not args.gate:
        return 0
    return gate_exit_code(envelope["summary"], threshold=args.threshold)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _argv_requests_gate(argv: Sequence[str] | None) -> bool:
    """Best-effort check for --gate in raw argv, used only to pick the exit
    code when argument parsing itself has already failed. Mirrors
    contract/validate.py's helper of the same name."""
    tokens = list(argv) if argv is not None else sys.argv[1:]
    return "--gate" in tokens
