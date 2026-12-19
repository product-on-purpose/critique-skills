"""How long a planned bench grid will take, from committed run history (E96).

A paid dispatch needs the maintainer's go, and a go is easier to give with a cost on it. The harness
records no token or dollar figure, so this module estimates the one cost it can measure: wall time,
from two kinds of committed history.

* **A `<cell>.json.duration.txt` sidecar**, which `run_bench.execute_grid` writes for every cell it
  runs from E96 on. It is the cell's own measured time.
* **The gap between consecutive envelope timestamps** in a `runs-dispatch-*` directory, for runs
  older than the sidecar. Both conditions stamp `run.timestamp` after their model call, and a
  dispatch runs its cells one at a time, so each gap is the later cell's time, staging included.
  Only `runs-dispatch-*` directories count: `runs/` and `runs-cal1/` carry synthetic stamps written
  when that evidence was assembled, not when each cell ran.

The estimate for one cell is the median of its (skill, tier, condition) history; a median, because
a directory with a failed cell folds that cell's time into the next gap. A cell with no history of
its own takes the median for its (tier, condition) across every skill, and a cell with neither has
no estimate and is counted as such. This module reads files and calls no model.
"""

from __future__ import annotations

import json
import statistics
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Sequence

DURATION_SUFFIX = ".duration.txt"
BASELINE_SKILL = "baseline-generic"
_TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


@dataclass(frozen=True)
class Sample:
    """One timed cell: the skill whose corpus it ran on, the tier alias, the condition and seconds."""

    skill: str
    tier: str
    condition: str
    seconds: float


@dataclass
class History:
    samples: list[Sample] = field(default_factory=list)
    directories: int = 0

    def medians(self) -> tuple[dict[tuple[str, str, str], float], dict[tuple[str, str], float]]:
        by_cell: dict[tuple[str, str, str], list[float]] = {}
        by_tier: dict[tuple[str, str], list[float]] = {}
        for s in self.samples:
            by_cell.setdefault((s.skill, s.tier, s.condition), []).append(s.seconds)
            by_tier.setdefault((s.tier, s.condition), []).append(s.seconds)
        return (
            {k: statistics.median(v) for k, v in by_cell.items()},
            {k: statistics.median(v) for k, v in by_tier.items()},
        )


def _owner_skill(run: dict[str, Any]) -> str | None:
    """The critique-<domain> skill whose corpus the cell ran on. A baseline envelope names
    `baseline-generic`, so its owner comes from the artifact's directory, which is the domain in
    both the live layout and the frozen one (`bench/corpus/_frozen/v1/<domain>/...`)."""
    skill = run.get("skill")
    if isinstance(skill, str) and skill.startswith("critique-"):
        return skill
    artifact = run.get("artifact")
    if not isinstance(artifact, str) or "/" not in artifact:
        return None
    return "critique-" + artifact.rsplit("/", 2)[-2]


def _condition(run: dict[str, Any]) -> str:
    return "baseline" if run.get("skill") == BASELINE_SKILL else "skill"


def _envelope_runs(run_dir: Path) -> list[tuple[Path, dict[str, Any]]]:
    """(path, run block) for every envelope under `run_dir`. A file that is not JSON, or has no run
    block with a timestamp (a scored results.json, say), is not an envelope and is skipped."""
    out = []
    for path in sorted(run_dir.rglob("*.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        run = doc.get("run") if isinstance(doc, dict) else None
        if isinstance(run, dict) and isinstance(run.get("timestamp"), str):
            out.append((path, run))
    return out


def _read_duration(envelope_path: Path) -> float | None:
    sidecar = envelope_path.with_name(envelope_path.name + DURATION_SUFFIX)
    try:
        return float(sidecar.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None


def load_history(results_dir: Path, *, aliases: dict[str, str], exclude: Iterable[Path] = ()) -> History:
    """Every timed cell under `results_dir`'s run directories. `aliases` maps a pinned model id to
    its tier alias; a model outside it keeps its id as the tier. `exclude` leaves directories out,
    which is how the estimate is checked against a run it did not see."""
    excluded = {Path(p).resolve() for p in exclude}
    history = History()
    for run_dir in sorted(p for p in results_dir.glob("runs*") if p.is_dir()):
        if run_dir.resolve() in excluded:
            continue
        entries = _envelope_runs(run_dir)
        timed_by_sidecar = []
        for path, run in entries:
            seconds = _read_duration(path)
            if seconds is not None:
                timed_by_sidecar.append((run, seconds))
        samples: list[Sample] = []
        if timed_by_sidecar:
            pairs = timed_by_sidecar
        elif run_dir.name.startswith("runs-dispatch-"):
            pairs = _gaps(entries)
        else:
            pairs = []
        for run, seconds in pairs:
            owner = _owner_skill(run)
            if owner is None:
                continue
            tier = aliases.get(run.get("model", ""), run.get("model", ""))
            samples.append(Sample(skill=owner, tier=tier, condition=_condition(run), seconds=seconds))
        if samples:
            history.samples.extend(samples)
            history.directories += 1
    return history


def _gaps(entries: Sequence[tuple[Path, dict[str, Any]]]) -> list[tuple[dict[str, Any], float]]:
    """Each envelope's time since the envelope before it, in timestamp order. The first envelope of a
    directory has no predecessor, so it yields no sample."""
    stamped = []
    for _, run in entries:
        try:
            stamped.append((datetime.strptime(run["timestamp"], _TIMESTAMP_FORMAT), run))
        except ValueError:
            continue
    stamped.sort(key=lambda pair: pair[0])
    return [
        (run, (when - stamped[i - 1][0]).total_seconds())
        for i, (when, run) in enumerate(stamped)
        if i > 0
    ]


@dataclass(frozen=True)
class Estimate:
    """Seconds per (skill, tier) group, in plan order, with how each group's cells were estimated."""

    groups: list[tuple[str, str, int, float, int, int, int]]
    """(skill, tier, cells, seconds, from_own_history, from_tier_history, without_history)."""
    history_cells: int
    history_directories: int

    @property
    def total_seconds(self) -> float:
        return sum(g[3] for g in self.groups)

    @property
    def longest_group_seconds(self) -> float:
        return max((g[3] for g in self.groups), default=0.0)

    @property
    def without_history(self) -> int:
        return sum(g[6] for g in self.groups)


def estimate(cells: Sequence[Any], history: History) -> Estimate:
    """`cells` are run_bench GridCells. A baseline cell is grouped with the skill whose corpus it
    runs on, because a dispatch runs both conditions for one skill and tier."""
    own, tier_wide = history.medians()
    groups: dict[tuple[str, str], list[float | int]] = {}
    order: list[tuple[str, str]] = []
    for cell in cells:
        owner = "critique-" + cell.artifact.domain
        key = (owner, cell.tier.alias)
        if key not in groups:
            groups[key] = [0, 0.0, 0, 0, 0]
            order.append(key)
        g = groups[key]
        g[0] += 1
        seconds = own.get((owner, cell.tier.alias, cell.condition))
        if seconds is not None:
            g[2] += 1
        else:
            seconds = tier_wide.get((cell.tier.alias, cell.condition))
            if seconds is not None:
                g[3] += 1
            else:
                g[4] += 1
                continue
        g[1] += seconds
    return Estimate(
        groups=[(k[0], k[1], *groups[k]) for k in order],  # type: ignore[misc]
        history_cells=len(history.samples),
        history_directories=history.directories,
    )


def _duration(seconds: float) -> str:
    minutes = round(seconds / 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h{minutes:02d}m" if hours else f"{minutes}m"


def format_estimate(result: Estimate) -> list[str]:
    """The lines `--dry-run` prints after the grid."""
    if not result.groups:
        return []
    if not result.history_cells:
        return ["bench: estimate: no timed cell in the committed history, so no estimate (E96)."]
    lines = [
        f"bench: estimate from {result.history_cells} timed cell(s) in {result.history_directories} "
        "committed run director(ies), median seconds per cell:"
    ]
    for skill, tier, count, seconds, own, tier_only, none in result.groups:
        basis = f"{own} from this skill's history, {tier_only} from the tier's"
        if none:
            basis += f", {none} with no history"
        lines.append(f"bench: estimate {skill} {tier}: {count} cell(s), about {_duration(seconds)} ({basis})")
    lines.append(
        f"bench: estimate total: about {_duration(result.total_seconds)} of cells run one after another. "
        f"Dispatched as one run per skill and tier, all at once, the longest would take about "
        f"{_duration(result.longest_group_seconds)}."
    )
    if result.without_history:
        lines.append(f"bench: estimate: {result.without_history} cell(s) have no history and are not counted.")
    lines.append(
        "bench: estimate: each cell is one CLI call, plus a retry when it fails (E81). The harness "
        "records no token or dollar figure, so the estimate is time only."
    )
    return lines
