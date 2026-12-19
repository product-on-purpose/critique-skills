"""Carried-forward scores: a skill version that shows an earlier version's measured figures (ADR 0044).

A skill's published figures name the version they were measured on. When a change moves the version
but leaves everything the benchmark sees unchanged, re-running the paid benchmark buys a new label and
no new information. ADR 0044 lets such a version carry the earlier version's figures forward, on two
conditions this module checks:

1. **The scripted lane's output is identical** on every document the measured version's figures
   were scored on. That set is read from the committed envelopes themselves (`run.artifact_sha256`),
   and each hash is found in `bench/corpus/`, live or frozen, so the check covers the exact bytes the
   figures bind to and not today's corpus.
2. **Nothing the model is given has changed**, which `bench/carried-forward.json` records per entry
   and the ADR defines: `SKILL.md`, `references/`, and the critic agent. This module cannot see a
   prose edit, so an entry that accepts one says so in its `exception` field.

`bench/carried-forward.json` holds one entry per carried version, with the fingerprint of
condition 1 computed when the entry was written. `bench/tests/test_carried_forward.py` recomputes
it on every CI run, so a later change that alters the scripted output on those documents fails
until the version is re-measured or the entry is removed.

Run `python -m bench.carry_forward fingerprint <skill> <measured version>` to print a fingerprint.
Nothing here calls a model, and nothing here writes evidence: `results.json` and every envelope stay
exactly as measured, and readers apply the mapping when they display figures.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CARRIED_PATH = ROOT / "bench" / "carried-forward.json"
RESULTS_DIR = ROOT / "bench" / "results"
CORPUS_DIR = ROOT / "bench" / "corpus"


class CarryError(Exception):
    """A carried-forward entry cannot be checked: its documents cannot be found, or it is malformed."""


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def corpus_index(corpus_dir: Path = CORPUS_DIR) -> dict[str, Path]:
    """sha256 to file, over every corpus artifact, live or frozen. Manifests are not artifacts."""
    index: dict[str, Path] = {}
    for path in sorted(corpus_dir.rglob("*")):
        if path.is_file() and not path.name.endswith(".json") and path.suffix in (".md", ".html", ".txt"):
            index.setdefault(_sha256(path), path)
    return index


def measured_hashes(skill: str, version: str, results_dir: Path = RESULTS_DIR) -> set[str]:
    """Every `run.artifact_sha256` the committed envelopes record for this skill at this version."""
    hashes: set[str] = set()
    for run_dir in sorted(p for p in results_dir.glob("runs*") if p.is_dir()):
        for path in run_dir.rglob("*.json"):
            try:
                run = json.loads(path.read_text(encoding="utf-8")).get("run")
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(run, dict) and run.get("skill") == skill and run.get("skill_version") == version:
                sha = run.get("artifact_sha256")
                if isinstance(sha, str):
                    hashes.add(sha)
    return hashes


def measured_documents(
    skill: str, version: str, *, results_dir: Path = RESULTS_DIR, corpus_dir: Path = CORPUS_DIR
) -> list[Path]:
    """The documents this skill version's figures were scored on, found by hash. Raises CarryError
    when the version has no envelopes, or when a hash matches no corpus file, because a fingerprint
    over a partial set would check less than it claims to."""
    hashes = measured_hashes(skill, version, results_dir)
    if not hashes:
        raise CarryError(f"no committed envelope records {skill} {version}")
    index = corpus_index(corpus_dir)
    missing = sorted(h for h in hashes if h not in index)
    if missing:
        raise CarryError(f"{skill} {version}: {len(missing)} measured document(s) are not in the corpus, e.g. {missing[0]}")
    # Ordered by content hash, not path, so a document that moves under `_frozen/` keeps its place
    # in the fingerprint as well as its bytes.
    return [index[h] for h in sorted(hashes)]


def run_script_checks(skill: str, artifact: Any, *, repo_root: Path = ROOT) -> list[Any]:
    """The skill's own scripted lane, raw and unbounded. Imported here rather than at module load,
    so `bench/report.py` can read the carried-forward mapping without importing the skills."""
    from skills._shared.merge import run_script_checks as run

    return run(skill, artifact, repo_root=repo_root)


def scripted_fingerprint(skill: str, documents: list[Path], *, repo_root: Path = ROOT) -> str:
    """sha256 over the scripted lane's output on each document, in a canonical form: the
    document's hash, its raw findings as sorted JSON, then what the output bound keeps of them, in
    order, with the suppressed count. The raw findings are what `merge.py` pools with the judged
    lane; the bounded list is what `checks.py` prints. Hashing both means a change to the bound
    moves the fingerprint even when no raw finding changes. The path is left out, so a document
    that later moves under `_frozen/` keeps its fingerprint."""
    from skills._shared.artifact import Artifact
    from skills._shared.envelope import rank_and_bound

    digest = hashlib.sha256()
    for path in documents:
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        artifact = Artifact(path=path.name, text=raw.decode("utf-8-sig"), sha256=sha, disk_path=path)
        raw_findings = list(run_script_checks(skill, artifact, repo_root=repo_root))
        findings = sorted((asdict(f) for f in raw_findings), key=lambda f: json.dumps(f, sort_keys=True))
        kept, suppressed = rank_and_bound(raw_findings)
        bounded = {"kept": [asdict(f) for f in kept], "suppressed": suppressed}
        digest.update(sha.encode("ascii"))
        digest.update(json.dumps(findings, sort_keys=True, ensure_ascii=False).encode("utf-8"))
        digest.update(json.dumps(bounded, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return digest.hexdigest()


# The shared files that turn lane output into a scored envelope: the merge step that pools the two
# lanes, the bound and id assignment, and the finding shape. A change here can move a scored figure
# without moving any skill's own output (E80 is one), so ADR 0044 records their hash per entry.
PIPELINE_FILES = (
    Path("skills") / "_shared" / "merge.py",
    Path("skills") / "_shared" / "envelope.py",
    Path("skills") / "_shared" / "findings.py",
)


def pipeline_fingerprint(*, repo_root: Path = ROOT) -> str:
    """sha256 over the shared scoring pipeline's source, line endings normalized."""
    digest = hashlib.sha256()
    for rel in PIPELINE_FILES:
        text = (repo_root / rel).read_text(encoding="utf-8").replace("\r\n", "\n")
        digest.update(rel.as_posix().encode("utf-8") + b"\0" + text.encode("utf-8") + b"\0")
    return digest.hexdigest()


CRITIC_PATH = Path("agents") / "critique-critic.md"
_VERSION_LINE = re.compile(r"^(\s*)version:\s*\S+\s*$", re.MULTILINE)


def _without_version_line(skill_md: str) -> str:
    """SKILL.md with its frontmatter `version:` line blanked. A version move is the one edit to what
    the model reads that ADR 0044 allows, so it must not move the fingerprint."""
    if not skill_md.startswith("---"):
        return skill_md
    close = skill_md.find("\n---", 3)
    if close < 0:
        return skill_md
    head, body = skill_md[:close], skill_md[close:]
    return _VERSION_LINE.sub(r"\1version: <moved>", head, count=1) + body


def model_inputs_fingerprint(skill: str, *, repo_root: Path = ROOT) -> str:
    """sha256 over what the model is given: the skill's SKILL.md (version line excepted), every file
    under its references/, and the critic agent. Line endings are normalized, so a checkout's
    autocrlf setting cannot move it."""
    skill_dir = repo_root / "skills" / skill
    parts = [("SKILL.md", _without_version_line((skill_dir / "SKILL.md").read_text(encoding="utf-8")))]
    references = skill_dir / "references"
    if references.is_dir():
        # Sorted as POSIX strings, never as Path objects: Windows compares paths case-insensitively,
        # so `severity-anchors.md` and `WCAG.md` swap places and the fingerprint differs by platform.
        for rel in sorted(p.relative_to(skill_dir).as_posix() for p in references.rglob("*") if p.is_file()):
            parts.append((rel, (skill_dir / rel).read_text(encoding="utf-8")))
    parts.append((CRITIC_PATH.as_posix(), (repo_root / CRITIC_PATH).read_text(encoding="utf-8")))
    digest = hashlib.sha256()
    for name, text in parts:
        digest.update(name.encode("utf-8") + b"\0" + text.replace("\r\n", "\n").encode("utf-8") + b"\0")
    return digest.hexdigest()


def load_carried(path: Path = CARRIED_PATH) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data.get("entries")
    if not isinstance(entries, list):
        raise CarryError(f"{path} has no entries list")
    return entries


def score_versions(active: dict[str, str], carried: list[dict[str, Any]]) -> dict[str, str]:
    """Skill to the version whose measured figures represent the active version: the active version
    itself, or the measured version an entry carries forward to it."""
    out = dict(active)
    for entry in carried:
        if active.get(entry["skill"]) == entry["version"]:
            out[entry["skill"]] = entry["measured_version"]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m bench.carry_forward")
    sub = parser.add_subparsers(dest="command", required=True)
    fp = sub.add_parser("fingerprint", help="Print the scripted fingerprint of a measured skill version.")
    fp.add_argument("skill")
    fp.add_argument("measured_version")
    mi = sub.add_parser("model-inputs", help="Print the fingerprint of what the model is given for a skill.")
    mi.add_argument("skill")
    sub.add_parser("pipeline", help="Print the fingerprint of the shared scoring pipeline.")
    args = parser.parse_args(argv)
    if args.command == "model-inputs":
        print(model_inputs_fingerprint(args.skill))
        return 0
    if args.command == "pipeline":
        print(pipeline_fingerprint())
        return 0
    try:
        documents = measured_documents(args.skill, args.measured_version)
    except CarryError as exc:
        print(f"carry_forward: {exc}", file=sys.stderr)
        return 1
    print(f"{scripted_fingerprint(args.skill, documents)}  ({len(documents)} document(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
