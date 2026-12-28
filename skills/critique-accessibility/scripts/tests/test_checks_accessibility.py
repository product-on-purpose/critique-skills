"""Tests for this skill's scripts/checks.py scripted lane: the 14
WCAG 2.2 AA criteria in SKILL.md's checks.scripted.

what-it-is:   the unit suite for critique-accessibility's scripted lane
what-it-does: exercises every check function against small in-memory
              HTML fixtures: a violation is detected, a clean fixture
              produces no finding for that criterion, and the whole
              lane is deterministic across two runs
why:          the template requires pytest coverage of every scripted
              check (docs/internal/skill-template.md, "scripts/tests/")
used-by:      `python -m pytest`, and `scripts/skill-selftest.py`'s own
              pytest check when it validates this directory

`critique-accessibility` has a hyphen in its own directory name, so
`checks.py` cannot be reached with a normal `import` statement. It is
loaded here by file path via `importlib.util`, the same technique
`scripts/skill-selftest.py`'s own `_load_module` uses, and the same
reason `scripts/checks.py`'s own bootstrap puts the repository root on
`sys.path` unconditionally rather than assuming pytest already did.

The module basename carries the skill's domain (`_accessibility`) on
purpose: two skills shipping `scripts/tests/test_checks.py` collide at
pytest collection and abort the whole repository run. See
`scripts/skill-selftest.py`'s `check_test_module_names`.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from bench.metrics import resolve_html
from skills._shared.artifact import Artifact
from skills._shared.runner import run_scripted_lane

_CHECKS_PATH = Path(__file__).resolve().parents[1] / "checks.py"


def _find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "library.json").is_file():
            return candidate
    raise RuntimeError("could not locate the repository root (no library.json found above this file)")


_REPO_ROOT = _find_repo_root(Path(__file__).resolve())


def _load_checks_module():
    spec = importlib.util.spec_from_file_location("accessibility_checks_under_test", _CHECKS_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


checks = _load_checks_module()

FIXED_NOW = lambda: datetime(2026, 7, 31, 12, 0, 0, tzinfo=timezone.utc)  # noqa: E731


def _artifact(html: str) -> Artifact:
    return Artifact(path="fixture.html", text=html, sha256="0" * 64, disk_path=Path("fixture.html"))


def _by_criterion(findings, criterion):
    return [f for f in findings if f.criterion == criterion]


# ---------------------------------------------------------------------------
# A comprehensive clean page: every criterion's happy path in one
# document. The equivalent of the toy fixture's CLEAN_TEXT.
# ---------------------------------------------------------------------------

CLEAN_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<title>Quarterly Field Report</title>
</head>
<body>
<a href="#main-content">Skip to main content</a>
<header>
<nav><a href="/">Home</a></nav>
</header>
<main id="main-content">
<h1>Quarterly Field Report</h1>
<h2>Service window</h2>
<p>The crew reviews the meter log before the shift ends.</p>
<img src="crew.jpg" alt="Field crew inspecting a meter panel">
<img src="divider.png" alt="" role="presentation">
<table>
<tr><th scope="col">Region</th><th scope="col">Q1</th><th scope="col">Q2</th></tr>
<tr><th scope="row">North</th><td>12</td><td>15</td></tr>
</table>
<p><a href="/reports/full">Download the full quarterly report</a></p>
<h2>Contact</h2>
<form>
<label for="email">Email address</label>
<input id="email" type="text" autocomplete="email">
</form>
</main>
</body>
</html>
"""


def test_clean_page_has_no_findings():
    findings = checks.check(_artifact(CLEAN_PAGE))
    assert findings == []


def test_empty_artifact_has_no_findings():
    findings = checks.check(_artifact(""))
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-1.1.1: text alternatives
# ---------------------------------------------------------------------------


def test_missing_alt_is_flagged_severity_2():
    html = '<html lang="en"><body><img src="hero.jpg"></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 1
    assert findings[0].severity == 2
    assert findings[0].lane == "scripted"
    assert findings[0].confidence == "high"


def test_multiple_missing_alt_escalates_to_severity_3():
    html = '<html lang="en"><body><img src="a.jpg"><img src="b.jpg"></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 2
    assert all(f.severity == 3 for f in findings)


def test_placeholder_alt_text_is_flagged():
    html = '<html lang="en"><body><img src="a.jpg" alt="icon"></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 1
    assert "placeholder" in findings[0].violation


def test_decorative_image_is_not_flagged():
    html = '<html lang="en"><body><img src="a.jpg" alt=""></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert findings == []


def test_aria_hidden_image_is_not_flagged():
    html = '<html lang="en"><body><img src="a.jpg" aria-hidden="true"></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert findings == []


def test_descriptive_alt_text_is_not_flagged():
    html = '<html lang="en"><body><img src="a.jpg" alt="Field crew inspecting a meter panel"></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert findings == []


def test_svg_named_by_its_title_child_is_not_flagged():
    """E112: an SVG's own <title> is its accessible name (SVG-AAM)."""
    html = '<svg role="img"><title>Sales by month, rising from March</title><path d="M0 0"/></svg>'
    assert _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1") == []


@pytest.mark.parametrize("html", [
    '<svg role="img"><path d="M0 0"/></svg>',
    '<svg role="img"><title> </title></svg>',
    '<svg role="img"><g><title>One bar, not the chart</title></g></svg>',
    '<div role="img"><title>Not an svg</title></div>',
])
def test_role_img_with_no_title_of_its_own_is_still_flagged(html):
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 1
    assert "No text alternative" in findings[0].violation


def test_svg_with_a_placeholder_title_is_still_flagged():
    html = '<svg role="img"><title>Icon</title></svg>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 1
    assert "generic placeholder" in findings[0].violation


# ---------------------------------------------------------------------------
# WCAG-1.3.1: heading-level skips and table headers
# ---------------------------------------------------------------------------


def test_heading_skip_is_flagged():
    html = "<h1>Report</h1><h2>Section</h2><h4>Detail</h4>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert len(findings) == 1
    assert findings[0].severity == 2
    assert "Detail" in findings[0].location


def test_multiple_heading_skips_escalate_to_severity_3():
    html = "<h1>Report</h1><h2>A</h2><h4>B</h4><h2>C</h2><h5>D</h5>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert len([f for f in findings if "level skips" in f.violation]) == 2
    assert all(f.severity == 3 for f in findings if "level skips" in f.violation)


def test_heading_skip_fix_recommends_next_sequential_level():
    """Regression test for a stale-loop-variable defect: the fix string
    used to be built from `prev_level`/`cur_level` left over from the
    heading-pair *detection* loop rather than recomputed for the actual
    skip pair being reported, so a heading appearing after the skip (as
    this fixture has, and as the real corpus artifact
    bench/corpus/accessibility/accessibility-001.html does) silently
    corrupted the recommended level. An h2-to-h4 skip must recommend
    <h3>, the next sequential level after <h2>, never <h5>."""
    html = "<h1>Report</h1><h2>A</h2><h4>B</h4><h2>C</h2>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert len(findings) == 1
    assert findings[0].fix == "Change this heading to <h3>, or add the missing intervening heading level."


def test_multiple_heading_skips_each_recommend_their_own_prev_level():
    """A second, sharper regression case: two skips whose `prev` headings
    are at different levels. The stale-variable defect would give both
    skips the level left over from the last pair the detection loop
    examined, rather than each skip's own prev level."""
    html = "<h1>R</h1><h2>A</h2><h5>B</h5><h3>C</h3><h6>D</h6>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    skip_findings = sorted(
        (f for f in findings if "level skips" in f.violation),
        key=lambda f: f.location,
    )
    assert len(skip_findings) == 2
    fixes = {f.fix for f in skip_findings}
    assert fixes == {
        "Change this heading to <h3>, or add the missing intervening heading level.",
        "Change this heading to <h4>, or add the missing intervening heading level.",
    }


def test_sequential_headings_are_not_flagged():
    html = "<h1>Report</h1><h2>Section</h2><h3>Subsection</h3>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert findings == []


def test_data_table_with_no_header_markup_is_flagged():
    html = """
    <table>
    <tr><td>Region</td><td>Q1</td><td>Q2</td></tr>
    <tr><td>North</td><td>12</td><td>15</td></tr>
    </table>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    table_findings = [f for f in findings if "data table" in f.violation]
    assert len(table_findings) == 1
    assert table_findings[0].severity == 3


def test_data_table_with_th_is_not_flagged():
    html = """
    <table>
    <tr><th scope="col">Region</th><th scope="col">Q1</th><th scope="col">Q2</th></tr>
    <tr><th scope="row">North</th><td>12</td><td>15</td></tr>
    </table>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert not [f for f in findings if "data table" in f.violation]


def test_single_row_table_is_not_flagged():
    html = "<table><tr><td>Only</td><td>Row</td></tr></table>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert findings == []


_TWO_BY_TWO = "<tr><td>Region</td><td>Q1</td></tr><tr><td>North</td><td>12</td></tr>"


@pytest.mark.parametrize("html", [
    f'<table role="presentation">{_TWO_BY_TWO}</table>',
    f'<table role="none">{_TWO_BY_TWO}</table>',
    # A table inside a cell: the outer one is arranging blocks.
    "<table><tr><td>Menu</td><td><table><tr><td>Story</td></tr></table></td></tr>"
    "<tr><td>About</td><td>Contact</td></tr></table>",
    # Every row pairs a caption with a form control: a form laid out in rows.
    '<table><tr><td><label for="u">User</label></td><td><input id="u"></td></tr>'
    '<tr><td><label for="p">Password</label></td><td><input id="p" type="password"></td></tr></table>',
    '<table><tr><td><label for="u">User</label></td><td><input id="u"></td></tr>'
    '<tr><td></td><td><input type="submit" value="Sign in"></td></tr></table>',
])
def test_layout_table_with_no_header_cells_is_not_flagged(html):
    """E112: a table that arranges a page has no headers to mark."""
    assert _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1") == []


@pytest.mark.parametrize("html", [
    # An editable data table: its unmarked header row holds no control.
    '<table><tr><td>Item</td><td>Quantity</td></tr><tr><td>Pens</td><td><input aria-label="Pens"></td></tr></table>',
    # A caption, or a table role, says this is data even with a table inside.
    f"<table><caption>Sales</caption><tr><td>North</td><td><table>{_TWO_BY_TWO}</table></td></tr>"
    '<tr><td>South</td><td>9</td></tr></table>',
    # A list with a select-all box, or sort buttons, in its unmarked header row.
    '<table><tr><td><input type="checkbox" aria-label="All"></td><td>Name</td></tr>'
    '<tr><td><input type="checkbox" aria-label="Pens"></td><td>Pens</td></tr></table>',
    "<table><tr><td><button>Name</button></td><td>Action</td></tr>"
    "<tr><td>Pens</td><td><button>Edit</button></td></tr></table>",
    # A hidden input is not a control anyone fills in.
    '<table><tr><td>Plan</td><td>Price<input type="hidden" name="a"></td></tr>'
    '<tr><td>Pro</td><td>$9<input type="hidden" name="b"></td></tr></table>',
])
def test_data_table_resembling_a_layout_table_is_still_flagged(html):
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.1")
    assert findings and all("data table" in f.violation for f in findings)


# ---------------------------------------------------------------------------
# WCAG-1.3.5: identify input purpose
# ---------------------------------------------------------------------------


def test_in_scope_field_with_no_autocomplete_is_flagged_missing():
    html = '<form><input id="email" type="email"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert findings[0].severity == 2
    assert "carries no autocomplete token" in findings[0].violation


def test_in_scope_field_with_invalid_autocomplete_is_flagged():
    html = '<form><input type="tel" autocomplete="mobile-number"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "not a valid autofill detail" in findings[0].violation


def test_in_scope_field_with_a_valid_token_is_not_flagged():
    html = '<form><input id="email" type="email" autocomplete="email"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


@pytest.mark.parametrize(
    "attrs",
    [
        'id="account-number"',  # FORMS purpose "account number" names no WCAG token
        'name="qty"',  # "qty" is not a quantity cue FORMS itself matches, and quantity names no token either way
        'id="county"',  # FORMS purpose "county" names no WCAG token
        'id="topic"',  # not a cue for any purpose at all
        'id="day"',  # a bare date part, with no birth cue present, stays out of scope
    ],
)
def test_fields_outside_the_closed_vocabulary_are_not_flagged(attrs):
    """Each of these names a FORMS purpose this criterion deliberately
    never maps to a WCAG token (references/WCAG.md's WCAG-1.3.5 row), or
    names no purpose at all, so the field stays silently out of reach."""
    html = f'<form><input {attrs} type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_cue_word_id_without_an_exact_token_is_in_scope():
    """id="zip" is a common real-world spelling that is not itself a WCAG
    token, but it is a FORMS cue word for the postal-code purpose, which
    does map to a WCAG token, so cue-word matching puts it in
    scope even though the exact-token path alone would miss it. This is
    the known consequence examples/artifacts/golden-03.html now carries an
    explicit autocomplete="postal-code" to stay clean against."""
    html = '<form><input id="zip" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "postal-code" in findings[0].violation


@pytest.mark.parametrize(
    ("attrs", "token"),
    [
        ('id="first-name"', "given-name"),
        ('id="last-name"', "family-name"),
        ('id="middle-name"', "additional-name"),
        ('id="full-name"', "name"),
        ('name="phone" type="text"', "tel"),
        ('id="website"', "url"),
        ('id="town"', "address-level2"),
        ('id="province"', "address-level1"),
        ('id="country"', "country"),
        ('id="login"', "username"),
        ('id="street-name" type="text"', "street-address"),
    ],
)
def test_cue_word_matching_covers_the_fix_1_mapping_table(attrs, token):
    html = f'<form><input {attrs}></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert token in findings[0].violation


def test_birth_cue_with_no_date_unit_word_maps_to_bare_bday():
    html = '<form><input id="birthday" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "bday" in findings[0].violation


@pytest.mark.parametrize(
    ("field_id", "token"),
    [("dob-day", "bday-day"), ("dob-month", "bday-month"), ("dob-year", "bday-year")],
)
def test_birth_cue_with_a_date_unit_word_in_the_same_signal_is_in_scope(field_id, token):
    """A birth cue (dob) and a date-part word (day/month/year) in the SAME
    id combine to the specific bday unit; the bare date-part test above
    shows the same word alone, with no birth cue, staying out of scope."""
    html = f'<form><input id="{field_id}" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert token in findings[0].violation


def test_cue_word_match_never_reads_a_label_or_placeholder():
    """ruling D2: only type, name, and id are ever read. A label reading
    "Email address" and a placeholder reading "Phone number" on a field
    whose own id names no purpose at all must not put it in scope."""
    html = (
        '<form><label for="f1">Email address</label>'
        '<input id="f1" type="text" placeholder="Phone number"></form>'
    )
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


@pytest.mark.parametrize(
    "attrs",
    ['id="address-search"', 'id="q"', 'name="search-city"', 'id="account-number-email"', 'id="house-number"'],
)
def test_an_earlier_purpose_with_no_wcag_token_claims_the_field(attrs):
    """FORMS's cue table is ordered, and the earlier purpose wins. Search,
    account number and house number name no WCAG token, but they still
    come before street address, city and email, so a field they claim
    stays silent instead of reading as the later purpose."""
    html = f'<form><input {attrs} type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_textarea_resolves_to_street_address_or_nothing():
    """A textarea holds several lines, and street address is the only
    multi-line WCAG input purpose, mirroring references/FORMS.md's
    `_purpose`. A textarea whose id cues a single-line purpose (phone)
    must not be flagged for it."""
    html = '<form><textarea id="phone"></textarea></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_textarea_with_a_street_address_cue_is_in_scope():
    html = '<form><textarea id="street-address"></textarea></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "street-address" in findings[0].violation


# ---------------------------------------------------------------------------
# WCAG-1.3.5: scope exclusions
# ---------------------------------------------------------------------------


def test_type_search_is_not_flagged():
    html = '<form><input type="search" name="email"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_field_inside_a_search_element_is_not_flagged():
    html = '<search><input id="email" type="text"></search>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_field_inside_a_role_search_container_is_not_flagged():
    html = '<form role="search"><input id="email" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_readonly_in_scope_field_is_not_flagged():
    html = '<form><input id="email" type="email" readonly></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_field_inside_a_disabled_fieldset_is_not_flagged():
    html = '<form><fieldset disabled><input id="email" type="email"></fieldset></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-1.3.5: signal precedence when type, name, and id disagree
# ---------------------------------------------------------------------------


def test_id_wins_over_type_when_the_two_signals_disagree():
    """A prior version of this file's docstring claimed type, name, and id
    "cannot disagree" on a real field; this is the field that disproves
    it. id must win over type for the suggested token."""
    html = '<form><input type="email" id="username"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "username" in findings[0].violation
    assert "email input purpose" not in findings[0].violation


def test_name_wins_over_type_when_the_two_signals_disagree():
    html = '<form><input type="email" name="username"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "username" in findings[0].violation


# ---------------------------------------------------------------------------
# WCAG-1.3.5: autocomplete="" and autocomplete="on"
# ---------------------------------------------------------------------------


def test_empty_autocomplete_attribute_is_reported_as_empty_not_missing():
    html = '<form><input id="email" type="email" autocomplete=""></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "autocomplete attribute is empty" in findings[0].violation
    assert "carries no autocomplete token" not in findings[0].violation


def test_autocomplete_on_is_treated_as_the_missing_case_not_invalid():
    html = '<form><input id="email" type="email" autocomplete="on"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "carries no autocomplete token" in findings[0].violation
    assert "not a valid autofill detail" not in findings[0].violation


def test_autocomplete_off_on_an_in_scope_field_is_flagged():
    html = '<form><input id="email" type="email" autocomplete="off"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "autocomplete is switched off" in findings[0].violation


def test_form_level_autocomplete_off_propagates_to_a_tokenless_field():
    html = '<form autocomplete="off"><input id="email" type="email"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "autocomplete is switched off" in findings[0].violation


def test_field_level_autocomplete_wins_over_a_form_level_off():
    html = '<form autocomplete="off"><input id="email" type="email" autocomplete="email"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_id_matching_is_case_and_separator_insensitive():
    """givenName, given_name and given-name all normalize to the same
    token (references/WCAG.md's Operational test), so an id spelled in
    camelCase still lands in scope."""
    html = '<form><input id="givenName" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "given-name" in findings[0].violation


def test_name_attribute_alone_can_put_a_field_in_scope():
    html = '<form><input name="postal-code" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1
    assert "postal-code" in findings[0].violation


def test_a_select_element_can_be_in_scope():
    html = '<form><select id="country"><option>UK</option><option>US</option></select></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 1


def test_one_time_code_is_outside_wcags_input_purpose_list():
    """one-time-code is a valid HTML autofill field name but is not one of
    WCAG 2.2 section 7's input purposes, so a field naming it is never in
    scope for this criterion (references/WCAG.md, the scope-vs-grammar
    distinction)."""
    html = '<form><input id="one-time-code" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_two_or_more_flagged_fields_escalate_to_severity_3():
    html = (
        '<form>'
        '<input id="email" type="email">'
        '<input id="given-name" type="text">'
        '</form>'
    )
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert len(findings) == 2
    assert all(f.severity == 3 for f in findings)


def test_disabled_in_scope_field_is_not_flagged():
    html = '<form><input id="email" type="email" disabled></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


def test_hidden_in_scope_field_is_not_flagged():
    html = '<form><input id="email" type="email" hidden></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.3.5")
    assert findings == []


# ---------------------------------------------------------------------------
# N3: the mirrored HTML-standard autofill grammar (AUTOFILL_* sets and
# _parse_autofill's own parse behaviour) must not drift from
# skills/critique-forms/scripts/checks.py's own copy of the same grammar.
# ---------------------------------------------------------------------------

_FORMS_CHECKS_PATH = _REPO_ROOT / "skills" / "critique-forms" / "scripts" / "checks.py"


def _load_forms_checks_module():
    spec = importlib.util.spec_from_file_location("forms_checks_under_test", _FORMS_CHECKS_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


forms_checks = _load_forms_checks_module()


def test_autofill_grammar_sets_are_identical_to_critique_forms():
    assert checks.AUTOFILL_FIELD_NAMES == forms_checks.AUTOFILL_FIELD_NAMES
    assert checks.AUTOFILL_CONTACT_FIELD_NAMES == forms_checks.AUTOFILL_CONTACT_FIELD_NAMES
    assert checks.AUTOFILL_CONTACT_TYPES == forms_checks.AUTOFILL_CONTACT_TYPES


_AUTOFILL_PARSE_SAMPLES = [
    "email", "tel", "given-name", "shipping street-address", "billing postal-code",
    "home tel", "work email", "section-shipping shipping street-address",
    "cc-number webauthn", "new-password webauthn", "on", "off", "nonsense",
    "mobile-number", "", "shipping", "home", "section-foo email", "one-time-code",
]


@pytest.mark.parametrize("value", _AUTOFILL_PARSE_SAMPLES)
def test_parse_autofill_behavior_is_identical_to_critique_forms(value):
    tokens = value.split()
    assert checks._parse_autofill(tokens) == forms_checks._parse_autofill(tokens)


# ---------------------------------------------------------------------------
# WCAG-1.4.3: text contrast
# ---------------------------------------------------------------------------


def test_low_contrast_text_just_under_threshold_is_severity_2():
    html = '<p style="color: #808080; background-color: #ffffff;">Body copy for the report.</p>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_low_contrast_text_well_under_threshold_is_severity_3():
    html = '<p style="color: #bbbbbb; background-color: #ffffff;">Body copy for the report.</p>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_black_on_white_is_not_flagged():
    html = '<p style="color: #000000; background-color: #ffffff;">Body copy for the report.</p>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert findings == []


def test_default_colors_with_no_css_are_not_flagged():
    html = "<p>Body copy for the report with no declared color at all.</p>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert findings == []


def test_large_text_uses_the_lower_threshold():
    html = '<p style="color: #808080; background-color: #ffffff; font-size: 24px;">Large heading copy.</p>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert findings == []  # 3.95:1 clears the 3:1 large-text minimum


def test_inherited_background_from_ancestor_is_used():
    html = (
        '<div style="background-color: #ffffff;">'
        '<p style="color: #bbbbbb;">Body copy that inherits its background.</p>'
        "</div>"
    )
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert len(findings) == 1
    assert "#ffffff" in findings[0].evidence


@pytest.mark.parametrize(
    "background",
    [
        "background: var(--badge-amber)",
        "background: var(--badge, #d97706)",
        "background: linear-gradient(#d97706, #b45309)",
        "background: no-repeat var(--badge)",
    ],
)
def test_unparseable_background_shorthand_is_cannot_determine(background):
    """E85: a `background:` shorthand whose color is a variable or a gradient
    yielded no color token, so the walk reached the page default and reported
    white text on white at a false 1.00:1. It is now "cannot determine", the
    same as the longhand `background-color: var(--x)`."""
    html = f'<p style="color: #ffffff; {background};">Medium confidence</p>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert findings == []


def test_unparseable_longhand_background_was_already_cannot_determine():
    html = '<p style="color: #ffffff; background-color: var(--badge-amber);">Medium confidence</p>'
    assert _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3") == []


def test_background_shorthand_with_a_literal_color_still_resolves():
    html = '<p style="color: #b0b0b0; background: #ffffff no-repeat;">Not yet rated</p>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3")
    assert len(findings) == 1
    assert "on background #ffffff" in findings[0].evidence


def test_a_child_of_a_var_background_is_cannot_determine_not_page_white():
    """The walk stops at the ancestor that declares the unparseable shorthand;
    it does not continue to the page default behind it."""
    html = (
        '<div style="background: var(--panel);">'
        '<p style="color: #ffffff;">Body copy on a themed panel.</p>'
        "</div>"
    )
    assert _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.3") == []


def test_golden_07_reproduces_its_expected_scripted_findings():
    """golden-07 is the E85 fixture: two badges on variable backgrounds that are
    skipped, and one literal low-contrast badge that is the only finding."""
    golden = json.loads((_REPO_ROOT / "skills/critique-accessibility/examples/golden-07.json").read_text(encoding="utf-8"))
    html = (_REPO_ROOT / golden["artifact"]).read_text(encoding="utf-8")
    actual = [(f.criterion, f.severity, f.evidence) for f in checks.check(_artifact(html))]
    expected = [(f["criterion"], f["severity"], f["evidence"]) for f in golden["expected_envelope"]["findings"]]
    assert actual == expected
    assert not any("1.00:1" in evidence for _, _, evidence in actual)


# ---------------------------------------------------------------------------
# WCAG-1.4.4: resize text (viewport zoom)
# ---------------------------------------------------------------------------


def test_user_scalable_no_is_flagged_severity_3():
    html = '<html lang="en"><head><meta name="viewport" content="width=device-width, user-scalable=no"></head></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.4")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_maximum_scale_below_2_is_flagged_severity_2():
    html = '<html lang="en"><head><meta name="viewport" content="width=device-width, maximum-scale=1.5"></head></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.4")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_unrestricted_viewport_is_not_flagged():
    html = '<html lang="en"><head><meta name="viewport" content="width=device-width, initial-scale=1"></head></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.4")
    assert findings == []


def test_no_viewport_meta_tag_is_not_flagged():
    html = '<html lang="en"><head></head><body>No viewport tag at all.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.4")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-1.4.10: reflow (fixed width)
# ---------------------------------------------------------------------------


def test_fixed_width_960px_is_severity_3():
    html = '<div style="width: 960px;">Wide wrapper</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.10")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_fixed_width_400px_is_severity_2():
    html = '<div style="width: 400px;">Promotional banner</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.10")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_fixed_width_under_320_is_not_flagged():
    html = '<div style="width: 300px;">Narrow box</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.10")
    assert findings == []


def test_fixed_width_with_relative_max_width_override_is_not_flagged():
    html = '<div style="width: 960px; max-width: 100%;">Wrapper with a responsive cap</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.10")
    assert findings == []


def test_percentage_width_is_not_flagged():
    html = '<div style="width: 80%;">Relative-width wrapper</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.10")
    assert findings == []


def test_media_query_override_is_not_flagged():
    html = """
    <style>
    .banner { width: 960px; }
    @media (max-width: 480px) { .banner { width: 100%; } }
    </style>
    <div class="banner">Wrapper with a media-query override</div>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.10")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-1.4.11: contrast, non-text (component boundaries)
# ---------------------------------------------------------------------------


def test_low_contrast_button_border_just_under_is_severity_2():
    html = '<button style="border: 1px solid #999999; background-color: #ffffff;">Cancel</button>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.11")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_low_contrast_button_border_well_under_is_severity_3():
    html = '<button style="border: 1px solid #bbbbbb; background-color: #ffffff;">Cancel</button>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.11")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_high_contrast_button_border_is_not_flagged():
    html = '<button style="border: 1px solid #000000; background-color: #ffffff;">Cancel</button>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.11")
    assert findings == []


def test_button_with_no_declared_border_is_not_flagged():
    html = "<button>Cancel</button>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.11")
    assert findings == []


def test_border_style_none_is_not_flagged():
    html = '<button style="border: 1px solid #999999; border-style: none;">Cancel</button>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.11")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-1.4.12: text spacing (fixed height plus clipped overflow)
# ---------------------------------------------------------------------------


def test_fixed_height_with_overflow_hidden_is_flagged_severity_2():
    html = '<div style="height: 100px; overflow: hidden;">A pull-quote that may grow taller once spacing is applied.</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.12")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_multiple_clipped_elements_escalate_to_severity_3():
    html = (
        '<div style="height: 100px; overflow: hidden;">First card description text.</div>'
        '<div style="height: 100px; overflow: hidden;">Second card description text.</div>'
    )
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.12")
    assert len(findings) == 2
    assert all(f.severity == 3 for f in findings)


def test_fixed_height_without_clipped_overflow_is_not_flagged():
    html = '<div style="height: 100px;">Description text with no clipping.</div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.12")
    assert findings == []


def test_clipped_overflow_on_an_empty_element_is_not_flagged():
    html = '<div style="height: 20px; overflow: hidden;"></div>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.4.12")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-2.4.1: bypass blocks
# ---------------------------------------------------------------------------


def test_no_main_and_no_skip_link_behind_a_nav_block_is_severity_3():
    html = """
    <html lang="en"><body>
    <header>Site header</header>
    <nav><a href="/billing">Billing</a><a href="/outages">Outages</a></nav>
    <h1>Report</h1>
    <p>Content.</p>
    </body></html>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.1")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_no_main_and_nothing_to_tab_past_is_severity_2():
    html = """
    <html lang="en"><body>
    <header><h1>Report</h1></header>
    <p>Content.</p>
    <a href="/billing">Billing</a>
    </body></html>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.1")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_main_landmark_present_is_not_flagged():
    html = """
    <html lang="en"><body>
    <header>Site header</header>
    <main><h1>Report</h1><p>Content.</p></main>
    </body></html>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.1")
    assert findings == []


def test_leading_skip_link_is_not_flagged():
    html = """
    <html lang="en"><body>
    <a href="#content">Skip to content</a>
    <header>Site header</header>
    <div id="content"><h1>Report</h1><p>Content.</p></div>
    </body></html>
    """
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.1")
    assert findings == []


def test_fragment_with_no_html_or_body_is_not_checked():
    html = "<p>A standalone snippet with no page shell at all.</p>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.1")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-2.4.2: page titled
# ---------------------------------------------------------------------------


def test_missing_title_element_is_flagged():
    html = "<html lang=\"en\"><head></head><body>No title at all.</body></html>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.2")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_empty_title_element_is_flagged():
    html = '<html lang="en"><head><title></title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.2")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_placeholder_title_is_flagged_severity_2():
    html = '<html lang="en"><head><title>Untitled Document</title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.2")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_specific_title_is_not_flagged():
    html = '<html lang="en"><head><title>Quarterly Field Report</title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.2")
    assert findings == []


def test_fragment_with_no_html_element_is_not_checked_for_title():
    html = "<p>A standalone snippet with no page shell at all.</p>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.2")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-2.4.4: link purpose (link text)
# ---------------------------------------------------------------------------


def test_click_here_link_is_flagged():
    html = '<a href="/report">Click here</a>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.4")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_repeated_generic_links_escalate_to_severity_3():
    html = '<a href="/a">Read more</a><a href="/b">Read more</a>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.4")
    assert len(findings) == 2
    assert all(f.severity == 3 for f in findings)


def test_descriptive_link_text_is_not_flagged():
    html = '<a href="/report">Download the quarterly field report</a>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.4")
    assert findings == []


def test_generic_text_with_aria_label_is_not_flagged():
    html = '<a href="/report" aria-label="Download the quarterly field report">Click here</a>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.4")
    assert findings == []


def test_link_without_href_is_not_checked():
    html = '<a name="anchor-target">Click here</a>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.4.4")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-2.5.3: label in name
# ---------------------------------------------------------------------------


def test_aria_label_without_visible_text_substring_is_flagged():
    html = '<button aria-label="Send form now">Submit</button>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_aria_label_containing_visible_text_is_not_flagged():
    html = '<button aria-label="Save changes">Save</button>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")
    assert findings == []


def test_control_with_no_aria_label_is_not_checked():
    html = "<button>Save</button>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")
    assert findings == []


def test_multiple_mismatches_escalate_to_severity_3():
    html = (
        '<button aria-label="Send form now">Submit</button>'
        '<button aria-label="Discard everything">Cancel</button>'
    )
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")
    assert len(findings) == 2
    assert all(f.severity == 3 for f in findings)


@pytest.mark.parametrize("html", [
    '<a href="/r" aria-label="See all HTML references">See all...</a>',
    '<a href="/r" aria-label="See all HTML references">See all\u2026</a>',
    '<button aria-label="Save as">Save as ...</button>',
    '<button aria-label="More options">\u2026</button>',  # a symbol, not a text label
    '<button aria-label="Close"><svg><title>Cross</title></svg></button>',  # an svg title is not drawn
])
def test_label_that_matches_apart_from_an_ellipsis_is_not_flagged(html):
    """E112: nobody speaks an ellipsis, so it is not part of the label."""
    assert _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3") == []


def test_ellipsis_does_not_hide_a_real_mismatch():
    html = '<a href="/r" aria-label="HTML references">See all...</a>'
    assert len(_by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")) == 1


# ---------------------------------------------------------------------------
# WCAG-3.1.1: language of page
# ---------------------------------------------------------------------------


def test_missing_lang_attribute_is_flagged():
    html = "<html><head><title>Report</title></head><body>Body.</body></html>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_empty_lang_attribute_is_flagged():
    html = '<html lang=""><head><title>Report</title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert len(findings) == 1
    assert findings[0].severity == 3


def test_missing_page_lang_with_a_well_formed_subtree_lang_is_severity_2():
    html = (
        '<html><head><title>Report</title></head>'
        '<body><div lang="en"><p>Body copy inside a language-declared wrapper.</p></div></body></html>'
    )
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert len(findings) == 1
    assert findings[0].severity == 2
    assert 'lang="en"' in findings[0].violation


def test_malformed_lang_attribute_is_flagged():
    html = '<html lang="english"><head><title>Report</title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert len(findings) == 1


def test_well_formed_lang_is_not_flagged():
    html = '<html lang="en"><head><title>Report</title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert findings == []


def test_well_formed_regional_lang_is_not_flagged():
    html = '<html lang="en-US"><head><title>Report</title></head><body>Body.</body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert findings == []


def test_fragment_with_no_html_element_is_not_checked_for_lang():
    html = "<p>A standalone snippet with no page shell at all.</p>"
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.1.1")
    assert findings == []


# ---------------------------------------------------------------------------
# WCAG-3.3.2: labels or instructions
# ---------------------------------------------------------------------------


def test_unlabeled_input_is_flagged():
    html = '<form><input id="email" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert len(findings) == 1
    assert findings[0].severity == 2


def test_multiple_unlabeled_inputs_escalate_to_severity_3():
    html = '<form><input id="a" type="text"><input id="b" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert len(findings) == 2
    assert all(f.severity == 3 for f in findings)


def test_input_with_for_linked_label_is_not_flagged():
    html = '<form><label for="email">Email</label><input id="email" type="text"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert findings == []


def test_input_wrapped_in_label_is_not_flagged():
    html = '<form><label>Email <input type="text"></label></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert findings == []


def test_input_with_aria_label_is_not_flagged():
    html = '<form><input type="text" aria-label="Email address"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert findings == []


def test_hidden_input_is_not_flagged():
    html = '<form><input type="hidden" name="csrf" value="x"></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert findings == []


def test_disabled_input_is_not_flagged():
    html = '<form><input id="promo" type="text" disabled></form>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-3.3.2")
    assert findings == []


@pytest.mark.parametrize("control", [
    '<input type="submit" value="Sign in">',
    '<input type="button" value="Add another">',
    '<input type="reset" value="Start again">',
    '<input type="submit">',  # the browser names these two itself
    '<input type="reset">',
    '<input type="image" src="go.png" alt="Search">',
])
def test_button_input_that_names_itself_is_not_flagged(control):
    """E112: a button input's name is its value (or alt), not a label."""
    assert _by_criterion(checks.check(_artifact(f"<form>{control}</form>")), "WCAG-3.3.2") == []


@pytest.mark.parametrize("control", [
    '<input type="submit" value="">',
    '<input type="button">',
    '<input type="button" value=" ">',
    '<input type="image" src="go.png">',
    '<input type="text" value="Sign in">',  # a text field's value is its content, not its name
])
def test_input_with_no_name_of_its_own_is_still_flagged(control):
    assert len(_by_criterion(checks.check(_artifact(f"<form>{control}</form>")), "WCAG-3.3.2")) == 1


@pytest.mark.parametrize("criterion", ["WCAG-3.3.2", "WCAG-1.3.5"])
@pytest.mark.parametrize("classes", ["hidden", "field hidden", "d-none", "is-hidden", "Hide"])
def test_field_hidden_by_its_own_class_is_not_flagged(classes, criterion):
    html = f'<form><input type="text" name="email" class="{classes}"></form>'
    assert _by_criterion(checks.check(_artifact(html)), criterion) == []


@pytest.mark.parametrize("html", [
    # Off screen, but still announced by a screen reader.
    '<form><input type="text" name="email" class="visually-hidden"></form>',
    '<form><input type="text" name="email" class="sr-only"></form>',
    # Hidden at one width, shown at another.
    '<form><input type="text" name="email" class="hidden md:block"></form>',
    '<form><input type="text" name="email" class="hidden md:!block"></form>',
    '<form><input type="text" name="email" class="hidden md:block!"></form>',
    '<form><input type="text" name="email" class="hidden lg:list-item"></form>',
    '<form><input type="text" name="email" class="d-none d-md-inline-block"></form>',
    # A hidden container is usually a panel that a click reveals.
    '<form><div class="hidden"><input type="text" name="email"></div></form>',
])
def test_field_someone_can_still_reach_is_still_flagged(html):
    findings = checks.check(_artifact(html))
    assert len(_by_criterion(findings, "WCAG-3.3.2")) == 1
    assert len(_by_criterion(findings, "WCAG-1.3.5")) == 1


# ---------------------------------------------------------------------------
# Location emission (ADR 0027).
#
# Through 0.1.0 every scripted location read `line <n>, <tag> element`,
# which names no element: the html location grammar resolves an element
# id, a quoted bounded selector, an ordinal over a noun table, or a
# quoted span of element text, and a line number is none of the four, so
# a correctly detected defect was reported at a place nothing could
# navigate to. These tests hold the fix in place from both ends: the
# string's own shape, and, below, whether the family's own html resolver
# (`bench.metrics.resolve_html`, the module that actually reads these
# strings) lands on the element the corpus planted the defect in.
#
# Importing the bench resolver here is deliberate. Asserting a location
# merely "contains the id" would pass for a string the resolver still
# cannot use; the only assertion worth making is the one the reader of
# these strings makes.
# ---------------------------------------------------------------------------

_BARE_LINE_NUMBER_LEAD = re.compile(r"^line \d+,")

LOCATION_PAGE = """<!DOCTYPE html>
<html lang="en" id="page">
<head id="head"><title id="head-title"></title></head>
<body id="body">
<img src="hero.jpg" id="s1-img1">
<h1 id="s1-h">Report</h1>
<h4 id="s2-h">Detail skipping levels</h4>
<a href="/x" id="s2-link1">Click here</a>
<form id="s2-form"><input id="email" type="text"></form>
</body>
</html>
"""


def test_location_leads_with_the_element_id_when_the_element_has_one():
    findings = checks.check(_artifact(LOCATION_PAGE))
    assert findings
    for finding in findings:
        assert finding.location.startswith("#"), finding.location

    by_criterion = {f.criterion: f.location for f in findings}
    assert by_criterion["WCAG-1.1.1"] == "#s1-img1, <img> element, line 5"
    assert by_criterion["WCAG-3.3.2"] == "#email, <input> control, line 9"


def test_location_falls_back_to_a_bounded_css_path_when_the_element_has_no_id():
    html = '<html lang="en"><body><p>Intro.</p><img src="hero.jpg"></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 1
    assert findings[0].location == '"html > body > img", <img> element, line 1'


def test_a_bounded_css_path_fallback_still_resolves_to_the_right_element():
    html = (
        '<html lang="en"><body>'
        "<div><p>First card.</p></div>"
        '<div><img src="hero.jpg"></div>'
        "</body></html>"
    )
    doc = resolve_html.parse_html(html)
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-1.1.1")
    assert len(findings) == 1
    assert findings[0].location.startswith('"html > body > div:nth-of-type(2) > img"')
    resolved = resolve_html.resolve(doc, findings[0].location)
    assert resolved.resolvable
    assert resolved.canonical_key == "html > body > div:nth-of-type(2) > img"


def test_no_location_leads_with_a_bare_line_number():
    """The 0.1.0 regression itself: `line 21, <img> element` resolves to
    nothing, so a line number may trail a location but never open one."""
    for page in (LOCATION_PAGE, SEEDED_PAGE, CLEAN_PAGE):
        for finding in checks.check(_artifact(page)):
            assert not _BARE_LINE_NUMBER_LEAD.match(finding.location), finding.location


def test_every_location_stays_within_the_contract_length_bound():
    long_label = "Submit " + ("the quarterly field report for review " * 20)
    html = f'<html lang="en"><body><button id="b1" aria-label="Send it">{long_label}</button></body></html>'
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")
    assert len(findings) == 1
    assert len(findings[0].location) <= 400
    assert findings[0].location.startswith("#b1,")


def test_truncation_takes_the_descriptor_and_leaves_the_anchor_resolvable():
    """A truncated descriptor still resolves; a truncated anchor does
    not, so the bound is spent on the tail."""
    long_label = "Submit " + ("the quarterly field report for review " * 20)
    html = f'<html lang="en"><body><button aria-label="Send it">{long_label}</button></body></html>'
    doc = resolve_html.parse_html(html)
    findings = _by_criterion(checks.check(_artifact(html)), "WCAG-2.5.3")
    assert len(findings) == 1
    location = findings[0].location
    assert len(location) <= 400
    assert location.startswith('"html > body > button"')
    assert resolve_html.resolve(doc, location).resolvable


# ---------------------------------------------------------------------------
# Corpus regression: one case per scripted-lane defect the bench plants.
#
# Every one of these was detected under 0.1.0 and reported at a location
# that resolved to nothing (11 of 13), or resolved only because the tag
# name printed in the descriptor happened to equal the planted id (#html
# and #body). Each case here fails if that ever returns.
# ---------------------------------------------------------------------------

_CORPUS_DIR = _REPO_ROOT / "bench" / "corpus" / "accessibility"


def _scripted_corpus_defects():
    cases = []
    for manifest_path in sorted(_CORPUS_DIR.glob("*.manifest.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        artifact_path = _REPO_ROOT / manifest["artifact"]
        for defect in manifest["defects"]:
            if defect["criterion"] not in checks.IMPLEMENTED_CRITERIA:
                continue  # a judged-lane criterion; checks.py is right not to fire
            case_id = f"{manifest_path.stem.split('.')[0]}-{defect['criterion']}-{defect['location']['element_id']}"
            cases.append(pytest.param(artifact_path, defect, id=case_id))
    return cases


@pytest.mark.parametrize("artifact_path,defect", _scripted_corpus_defects())
def test_scripted_corpus_defect_is_reported_at_a_location_that_resolves_to_it(artifact_path, defect):
    text = artifact_path.read_text(encoding="utf-8")
    doc = resolve_html.parse_html(text)
    findings = _by_criterion(checks.check(_artifact(text)), defect["criterion"])
    assert findings, f"{defect['criterion']} was not detected at all in {artifact_path.name}"

    hits = [
        f
        for f in findings
        if resolve_html.is_hit(doc, resolve_html.resolve(doc, f.location), defect["location"])
    ]
    assert hits, (
        f"{defect['criterion']} in {artifact_path.name} was detected but no finding's location "
        f"resolves to the planted element '{defect['location']['element_id']}': "
        f"{[f.location for f in findings]}"
    )


@pytest.mark.parametrize(
    "artifact_path", sorted(_CORPUS_DIR.glob("*.html")), ids=lambda p: p.stem
)
def test_no_corpus_finding_is_unresolvable(artifact_path):
    text = artifact_path.read_text(encoding="utf-8")
    doc = resolve_html.parse_html(text)
    for finding in checks.check(_artifact(text)):
        assert resolve_html.resolve(doc, finding.location).resolvable, finding.location


# ---------------------------------------------------------------------------
# Determinism: same artifact, same output, across two independent runs.
# ---------------------------------------------------------------------------

SEEDED_PAGE = """<html><head></head><body>
<header>Site header</header>
<img src="hero.jpg">
<h1>Report</h1>
<h4>Detail skipping levels</h4>
<a href="/x">Click here</a>
<p style="color: #bbbbbb; background-color: #ffffff;">Low-contrast body copy.</p>
<div style="width: 960px;">Wide wrapper</div>
<form><input id="email" type="text"></form>
</body></html>
"""


def test_direct_check_call_is_deterministic_across_two_runs():
    first = checks.check(_artifact(SEEDED_PAGE))
    second = checks.check(_artifact(SEEDED_PAGE))
    assert first == second
    assert len(first) > 5  # a real cross-criterion mix, not an accidental empty match


def test_cli_run_is_deterministic_across_two_runs(tmp_path, monkeypatch):
    target = tmp_path / "seeded.html"
    target.write_text(SEEDED_PAGE, encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)

    def run_once():
        import contextlib
        import io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run_scripted_lane(
                skill_name="critique-accessibility",
                skill_version="0.1.1",
                rubrics=["WCAG"],
                check_fn=checks.check,
                argv=[str(target)],
                now=FIXED_NOW,
            )
        return json.loads(buf.getvalue())

    first = run_once()
    second = run_once()

    assert first["findings"] == second["findings"]
    assert first["summary"] == second["summary"]
    assert first["run"]["skill"] == "critique-accessibility"
    assert first["run"]["rubrics"] == ["WCAG"]


def test_clean_page_gate_exits_zero(tmp_path, monkeypatch):
    target = tmp_path / "clean.html"
    target.write_text(CLEAN_PAGE, encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)

    code = run_scripted_lane(
        skill_name="critique-accessibility",
        skill_version="0.1.1",
        rubrics=["WCAG"],
        check_fn=checks.check,
        argv=[str(target), "--gate"],
        now=FIXED_NOW,
    )
    assert code == 0


def test_seeded_page_gate_fails(tmp_path, monkeypatch):
    target = tmp_path / "seeded.html"
    target.write_text(SEEDED_PAGE, encoding="utf-8", newline="\n")
    monkeypatch.chdir(tmp_path)

    code = run_scripted_lane(
        skill_name="critique-accessibility",
        skill_version="0.1.1",
        rubrics=["WCAG"],
        check_fn=checks.check,
        argv=[str(target), "--gate"],
        now=FIXED_NOW,
    )
    assert code in (1, 2)  # at least one severity 3 or 4 finding in the seeded mix
