"""Say which findings failed a gate, and what to do about them (E97).

`contract.validate --gate` used to print `valid` and an exit code, so a developer whose build failed
could not see which finding failed it. This module turns a contract-valid envelope and a gate verdict
into something a person can read, in three forms:

- `render_text`: plain text for a terminal or a build log.
- `render_markdown`: Markdown, for a GitHub Actions job summary or a pull request comment.
- `render_annotations`: GitHub Actions `::error` workflow commands.

Nothing here decides a verdict. `contract.validate.gate_exit_code` does, the caller passes the code
in, and the caller guarantees that a failure in this module never changes it.

**Every string from an envelope is untrusted here.** `evidence` quotes the artifact, and in CI the
artifact is whatever a pull request's author wrote. Printed as is, a quoted line that starts with
`::` is a workflow command to the GitHub Actions runner, `##[` is one anywhere in a line, an escape
sequence can rewrite a terminal, and raw Markdown or HTML can forge a job summary. So `one_line` is
applied to every value before it is laid out, and each renderer then escapes for its own format.
"""

from __future__ import annotations

import hashlib
import html
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Severity 3 and 4 findings are never suppressed, so an envelope can carry any number of them.
MAX_LISTED = 50

# How many further locations of one finding are named before the rest are counted.
MAX_INSTANCES = 5

# GitHub shows at most ten error annotations per step and drops the rest without saying so. The tenth
# is spent on saying so.
MAX_ANNOTATIONS = 10

# GitHub cuts an annotation's message at 4,096 characters. Evidence is the only field long enough to
# push the fix out of view.
MAX_ANNOTATION_EVIDENCE = 500

# GitHub rejects a step's whole job summary above 1 MiB. Staying below it by a margin leaves room for
# whatever else the step writes.
MAX_SUMMARY_BYTES = 1_000_000

# Joiners that legitimate text needs (Persian, Indic scripts, emoji). Every other invisible format
# character, including the ones that reorder text on screen, is shown as an escape.
_KEPT_FORMAT_CHARACTERS = {chr(0x200C), chr(0x200D)}

# How a scripted lane ends a location that has a line. A judged location also cites lines, but in many
# forms, often several at once, and it is the model's claim rather than a measurement. Pinning an
# annotation to one of them would point at the wrong place with confidence.
_SCRIPTED_LINE = re.compile(r"\bline ([1-9][0-9]{0,6})$")

# Text GitHub turns into something live in prose. A backslash disarms Markdown's own punctuation. It
# does not disarm math (`$`), mentions and email addresses (`@`), issue references (`#1`, `GH-1`), or
# links and emoji (`:`, `www.`), which GitHub finds after Markdown is parsed; a span around the
# character does, because none of those patterns match across an element.
_MARKDOWN_SPECIAL = re.compile(r"([\\`*_\[\]|~])|([$@#:]|www(?=\.)|GH(?=-\d))", re.IGNORECASE)

# An issue message can quote a whole field. Its start says what was quoted and its end says why it was
# refused, so a long one loses its middle.
_ISSUE_HEAD, _ISSUE_TAIL = 700, 300


@dataclass(frozen=True)
class GateReport:
    """A gate verdict and the findings behind it."""

    code: int
    threshold: int
    severity_4: int
    severity_3: int
    findings: tuple[dict[str, Any], ...]
    artifact: str
    artifact_sha256: str
    skill: str
    skill_version: str

    @property
    def failed(self) -> bool:
        return self.code != 0


def build_report(envelope: dict[str, Any], *, code: int, threshold: int | None = None) -> GateReport:
    """Collect what a report needs from a contract-valid envelope.

    `code` is the exit code `gate_exit_code` returned, and `threshold` the override it was given. The
    failing findings are every severity-4 finding, plus every severity-3 finding when their count is
    above the threshold. No single severity-3 finding is the one that crossed it, so all are listed.
    """
    run, summary = envelope["run"], envelope["summary"]
    effective = threshold if threshold is not None else int(summary["severity_3_threshold"])
    fours = [f for f in envelope["findings"] if f["severity"] == 4]
    threes = [f for f in envelope["findings"] if f["severity"] == 3]
    failing = fours + (threes if len(threes) > effective else [])
    return GateReport(
        code=code,
        threshold=effective,
        severity_4=len(fours),
        severity_3=len(threes),
        findings=tuple(failing) if code else (),
        artifact=run["artifact"],
        artifact_sha256=run["artifact_sha256"],
        skill=run["skill"],
        skill_version=run["skill_version"],
    )


# --------------------------------------------------------------------------
# Making untrusted text safe to lay out
# --------------------------------------------------------------------------


def _visible(character: str) -> str:
    if character.isprintable():
        return character
    if character == "\n":
        return "\\n"
    if character == "\r":
        return "\\r"
    if character == "\t":
        return " "
    category = unicodedata.category(character)
    hidden = category in ("Cc", "Cs", "Zl", "Zp") or (
        category == "Cf" and character not in _KEPT_FORMAT_CHARACTERS
    )
    if not hidden:
        return character
    point = ord(character)
    if point <= 0xFF:
        return f"\\x{point:02x}"
    return f"\\u{point:04x}" if point <= 0xFFFF else f"\\U{point:08x}"


def one_line(text: str) -> str:
    """`text` as one printable line: line breaks, control characters, lone surrogates and invisible
    formatting characters become visible escapes, and a tab becomes a space."""
    if text.isprintable():
        return text
    return "".join(_visible(character) for character in text)


def log_line(text: str) -> str:
    """`text` as one line a GitHub Actions runner will not read as a workflow command.

    The runner accepts `::command::` at the start of a line, ignoring leading whitespace, and the
    older `##[command]` anywhere in one. A space inside either marker disarms it and stays readable.
    """
    line = one_line(text).replace("##[", "## [")
    return re.sub(r"^(\s*)::", r"\1: :", line)


def issue_line(text: str) -> str:
    """`log_line` for a message that may quote a field of any length."""
    if len(text) > _ISSUE_HEAD + _ISSUE_TAIL:
        text = f"{text[:_ISSUE_HEAD]} [...] {text[-_ISSUE_TAIL:]}"
    return log_line(text)


def _disarm(match: re.Match[str]) -> str:
    return f"\\{match[1]}" if match[1] else f"<span>{match[2]}</span>"


def _markdown_text(text: str) -> str:
    return _MARKDOWN_SPECIAL.sub(_disarm, html.escape(one_line(text), quote=False))


def _markdown_code(text: str) -> str:
    """A code span no content can close: its fence is longer than any backtick run inside."""
    line = one_line(text)
    longest = max((len(run) for run in re.findall(r"`+", line)), default=0)
    fence = "`" * (longest + 1)
    return f"{fence} {line} {fence}"


def _shorten(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 3] + "..."


# --------------------------------------------------------------------------
# Shared wording
# --------------------------------------------------------------------------


def _count(number: int, severity: int) -> str:
    return f"{number} severity-{severity} finding{'' if number == 1 else 's'}"


def headline(report: GateReport) -> str:
    """One line that says whether the gate passed, and which counts decided it."""
    counts = f"{_count(report.severity_4, 4)}, {_count(report.severity_3, 3)}"
    verdict = f"gate failed (exit {report.code})" if report.failed else "gate passed"
    return f"{verdict}: {counts}; {report.threshold} severity-3 allowed"


def _source(report: GateReport) -> str:
    return f"{report.artifact}, checked by {report.skill} {report.skill_version}"


def _excused(report: GateReport) -> str | None:
    """A line about severity-3 findings that are present but did not fail the gate."""
    if not report.failed or not report.severity_3 or report.severity_3 > report.threshold:
        return None
    return f"{_count(report.severity_3, 3)} within the allowed {report.threshold}, not listed."


def _instances(finding: dict[str, Any]) -> str | None:
    instances = finding.get("instances")
    if not instances:
        return None
    named = "; ".join(one_line(item["location"]) for item in instances[:MAX_INSTANCES])
    rest = len(instances) - MAX_INSTANCES
    return f"{named}; and {rest} more" if rest > 0 else named


# --------------------------------------------------------------------------
# Renderers
# --------------------------------------------------------------------------


def render_text(report: GateReport) -> str:
    """Plain text for a terminal or a log. Every line is safe to print on a CI runner."""
    lines = [headline(report), f"  {_source(report)}"]
    for number, finding in enumerate(report.findings[:MAX_LISTED], start=1):
        lines += [
            "",
            f"  {number}. severity {finding['severity']}  {finding['criterion']}  ({finding['id']})",
            f"     where:    {finding['location']}",
            f"     evidence: {finding['evidence']}",
            f"     problem:  {finding['violation']}",
            f"     fix:      {finding['fix']}",
        ]
        also = _instances(finding)
        if also:
            lines.append(f"     also at:  {also}")
    trailer = _trailer(report, MAX_LISTED)
    if trailer:
        lines += ["", *(f"  {line}" for line in trailer)]
    return "\n".join(log_line(line) for line in lines)


def _trailer(report: GateReport, limit: int) -> list[str]:
    hidden = len(report.findings) - limit
    lines = [f"{hidden} more failing findings are in the envelope."] if hidden > 0 else []
    excused = _excused(report)
    return lines + ([excused] if excused else [])


def render_markdown(report: GateReport, *, limit: int = MAX_LISTED) -> str:
    """A Markdown section, headed by the artifact, that can be appended to other sections.

    Its lines are log-safe as well as inert Markdown, because `--report markdown` prints them to a
    stdout that a runner may be reading."""
    line = headline(report)
    parts = [
        f"### Critique {'gate failed' if report.failed else 'gate passed'}: {_markdown_code(report.artifact)}",
        "",
        f"{line[0].upper()}{line[1:]}. Checked by {_markdown_code(f'{report.skill} {report.skill_version}')}.",
    ]
    for number, finding in enumerate(report.findings[:limit], start=1):
        parts += [
            "",
            f"#### {number}. {_markdown_text(finding['criterion'])}, severity {finding['severity']}",
            "",
            f"- **Problem:** {_markdown_text(finding['violation'])}",
            f"- **Where:** {_markdown_text(finding['location'])}",
            f"- **Evidence:** {_markdown_code(finding['evidence'])}",
            f"- **Fix:** {_markdown_text(finding['fix'])}",
            f"- **Finding:** {_markdown_code(finding['id'])}",
        ]
        also = _instances(finding)
        if also:
            parts.append(f"- **Also at:** {_markdown_text(also)}")
    for note in _trailer(report, limit):
        parts += ["", note]
    return "\n".join(log_line(part) for part in parts) + "\n"


def _escape_data(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _escape_property(text: str) -> str:
    return _escape_data(text).replace(":", "%3A").replace(",", "%2C")


def error_command(message: str, **properties: str | int) -> str:
    """One `::error` workflow command, escaped the way GitHub's own toolkit escapes it."""
    listed = ",".join(f"{key}={_escape_property(str(value))}" for key, value in properties.items())
    return f"::error {listed}::{_escape_data(message)}" if listed else f"::error::{_escape_data(message)}"


def _annotation_target(report: GateReport, base: Path, workspace: Path) -> tuple[str | None, bool]:
    """The artifact's path from the workspace root, and whether it is the version that was checked.

    An envelope's artifact path is relative to wherever the skill ran. An annotation is attached to a
    file only when that path names one inside the workspace, and to a line only when the file still
    has the checked bytes, because a line number in a changed file points at the wrong place.
    """
    try:
        target = (base / report.artifact).resolve()
        relative = target.relative_to(workspace.resolve()).as_posix()
        if not target.is_file():
            return None, False
        with target.open("rb") as handle:
            unchanged = hashlib.file_digest(handle, "sha256").hexdigest() == report.artifact_sha256
    except (OSError, ValueError, RuntimeError):  # RuntimeError: a symlink loop, before Python 3.13
        return None, False
    return relative, unchanged


def _line_properties(finding: dict[str, Any]) -> dict[str, int]:
    """The line a scripted finding was measured at, or nothing."""
    # A location that also names a second place, "...; also #other, line 62", annotates the first.
    location = finding["location"].split("; also ", 1)[0]
    anchor = _SCRIPTED_LINE.search(location) if finding["lane"] == "scripted" else None
    return {"line": int(anchor[1])} if anchor else {}


def render_annotations(report: GateReport, *, base: Path, workspace: Path) -> str:
    """One `::error` command per failing finding, up to the number GitHub will show."""
    if not report.findings:
        return ""
    path, unchanged = _annotation_target(report, base, workspace)
    shown = len(report.findings)
    if shown > MAX_ANNOTATIONS:
        shown = MAX_ANNOTATIONS - 1
    commands = []
    for finding in report.findings[:shown]:
        properties: dict[str, str | int] = {}
        if path is not None:
            properties["file"] = one_line(path)
            if unchanged:
                properties.update(_line_properties(finding))
        properties["title"] = f"Severity {finding['severity']}: {finding['criterion']} ({report.skill})"
        message = [
            one_line(finding["violation"]),
            f"Fix: {one_line(finding['fix'])}",
            f"Where: {one_line(report.artifact)}, {one_line(finding['location'])}",
            f"Evidence: {_shorten(one_line(finding['evidence']), MAX_ANNOTATION_EVIDENCE)}",
        ]
        commands.append(error_command("\n".join(message), **properties))
    hidden = len(report.findings) - shown
    if hidden:
        commands.append(
            error_command(
                f"{hidden} more failing findings in {one_line(report.artifact)}. GitHub shows ten "
                f"annotations per step; the log and the job summary list more.",
                title=f"More findings ({report.skill})",
            )
        )
    return "\n".join(commands)


def append_summary(report: GateReport, summary_path: Path) -> bool:
    """Append the Markdown report to a job summary file, keeping the file under GitHub's limit.

    Lists fewer findings when the full section does not fit. Returns False when not even the headline
    fits, in which case nothing is written: going over the limit loses the whole step's summary.
    """
    if summary_path.exists() and not summary_path.is_file():
        raise OSError(f"'{summary_path}' is not a regular file")
    used = summary_path.stat().st_size if summary_path.exists() else 0
    limit = MAX_LISTED
    while True:
        section = ("\n" + render_markdown(report, limit=limit)).encode("utf-8")
        if used + len(section) <= MAX_SUMMARY_BYTES:
            break
        if limit == 0:
            return False
        limit //= 2
    with summary_path.open("ab") as handle:
        handle.write(section)
    return True
