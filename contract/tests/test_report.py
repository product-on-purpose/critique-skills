"""E97: a failing gate says which findings failed it (contract/report.py and the `--report` flag).

Two groups matter most. The hostile-input tests hold that nothing an envelope quotes can become a
workflow command, a terminal escape, or live Markdown. The exit-code tests hold that no report, and
no failure to write one, changes the verdict."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from contract import report as gate_report
from contract import validate
from contract.validate import main

from .fixtures import envelope_for, findings_with_severities

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _outside_github(monkeypatch):
    """CI sets these for real. A test that wants them sets them itself."""
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.delenv("GITHUB_WORKSPACE", raising=False)


def _envelope(severities, *, threshold=0, **finding_overrides):
    findings = findings_with_severities(severities)
    for finding in findings:
        finding.update(finding_overrides)
    fours, threes = severities.count(4), severities.count(3)
    gate = "fail" if fours or threes > threshold else "pass"
    return envelope_for(findings, gate=gate, severity_3_threshold=threshold)


def _write(tmp_path, doc, name="envelope.json"):
    path = tmp_path / name
    path.write_text(json.dumps(doc), encoding="utf-8")
    return str(path)


def _report(envelope, code, threshold=None):
    return gate_report.build_report(envelope, code=code, threshold=threshold)


# --------------------------------------------------------------------------
# What a developer sees
# --------------------------------------------------------------------------


def test_failing_gate_names_rule_severity_place_evidence_and_fix_by_default(tmp_path, capsys):
    envelope = _envelope([4])
    finding = envelope["findings"][0]

    assert main([_write(tmp_path, envelope), "--gate"]) == 1

    out, err = capsys.readouterr()
    assert out == "valid\n", "stdout is what scripts read, so the default report must not touch it"
    assert "gate failed (exit 1): 1 severity-4 finding, 0 severity-3 findings" in err
    for field in ("criterion", "location", "evidence", "violation", "fix"):
        assert finding[field] in err


def test_passing_gate_prints_nothing_new_by_default(tmp_path, capsys):
    assert main([_write(tmp_path, _envelope([1, 2])), "--gate"]) == 0
    assert capsys.readouterr() == ("valid\n", "")


def test_only_the_findings_that_failed_the_gate_are_listed():
    listed = lambda severities, code, threshold: [  # noqa: E731
        f["severity"] for f in _report(_envelope(severities, threshold=threshold), code).findings
    ]
    assert listed([2, 3, 4, 3, 1], 1, 0) == [4, 3, 3], "both reasons count, most severe first"
    assert listed([3, 4], 1, 1) == [4], "a severity-3 finding within the threshold did not fail it"
    assert listed([3, 3], 2, 1) == [3, 3], "no one severity-3 finding is the one that crossed"
    assert listed([3], 0, 1) == [], "a passing gate has no failing findings"


def test_excused_severity_3_findings_are_counted_not_hidden():
    text = gate_report.render_text(_report(_envelope([4, 3], threshold=1), 1))
    assert "1 severity-3 finding within the allowed 1, not listed." in text


def test_threshold_override_decides_what_is_listed(tmp_path, capsys):
    path = _write(tmp_path, _envelope([3], threshold=1))
    assert main([path, "--gate", "--threshold", "0"]) == 2
    assert "gate failed (exit 2): 0 severity-4 findings, 1 severity-3 finding; 0 severity-3 allowed" in (
        capsys.readouterr().err
    )


def test_long_lists_are_cut_and_say_so():
    report = _report(_envelope([3] * 60), 2)
    text = gate_report.render_text(report)
    assert "\n  50. severity 3" in text and "\n  51. severity 3" not in text
    assert "10 more failing findings are in the envelope." in text
    assert "10 more failing findings are in the envelope." in gate_report.render_markdown(report)


def test_further_instances_are_named_then_counted():
    envelope = _envelope([4])
    envelope["findings"][0]["instances"] = [{"location": f"line {n}"} for n in range(1, 8)]
    text = gate_report.render_text(_report(envelope, 1))
    assert "also at:  line 1; line 2; line 3; line 4; line 5; and 2 more" in text


def test_markdown_goes_to_stdout_alone_so_it_can_be_redirected(tmp_path, capsys):
    path = _write(tmp_path, _envelope([4]))
    assert main([path, "--gate", "--report", "markdown"]) == 1
    out = capsys.readouterr().out
    assert out.startswith("### Critique gate failed: ` docs/prd.md `")
    assert "valid\n" not in out


# --------------------------------------------------------------------------
# GitHub Actions
# --------------------------------------------------------------------------


def _github(tmp_path, monkeypatch, envelope, *extra):
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("GITHUB_WORKSPACE", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    code = main([_write(tmp_path, envelope), "--gate", "--report", "github", *extra])
    return code, summary.read_text(encoding="utf-8") if summary.exists() else None


def test_github_report_annotates_and_appends_to_the_summary(tmp_path, monkeypatch, capsys):
    (tmp_path / "summary.md").write_text("earlier step output", encoding="utf-8")
    code, summary = _github(tmp_path, monkeypatch, _envelope([4]))
    out = capsys.readouterr().out
    assert code == 1
    assert out.splitlines()[0] == "valid"
    assert out.splitlines()[1].startswith("::error title=Severity 4%3A ")
    assert summary.startswith("earlier step output\n### Critique gate failed")


def test_github_report_on_a_pass_writes_a_summary_and_no_annotation(tmp_path, monkeypatch, capsys):
    code, summary = _github(tmp_path, monkeypatch, _envelope([2]))
    assert code == 0
    assert capsys.readouterr() == ("valid\n", "")
    assert "### Critique gate passed" in summary


def test_annotation_points_at_the_line_only_when_the_file_is_the_one_checked(tmp_path, monkeypatch, capsys):
    page = tmp_path / "docs" / "prd.md"
    page.parent.mkdir()
    page.write_bytes(b"one\ntwo\nthree\n")
    envelope = _envelope([4], location="#total, <p> element, line 2")
    envelope["run"]["artifact_sha256"] = hashlib.sha256(page.read_bytes()).hexdigest()

    _github(tmp_path, monkeypatch, envelope)
    assert "::error file=docs/prd.md,line=2,title=" in capsys.readouterr().out

    page.write_bytes(b"a new first line\none\ntwo\nthree\n")
    _github(tmp_path, monkeypatch, envelope)
    assert "::error file=docs/prd.md,title=" in capsys.readouterr().out


@pytest.mark.parametrize("artifact", ["../outside.md", "docs", "missing.md"])
def test_annotation_names_no_file_it_cannot_stand_behind(tmp_path, monkeypatch, capsys, artifact):
    work = tmp_path / "work"
    (work / "docs").mkdir(parents=True)
    (tmp_path / "outside.md").write_text("x", encoding="utf-8")
    envelope = _envelope([4])
    envelope["run"]["artifact"] = artifact
    _github(work, monkeypatch, envelope)
    assert "file=" not in capsys.readouterr().out


@pytest.mark.parametrize(
    ("lane", "location", "expected"),
    [
        ("scripted", "Terminology Notes, line 51", {"line": 51}),
        ("judged", "Terminology Notes, line 51", {}),
        ("scripted", "#name, <input>, line 11; also #legal, <input>, line 62", {"line": 11}),
        ("scripted", "lines 12 and 40", {}),
        ("scripted", "line 1,204", {}),
        ("scripted", "line 5.2", {}),
        ("scripted", "line 3 of the second code block", {}),
        ("scripted", "line 0", {}),
        ("scripted", "the headline 5", {}),
        ("scripted", "Section 2", {}),
    ],
)
def test_only_a_scripted_findings_own_line_is_used(lane, location, expected):
    assert gate_report._line_properties({"lane": lane, "location": location}) == expected


def test_annotation_path_is_resolved_from_where_the_gate_ran(tmp_path):
    """A job may run in a subdirectory, and GitHub wants the path from the workspace root."""
    page = tmp_path / "app" / "docs" / "prd.md"
    page.parent.mkdir(parents=True)
    page.write_text("x", encoding="utf-8")
    out = gate_report.render_annotations(_report(_envelope([4]), 1), base=tmp_path / "app", workspace=tmp_path)
    assert "file=app/docs/prd.md," in out


def test_the_gate_resolves_the_artifact_from_its_own_directory(tmp_path, monkeypatch, capsys):
    page = tmp_path / "app" / "docs" / "prd.md"
    page.parent.mkdir(parents=True)
    page.write_text("x", encoding="utf-8")
    monkeypatch.setenv("GITHUB_WORKSPACE", str(tmp_path))
    monkeypatch.chdir(tmp_path / "app")
    main([_write(tmp_path, _envelope([4])), "--gate", "--report", "github"])
    assert "file=app/docs/prd.md," in capsys.readouterr().out


def test_a_symlink_loop_at_the_artifact_costs_only_the_file_name(tmp_path, monkeypatch, capsys):
    loop = tmp_path / "docs" / "prd.md"
    loop.parent.mkdir()
    try:
        loop.symlink_to(loop)
    except OSError:
        pytest.skip("this account cannot create symlinks")
    code, summary = _github(tmp_path, monkeypatch, _envelope([4]))
    assert code == 1 and "gate failed" in summary
    assert "::error title=" in capsys.readouterr().out


def test_one_failing_part_does_not_take_the_others_with_it(tmp_path, monkeypatch, capsys):
    def broken(*args, **kwargs):
        raise RuntimeError("boom\n::error::x")

    monkeypatch.setattr(gate_report, "render_annotations", broken)
    code, summary = _github(tmp_path, monkeypatch, _envelope([4]))
    err = capsys.readouterr().err
    assert code == 1 and "gate failed" in summary and "RuntimeError: boom" in err
    assert _command_lines(err) == []


def test_annotations_stop_at_the_number_github_shows_and_say_so(tmp_path):
    render = lambda n: gate_report.render_annotations(  # noqa: E731
        _report(_envelope([4] * n), 1), base=tmp_path, workspace=tmp_path
    ).splitlines()
    assert len(render(10)) == 10 and "more failing" not in render(10)[-1]
    assert len(render(11)) == 10 and "2 more failing findings" in render(11)[-1]


def test_github_report_marks_an_unusable_envelope_as_a_pipeline_problem(tmp_path, monkeypatch, capsys):
    broken = _envelope([4])
    del broken["findings"][0]["fix"]
    code, summary = _github(tmp_path, monkeypatch, broken)
    out = capsys.readouterr().out
    assert code == 3 and summary is None
    assert out.startswith("::error title=The critique gate could not reach a verdict::")


@pytest.mark.parametrize("flag", [["--report", "github"], ["--report=github"], ["--rep", "github"]])
def test_every_usage_error_is_annotated(tmp_path, capsys, flag):
    good = _write(tmp_path, _envelope([1]))
    for argv in (["absent.json"], [good, "--threshold", "-1"], [good, "--threshold", "x"], [good, "--nope"]):
        assert main([*argv, "--gate", *flag]) == 4
        assert capsys.readouterr().out.startswith("::error title=The critique gate could not reach a verdict::")


def test_a_missing_dependency_is_annotated(tmp_path, monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "jsonschema", None)
    validate._root_validator.cache_clear()
    try:
        assert main([_write(tmp_path, _envelope([4])), "--gate", "--report", "github"]) == 4
    finally:
        validate._root_validator.cache_clear()
    out, err = capsys.readouterr()
    assert "jsonschema" in out and out.startswith("::error title=The critique gate could not")
    assert "pip install" in err


@pytest.mark.parametrize("gate", ["--gate", "--gat", "--g"])
def test_an_abbreviated_gate_flag_keeps_the_gate_exit_codes(tmp_path, gate):
    assert main([str(tmp_path / "absent.json"), gate]) == 4


def test_a_document_nested_too_deeply_is_a_usage_error_not_severity_4(tmp_path, capsys):
    path = tmp_path / "deep.json"
    path.write_text("[" * 200_000 + "]" * 200_000, encoding="utf-8")
    assert main([str(path), "--gate"]) == 4
    assert "nested too deeply" in capsys.readouterr().err


def test_a_long_validation_error_keeps_its_start_and_its_reason(tmp_path, capsys):
    path = _write(tmp_path, _envelope([4], evidence="x" * 100_000))
    assert main([path, "--gate", "--report", "github"]) == 3
    out, err = capsys.readouterr()
    assert len(out) < 2_000 and len(err) < 2_000
    assert "findings[0].evidence" in err and "is too long" in err


def test_annotation_evidence_is_cut_so_the_message_fits(tmp_path):
    out = gate_report.render_annotations(
        _report(_envelope([4], evidence="x" * 2000), 1), base=tmp_path, workspace=tmp_path
    )
    assert out.endswith("x" * 497 + "...")


def test_the_limits_are_githubs():
    """GitHub rejects a step summary over 1 MiB and drops error annotations after the tenth."""
    assert gate_report.MAX_SUMMARY_BYTES < 1024 * 1024
    assert gate_report.MAX_ANNOTATIONS == 10


def test_annotation_escaping_matches_githubs_toolkit():
    assert gate_report.error_command("50% a\nb: c, d", title="a: b, 5%") == (
        "::error title=a%3A b%2C 5%25::50%25 a%0Ab: c, d"
    )


def test_summary_lists_fewer_findings_rather_than_overflow(tmp_path, monkeypatch):
    summary = tmp_path / "summary.md"
    report = _report(_envelope([4] * 40, evidence="x" * 2000), 1)
    monkeypatch.setattr(gate_report, "MAX_SUMMARY_BYTES", 30_000)
    assert gate_report.append_summary(report, summary)
    text = summary.read_text(encoding="utf-8")
    assert summary.stat().st_size <= 30_000
    assert "28 more failing findings are in the envelope." in text

    monkeypatch.setattr(gate_report, "MAX_SUMMARY_BYTES", summary.stat().st_size + 10)
    before = summary.read_bytes()
    assert not gate_report.append_summary(report, summary)
    assert summary.read_bytes() == before


# --------------------------------------------------------------------------
# Hostile input: the artifact's author controls what evidence says
# --------------------------------------------------------------------------

HOSTILE = (
    "quote\n::stop-commands::x\r\n  ::add-mask::a ##[error]b \x1b[2J \u202egnp.exe \u2028 \x85 "
    "```` </details><img src=x onerror=alert(1)> [click](https://evil.example) | $x$ 100% %0A::error::z"
)


def _command_lines(output):
    """Lines a GitHub Actions runner would execute: `::` at the start after any leading whitespace,
    or `##[` anywhere, over every kind of line break."""
    return [
        line for line in re.split(r"\r\n|\r|\n", output) if line.lstrip().startswith("::") or "##[" in line
    ]


def _parts(text):
    """Every place an envelope or a caller can put text, all hostile at once."""
    envelope = _envelope([4], evidence=text, violation=text, fix=text, location=text[:390].strip())
    envelope["findings"][0]["instances"] = [{"location": text[:390].strip()}, {"location": "b\n" + text[:380].strip()}]
    envelope["run"]["artifact"] = "docs/##[error]a, ::b.md"
    return envelope


def test_markdown_on_stdout_cannot_issue_a_workflow_command(tmp_path, capsys):
    """`--report markdown` prints to a stdout the runner may be reading, for example through tee."""
    assert main([_write(tmp_path, _parts(HOSTILE)), "--gate", "--report", "markdown"]) == 1
    out, err = capsys.readouterr()
    assert _command_lines(out) == [] and _command_lines(err) == []


@pytest.mark.parametrize("content", ["{nope", b"\xff\xfe\xfa".decode("latin-1"), None])
def test_a_file_name_cannot_issue_a_workflow_command(tmp_path, capsys, content):
    """`for envelope in critique/*.json` lets a pull request choose the name. The name is passed
    straight to main() because Windows cannot create such a file."""
    name = "a\n::error::pwned##[error].json"
    with pytest.MonkeyPatch.context() as patch:
        if content is not None:
            def read(path):
                return json.loads(content)
            patch.setattr(validate, "load_document", read)
        assert main([name, "--gate", "--report", "github"]) == 4
    out, err = capsys.readouterr()
    assert _command_lines(err) == []
    assert len(_command_lines(out)) == 1 and out.count("\n") == 1


def test_a_document_key_cannot_start_a_line_with_a_command(tmp_path, capsys):
    path = _write(tmp_path, {" ::error::k\u2014": 1})
    assert main([path, "--gate"]) == 3
    assert _command_lines(capsys.readouterr().err) == []


def test_quoted_text_cannot_issue_a_workflow_command(tmp_path, monkeypatch, capsys):
    code, _ = _github(tmp_path, monkeypatch, _parts(HOSTILE))
    out, err = capsys.readouterr()
    assert code == 1
    assert _command_lines(err) == []
    commands = _command_lines(out)
    assert len(commands) == 1 and commands[0].startswith("::error title=")
    assert not re.search("[\x00-\x09\x0b-\x1f\u2028\u202e]", out), "no field reaches the log unescaped"
    assert commands[0].count("%0A") == 3, "four lines: a line break inside a field is shown, not sent"


def test_validation_errors_cannot_issue_a_workflow_command(tmp_path, capsys):
    envelope = _envelope([4])
    envelope["findings"][0]["selector"] = {"\n::add-mask::a\u2014": "##[error]\u2014"}
    assert main([_write(tmp_path, envelope), "--gate", "--report", "github"]) == 3
    out, err = capsys.readouterr()
    assert _command_lines(err) == []
    assert len(_command_lines(out)) == 1


def test_control_and_reordering_characters_are_shown_not_sent():
    line = gate_report.one_line(HOSTILE + "\ud800")
    assert not re.search("[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069\ud800-\udfff]", line)
    assert "\\x1b[2J" in line and "\\u202e" in line and "\\ud800" in line


def test_ordinary_text_is_left_alone():
    for text in ("café - 日本語 → ok", "\U0001f469\u200d\U0001f4bb types", 'aria-label="Buy"', "a::b"):
        assert gate_report.log_line(text) == text


def test_markdown_carries_no_live_markup_from_a_finding():
    """Checked per field, because each field is escaped on its own line of code. The patterns are the
    ones GitHub makes live after Markdown is parsed, which a backslash does not stop."""
    live = HOSTILE + " @octocat a@b.example www.evil.example #1 GH-1 :rocket:"
    markdown = gate_report.render_markdown(_report(_parts(live), 1))
    for label in ("Problem", "Where", "Fix", "Also at"):
        line = next(line for line in markdown.splitlines() if line.startswith(f"- **{label}:**"))
        text = line.removeprefix(f"- **{label}:** ")
        assert "<img" not in text and "</details>" not in text, label
        assert not re.search(r"(?<!\\)[\[\]`|]", text), f"{label}: unescaped Markdown punctuation"
        assert not re.search(r"[$@#:]", re.sub(r"<span>[$@#:]</span>", "", text)), label
        assert "www." not in text and "GH-" not in text, label
    evidence = next(line for line in markdown.splitlines() if line.startswith("- **Evidence:**"))
    fence = re.search(r"`+", evidence).group()
    assert len(fence) == 5 and evidence.count(fence) == 2, "a longer fence than any run inside"


# --------------------------------------------------------------------------
# The verdict never depends on the report
# --------------------------------------------------------------------------


@pytest.mark.parametrize("style", ["text", "markdown", "github"])
@pytest.mark.parametrize(("severities", "expected"), [([1], 0), ([4], 1), ([3], 2)])
def test_every_style_keeps_the_exit_code(tmp_path, monkeypatch, style, severities, expected):
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "summary.md"))
    path = _write(tmp_path, _envelope(severities))
    assert main([path, "--gate", "--report", style]) == expected


@pytest.mark.parametrize(("severities", "expected"), [([1], 0), ([4], 1), ([3], 2)])
def test_an_unwritable_summary_does_not_change_the_exit_code(tmp_path, monkeypatch, capsys, severities, expected):
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "no" / "such" / "dir.md"))
    assert main([_write(tmp_path, _envelope(severities)), "--gate", "--report", "github"]) == expected
    assert "the exit code is not affected" in capsys.readouterr().err


def test_github_report_outside_github_says_the_summary_was_skipped(tmp_path, capsys):
    assert main([_write(tmp_path, _envelope([4])), "--gate", "--report", "github"]) == 1
    assert "GITHUB_STEP_SUMMARY is not set" in capsys.readouterr().err


def test_report_without_gate_is_a_usage_error(tmp_path, capsys):
    assert main([_write(tmp_path, _envelope([1])), "--report", "text"]) == 1
    assert "--report needs --gate" in capsys.readouterr().err


@pytest.mark.parametrize("style", ["text", "markdown", "github"])
def test_text_the_code_page_lacks_does_not_change_the_exit_code(tmp_path, style):
    """The E84 and E87 failure: an encoding error escapes as a traceback and exit 1, which reads as
    a severity-4 finding. Here a severity-3 failure must stay exit 2 under a cp1252 pipe."""
    path = _write(tmp_path, _envelope([3], evidence="arrow \u2192 \u65e5\u672c \ud800 end"))
    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT), "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    env["GITHUB_STEP_SUMMARY"] = str(tmp_path / "summary.md")
    done = subprocess.run(
        [sys.executable, "-m", "contract.validate", path, "--gate", "--report", style],
        cwd=tmp_path, env=env, capture_output=True, timeout=60,
    )
    assert done.returncode == 2, done.stderr
    assert "Traceback" not in done.stderr.decode("utf-8")
    assert "arrow \u2192 \u65e5\u672c \\ud800 end" in done.stderr.decode("utf-8")


# --------------------------------------------------------------------------
# A log stream that breaks: the reviewer's `--gate 2>&1 | head -1`
# --------------------------------------------------------------------------


def _gate_process(tmp_path, envelope, *flags, unbuffered, **streams):
    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT)}
    env.pop("PYTHONUNBUFFERED", None)
    if unbuffered:
        env["PYTHONUNBUFFERED"] = "1"
    argv = [sys.executable, "-m", "contract.validate", _write(tmp_path, envelope), "--gate", *flags]
    return subprocess.run(argv, cwd=tmp_path, env=env, timeout=60, **streams)


@pytest.mark.parametrize("unbuffered", [False, True])
@pytest.mark.parametrize("broken", ["stdout", "stderr", "both"])
@pytest.mark.parametrize("style", ["text", "markdown", "github"])
@pytest.mark.parametrize(("severities", "expected"), [([1], 0), ([3], 2)])
def test_a_reader_that_went_away_does_not_change_the_exit_code(
    tmp_path, unbuffered, broken, style, severities, expected
):
    read_end, write_end = os.pipe()
    os.close(read_end)
    try:
        streams = {
            name: write_end if broken in (name, "both") else subprocess.DEVNULL for name in ("stdout", "stderr")
        }
        done = _gate_process(tmp_path, _envelope(severities), "--report", style, unbuffered=unbuffered, **streams)
    finally:
        os.close(write_end)
    assert done.returncode == expected


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="needs /dev/full")
@pytest.mark.parametrize("unbuffered", [False, True])
def test_a_full_disk_does_not_change_the_exit_code(tmp_path, unbuffered):
    with open("/dev/full", "wb") as full:
        done = _gate_process(tmp_path, _envelope([3]), unbuffered=unbuffered, stdout=subprocess.DEVNULL, stderr=full)
    assert done.returncode == 2


def test_a_closed_stderr_does_not_send_the_report_to_stdout(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "stderr", None)
    assert main([_write(tmp_path, _envelope([4])), "--gate"]) == 1
    assert capsys.readouterr().out == "valid\n"


def test_valid_comes_before_the_report_in_a_merged_log(tmp_path):
    done = _gate_process(
        tmp_path, _envelope([4]), unbuffered=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    assert done.stdout.decode("utf-8").splitlines()[0] == "valid"


@pytest.mark.parametrize(
    "text",
    ['{"x": ' + "9" * 5000 + "}", '{"run": {}, "findings": [], "summary": {"severity_3_threshold": 1e999}}'],
    ids=["too many digits", "infinity"],
)
def test_a_number_too_large_to_convert_is_not_a_severity_4_failure(tmp_path, capsys, text):
    path = tmp_path / "huge.json"
    path.write_text(text, encoding="utf-8")
    assert main([str(path), "--gate", "--report", "github"]) == 4
    out, err = capsys.readouterr()
    assert "could not be checked" in err and out.startswith("::error title=The critique gate could not")


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="needs /dev/full")
def test_a_report_lost_to_a_full_disk_says_so(tmp_path):
    with open("/dev/full", "wb") as full:
        done = _gate_process(tmp_path, _envelope([1]), "--report", "markdown", unbuffered=False, stdout=full, stderr=subprocess.PIPE)
    assert done.returncode == 0 and b"standard output could not be written" in done.stderr


def test_a_stream_without_a_descriptor_is_survivable(tmp_path, monkeypatch):
    class Broken:
        def write(self, text):
            raise OSError("gone")

    monkeypatch.setattr(sys, "stdout", Broken())
    assert main([_write(tmp_path, _envelope([3])), "--gate"]) == 2
