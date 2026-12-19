# what-it-is:   unit tests for skills/_shared/prose.py, the shared prose view (E82)
# what-it-does: feeds markdown constructs to parse_prose_blocks and asserts what survives as prose
# why:          clarity and argument both read this view; a construct it leaks reaches both lanes
# used-by:      python -m pytest
"""Tests for `skills._shared.prose.parse_prose_blocks`."""

from __future__ import annotations

from pathlib import Path

import pytest

from bench.metrics.markdown_blocks import parse_blocks
from skills._shared.prose import (
    _bench_layout,
    opens_after_label,
    parse_prose_blocks,
    prose_text,
    quote,
    quote_fragment,
    quote_words,
)


def _kinds(text):
    return [(b["kind"], b["text"]) for b in parse_prose_blocks(text)]


def test_plain_paragraphs_and_headings_are_unchanged():
    blocks = parse_prose_blocks("# T\n\nOne line\nwrapped here.\n\n## S\n\nSecond.\n")
    assert [(b["kind"], b["text"]) for b in blocks] == [
        ("heading", "T"), ("paragraph", "One line wrapped here."), ("heading", "S"), ("paragraph", "Second."),
    ]
    assert blocks[0]["level"] == 1 and blocks[2]["level"] == 2


def test_line_numbers_point_at_the_original_file():
    text = "---\ntitle: x\n---\n\n# T\n\n```\ncode\n```\n\nFirst.\nSecond line.\n"
    blocks = parse_prose_blocks(text)
    para = [b for b in blocks if b["kind"] == "paragraph"][0]
    assert (para["line_start"], para["line_end"]) == (11, 12)
    assert text.splitlines()[para["line_start"] - 1] == "First."


def test_front_matter_is_dropped():
    assert _kinds("---\ntitle: A passive was written.\n---\n\nBody text.\n") == [("paragraph", "Body text.")]


def test_unclosed_front_matter_is_not_front_matter():
    blocks = parse_prose_blocks("---\nBody text here.\n")
    assert all(b["kind"] != "paragraph" or "Body text" in b["text"] for b in blocks)
    assert any("Body text here." in b["text"] for b in blocks)


@pytest.mark.parametrize("fence", ["```", "~~~", "````", "~~~~~"])
def test_fenced_code_is_dropped(fence):
    text = f"Before.\n\n{fence}python\nThe shall was written.\n\nstill code\n{fence}\n\nAfter.\n"
    assert _kinds(text) == [("paragraph", "Before."), ("paragraph", "After.")]


def test_a_shorter_or_mixed_fence_does_not_close_a_fence():
    text = "````\n```\nstill inside\n~~~~\n````\n\nAfter.\n"
    assert _kinds(text) == [("paragraph", "After.")]


def test_unclosed_fence_runs_to_the_end():
    assert _kinds("Before.\n\n```\ncode\n\nmore code\n") == [("paragraph", "Before.")]


def test_html_comments_single_line_and_multi_line_are_dropped():
    text = "<!-- one -->\n\nKept.\n\n<!--\nmulti\nline\n-->\n\nAlso kept <!-- inline --> here.\n"
    assert _kinds(text) == [("paragraph", "Kept."), ("paragraph", "Also kept  here.")]


def test_link_reference_definitions_are_dropped_but_not_mid_paragraph():
    text = "[1]: https://example.com/a\n[docs]: <https://example.com/b> \"Title\"\n\nBody.\n"
    assert _kinds(text) == [("paragraph", "Body.")]
    mid = _kinds("A sentence that\n[1]: continues here.\n")
    assert mid == [("paragraph", "A sentence that [1]: continues here.")]


@pytest.mark.parametrize("rule", ["---", "***", "___", "- - -", "* * *", "-----"])
def test_thematic_breaks_are_dropped_and_split_paragraphs(rule):
    assert _kinds(f"One.\n\n{rule}\n\nTwo.\n") == [("paragraph", "One."), ("paragraph", "Two.")]


def test_setext_heading_is_a_heading():
    assert _kinds("Title\n=====\n\nBody.\n") == [("heading", "Title"), ("paragraph", "Body.")]
    assert _kinds("Title\n---\n\nBody.\n") == [("heading", "Title"), ("paragraph", "Body.")]


def test_gfm_table_is_dropped():
    text = "Intro.\n\n| A | B |\n|---|---|\n| It is not uncommon | was written |\n\nOutro.\n"
    assert _kinds(text) == [("paragraph", "Intro."), ("paragraph", "Outro.")]


def test_table_without_outer_pipes_is_dropped():
    text = "Intro.\n\nA | B\n--|--\nx | y\n\nOutro.\n"
    assert _kinds(text) == [("paragraph", "Intro."), ("paragraph", "Outro.")]


def test_table_directly_after_a_paragraph_ends_the_paragraph():
    text = "Intro line.\n| A | B |\n|---|---|\n| 1 | 2 |\n\nOutro.\n"
    assert _kinds(text) == [("paragraph", "Intro line."), ("paragraph", "Outro.")]


def test_each_list_item_is_its_own_unit():
    text = "Lead.\n\n- First item.\n- Second item\n  wrapped.\n* Third item.\n1. Numbered item.\n"
    assert _kinds(text) == [
        ("paragraph", "Lead."),
        ("list_item", "First item."),
        ("list_item", "Second item wrapped."),
        ("list_item", "Third item."),
        ("list_item", "Numbered item."),
    ]


def test_loose_list_item_continuation_and_end_of_list():
    text = "- Item one.\n\n  Still item one.\n\nParagraph after.\n"
    assert _kinds(text) == [("list_item", "Item one. Still item one."), ("paragraph", "Paragraph after.")]


def test_task_list_checkboxes_are_dropped_from_item_text():
    assert _kinds("- [ ] Do it.\n- [x] Done.\n") == [("list_item", "Do it."), ("list_item", "Done.")]


def test_bold_text_is_not_mistaken_for_a_bullet():
    assert _kinds("**Important** news arrived today.\n") == [("paragraph", "**Important** news arrived today.")]


def test_a_wrapped_line_starting_with_a_year_is_not_an_ordered_list():
    assert _kinds("The launch happened in\n2020. It went well.\n") == [
        ("paragraph", "The launch happened in 2020. It went well."),
    ]


def test_run_in_label_stays_in_the_text_and_is_recorded():
    """Finding 7 of the first review: removing a label erased a sentence. The label now stays in
    `text`; `body_start` marks where the body begins."""
    blocks = parse_prose_blocks("**What this release does.** It adds export. It is fast.\n")
    block = blocks[0]
    assert block["kind"] == "paragraph"
    assert block["text"] == "**What this release does.** It adds export. It is fast."
    assert block["label"] == "What this release does."
    assert block["text"][block["body_start"]:] == "It adds export. It is fast."


def test_run_in_label_with_colon_outside_the_bold_span():
    block = parse_prose_blocks("**Note**: It adds export.\n")[0]
    assert block["label"] == "Note"
    assert block["text"][block["body_start"]:] == "It adds export."


def test_label_on_its_own_line_is_prose_that_opens_the_next_paragraph():
    blocks = parse_prose_blocks("**What this release does.**\n\nIt adds export.\n")
    assert [(b["kind"], b["text"]) for b in blocks] == [
        ("paragraph", "**What this release does.**"), ("paragraph", "It adds export."),
    ]
    assert blocks[0]["label_line"] is True
    assert opens_after_label(blocks[1]) and not opens_after_label(blocks[0])


def test_label_line_joined_to_the_next_line_has_a_body():
    block = parse_prose_blocks("**Why.**\nBecause it is faster.\n")[0]
    assert block["kind"] == "paragraph"
    assert block["text"][block["body_start"]:] == "Because it is faster."


def test_list_item_run_in_label_stays_in_the_text():
    block = parse_prose_blocks("- **Speed.** Exports finish in seconds.\n")[0]
    assert block["kind"] == "list_item"
    assert block["text"] == "**Speed.** Exports finish in seconds." and block["label"] == "Speed."


def test_salutation_and_sign_off_are_not_prose():
    text = "Hi team,\n\nThe export shipped on Monday.\n\nThanks,\nMaria\n"
    blocks = parse_prose_blocks(text)
    assert [(b["kind"], b["text"]) for b in blocks] == [("label", ""), ("paragraph", "The export shipped on Monday.")]


def test_a_sentence_that_starts_like_a_sign_off_stays_prose():
    assert _kinds("Thanks for the help with the draft.\n") == [("paragraph", "Thanks for the help with the draft.")]
    assert _kinds("Hello world is the first program most people write.\n") == [
        ("paragraph", "Hello world is the first program most people write."),
    ]


def test_indented_code_after_a_blank_line_is_dropped():
    assert _kinds("Before.\n\n    code line\n    more code\n\nAfter.\n") == [
        ("paragraph", "Before."), ("paragraph", "After."),
    ]


def test_empty_and_whitespace_input():
    assert parse_prose_blocks("") == []
    assert parse_prose_blocks("  \n\n \n") == []


def test_prose_text_joins_headings_paragraphs_and_items():
    blocks = parse_prose_blocks("# Head\n\nBody one.\n\n- Item.\n")
    assert prose_text(blocks) == "Head Body one. Item."


# ---------------------------------------------------------------------------
# Findings of the first adversarial review (PR 199), one group each
# ---------------------------------------------------------------------------


def test_finding_1_a_quote_across_an_inline_comment_keeps_the_comment():
    """The prose view does not read the comment, but a quote of the sentence is what the file holds."""
    block = parse_prose_blocks("The report was <!-- hidden -->written.\n")[0]
    assert "hidden" not in block["text"]
    assert quote_fragment(block, block["text"]) == "The report was <!-- hidden -->written."


def test_finding_2_a_quote_of_wrapped_text_joins_the_lines_with_one_space():
    """`contract.evidence` compares quotations with whitespace collapsed, so this is an exact quote."""
    block = parse_prose_blocks("Save the file in\n order to proceed.\n")[0]
    assert quote_fragment(block, "Save the file in order to proceed.") == "Save the file in order to proceed."


def test_quote_words_quotes_the_first_words_from_the_source():
    block = parse_prose_blocks("One two\n   three <!-- x --> four five.\n")[0]
    assert quote_words(block, 3) == "One two three..."
    assert quote_words(block, 10) == "One two three <!-- x --> four five."


def test_quote_covers_a_list_item_continuation():
    block = parse_prose_blocks("- Second item\n  wrapped here.\n")[0]
    assert quote(block, 0, len(block["text"])) == "Second item wrapped here."


def test_finding_3_paragraph_numbers_count_what_the_scorer_counts():
    """bench counts front matter, a lone rule and a link definition as paragraphs."""
    text = (
        "---\ntitle: x\n---\n\n# Release notes\n\n[1]: https://example.com\n\n---\n\n"
        "First prose.\n\nSecond prose.\n"
    )
    paragraphs = [b for b in parse_prose_blocks(text) if b["kind"] == "paragraph"]
    assert [(b["text"], b["section"], b["paragraph"]) for b in paragraphs] == [
        ("First prose.", "Release notes", 3), ("Second prose.", "Release notes", 4),
    ]


def test_finding_3_a_short_heading_numbers_from_the_top_of_the_file():
    """The scorer finds a section only by a title of four or more characters."""
    blocks = parse_prose_blocks("Intro.\n\n# FAQ\n\nFirst.\n")
    first = [b for b in blocks if b["text"] == "First."][0]
    assert first["section"] == "FAQ" and first["section_resolves"] is False and first["paragraph"] == 2


def test_finding_3_a_paragraph_glued_to_a_list_has_no_paragraph_number():
    blocks = parse_prose_blocks("# Plan\n\n- An item.\nGlued line.\n\nNext paragraph.\n")
    numbers = {b["text"]: b["paragraph"] for b in blocks if b["kind"] in ("paragraph", "list_item")}
    assert numbers["Next paragraph."] == 1


def test_finding_4_a_fence_inside_a_list_item_is_dropped_and_the_item_continues():
    text = (
        "- Step one:\n\n  ```\n  The shall was written.\n\n  still code\n  ```\n\n"
        "  The rest of step one.\n\nAfter the list.\n"
    )
    assert _kinds(text) == [
        ("list_item", "Step one:"), ("list_item", "The rest of step one."), ("paragraph", "After the list."),
    ]


def test_finding_4_an_unclosed_fence_inside_a_list_item_ends_with_the_item():
    text = "- Step one:\n\n  ```\n  code\n\nAfter the list.\n"
    assert _kinds(text) == [("list_item", "Step one:"), ("paragraph", "After the list.")]


def test_finding_4_a_nested_item_is_its_own_unit():
    text = "- Parent item.\n    - Child item.\n  - Sibling-level child.\n"
    assert _kinds(text) == [
        ("list_item", "Parent item."), ("list_item", "Child item."), ("list_item", "Sibling-level child."),
    ]


def test_finding_4_indented_code_inside_a_list_item_is_dropped():
    text = "- Item.\n\n      code line\n\nAfter.\n"
    assert _kinds(text) == [("list_item", "Item."), ("paragraph", "After.")]


def test_finding_5_dashes_around_prose_are_not_front_matter():
    blocks = parse_prose_blocks("---\nThe intro was written.\n---\n\nBody.\n")
    assert "The intro was written." in prose_text(blocks)
    assert _kinds("---\nThe intro was written.\n---\n\nBody.\n") == [
        ("heading", "The intro was written."), ("paragraph", "Body."),
    ]


def test_finding_5_a_short_setext_underline_is_a_heading_not_text():
    assert _kinds("Title\n-\n\nBody.\n") == [("heading", "Title"), ("paragraph", "Body.")]
    assert _kinds("Title\n--\n\nBody.\n") == [("heading", "Title"), ("paragraph", "Body.")]


def test_finding_6_a_line_starting_with_a_pipe_is_prose_without_a_delimiter_row():
    text = "| this line starts with a pipe.\nIt is not a table.\n"
    assert _kinds(text) == [("paragraph", "| this line starts with a pipe. It is not a table.")]


def test_finding_6_a_table_stops_at_a_heading():
    text = "| A | B |\n|---|---|\n| 1 | 2 |\n## Findings\n\nBody.\n"
    assert _kinds(text) == [("heading", "Findings"), ("paragraph", "Body.")]


def test_finding_6_a_delimiter_row_with_a_different_cell_count_is_not_a_table():
    text = "A | B | C\n--|--\n"
    assert _kinds(text) != []


def test_finding_7_a_bold_sentence_alone_stays_prose():
    assert _kinds("**It was written.**\n\nMore.\n") == [("paragraph", "**It was written.**"), ("paragraph", "More.")]
    assert "It was written." in prose_text(parse_prose_blocks("**It was written.**\n"))


def test_finding_7_a_sentence_starting_with_thanks_stays_prose():
    text = "Thanks to automation, the export runs nightly.\n\nIt works.\n"
    assert _kinds(text) == [
        ("paragraph", "Thanks to automation, the export runs nightly."), ("paragraph", "It works."),
    ]
    assert _kinds("Thanks to automation.\n") == [("paragraph", "Thanks to automation.")]


def test_finding_7_a_sign_off_before_more_prose_stays_prose():
    text = "Thanks,\nMaria\n\nThe export shipped.\n"
    assert _kinds(text) == [("paragraph", "Thanks, Maria"), ("paragraph", "The export shipped.")]


def test_a_closing_sign_off_and_a_name_paragraph_are_dropped():
    assert _kinds("The export shipped.\n\nBest regards,\n\nMaria\n") == [("paragraph", "The export shipped.")]


def test_a_salutation_after_an_email_header_line_is_still_a_salutation():
    """E83's email extract opens with `**Subject**: ...`, then the greeting."""
    blocks = parse_prose_blocks("**Subject**: Resurface got better\n\nHi beta users,\n\nQuick note.\n")
    assert [b["kind"] for b in blocks] == ["paragraph", "label", "paragraph"]
    assert opens_after_label(blocks[2])


def test_a_salutation_after_prose_stays_prose():
    assert _kinds("The export shipped.\n\nHi team,\n") == [
        ("paragraph", "The export shipped."), ("paragraph", "Hi team,"),
    ]


# ---------------------------------------------------------------------------
# The copy of bench's block rule stays equal to the original
# ---------------------------------------------------------------------------

_REPO = Path(__file__).resolve().parents[3]

_PARITY_SAMPLES = [
    "",
    "# T\n\nPara.\n",
    "Title\n---\n\nPara.\n",
    "Title\n===\nmore\n",
    "```\ncode\n\nmore\n```\n\nAfter.\n",
    "~~~\nunclosed\n",
    "    indented\n\n\tTabbed\n",
    "- list\n- more\n\n1) ordered\n\n> quote\n\n| a |\n\n<div>\n",
    "---\ntitle: x\n---\n\n### Closed ###\n\n#\n\n####### seven\n",
    "a\r\nb\r\n\r\nc\r\n",
    "# Notes\n\n````\n```\n\nsample\n````\n\nAfter.\n",
    "~~~~\n~~~\n~~~~~\n\nAfter.\n",
    "```\n~~~\n```\n",
]


def _parity_texts():
    texts = list(_PARITY_SAMPLES)
    for pattern in ("bench/corpus/*/*.md", "skills/critique-*/examples/*.md"):
        texts.extend(p.read_text(encoding="utf-8") for p in sorted(_REPO.glob(pattern)))
    return texts


@pytest.mark.parametrize("text", _parity_texts())
def test_bench_layout_equals_bench_parse_blocks(text):
    original = [(b.kind, b.line_start, b.line_end, b.level, b.title) for b in parse_blocks(text)]
    assert _bench_layout(text) == original


# ---------------------------------------------------------------------------
# The second review's inputs (round 2)
# ---------------------------------------------------------------------------


def test_r2_a_comment_opener_inside_a_code_span_is_literal():
    assert _kinds("Use `<!--` as a marker.\n\nThe report was written.\n") == [
        ("paragraph", "Use `<!--` as a marker."), ("paragraph", "The report was written."),
    ]


def test_r2_a_comment_opener_in_a_fence_info_string_does_not_swallow_the_file():
    text = "```text <!-- literal\nThe report was written.\n```\n\nThe log was reviewed.\n"
    assert _kinds(text) == [("paragraph", "The log was reviewed.")]


@pytest.mark.parametrize(
    "code",
    [
        '    x = "<!--"\n',  # the review's own example
        "    <!--\n",  # an opener that leaves the visible line blank
        '- Item text.\n\n      x = "<!--"\n',  # indented code inside a list item
    ],
)
def test_r3_a_comment_opener_inside_indented_code_does_not_swallow_the_file(code):
    kinds = _kinds(f"{code}\nThe report was written.\n")
    assert kinds[-1] == ("paragraph", "The report was written."), kinds


def test_r3_an_indented_line_inside_an_open_comment_stays_comment():
    text = "<!-- a note\n\n    still the note -->\n\nThe report was written.\n"
    assert _kinds(text) == [("paragraph", "The report was written.")]


def test_r2_a_fence_on_the_bullet_line_is_code():
    text = "- ```text\n  The report was written.\n  ```\n\nThe log was reviewed.\n"
    assert _kinds(text) == [("paragraph", "The log was reviewed.")]


def test_r2_an_indented_line_after_a_heading_is_code():
    assert _kinds("# Notes\n    The report was written.\n") == [("heading", "Notes")]


def test_r2_an_indented_heading_ends_a_table():
    text = "| A | B |\n| --- | --- |\n  ## Findings\nThe report was written.\n"
    assert _kinds(text) == [("heading", "Findings"), ("paragraph", "The report was written.")]


def test_r2_an_invalid_fence_line_stays_a_table_row():
    assert _kinds("| A | B |\n| --- | --- |\n```bad`info | The report was written.\n") == []


def test_r2_text_after_a_link_destination_is_not_a_definition():
    assert _kinds("[ref]: /help The report was written.\n") == [
        ("paragraph", "[ref]: /help The report was written."),
    ]


def test_r2_a_link_title_on_the_next_line_belongs_to_the_definition():
    assert _kinds('[ref]: /help\n  "The report was written."\n\nBody.\n') == [("paragraph", "Body.")]


def test_r2_dashes_around_lines_that_are_not_all_yaml_are_not_front_matter():
    text = "---\nNotes: The report was written.\nThe log was reviewed.\n\n---\n\nActual body.\n"
    kept = prose_text(parse_prose_blocks(text))
    assert "The report was written." in kept and "The log was reviewed." in kept


def test_r2_a_tab_continuing_a_list_item_is_not_code():
    assert _kinds("- Item.\n\n  \tThe report was written.\n") == [
        ("list_item", "Item. The report was written."),
    ]


def test_r2_paragraph_numbers_follow_the_fence_rule_of_e95():
    text = "# Notes\n\n````\n```\n\nsample\n````\n\nThe report was written.\n\nThe appendix follows.\n"
    numbers = {b["text"]: b["paragraph"] for b in parse_prose_blocks(text) if b["kind"] == "paragraph"}
    assert numbers == {"The report was written.": 1, "The appendix follows.": 2}
