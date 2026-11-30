# what-it-is:   unit tests for skills/_shared/prose.py, the shared prose view (E82)
# what-it-does: feeds markdown constructs to parse_prose_blocks and asserts what survives as prose
# why:          clarity and argument both read this view; a construct it leaks reaches both lanes
# used-by:      python -m pytest
"""Tests for `skills._shared.prose.parse_prose_blocks`."""

from __future__ import annotations

import pytest

from skills._shared.prose import parse_prose_blocks, prose_text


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


def test_run_in_label_is_stripped_and_recorded():
    blocks = parse_prose_blocks("**What this release does.** It adds export. It is fast.\n")
    assert blocks[0]["kind"] == "paragraph"
    assert blocks[0]["text"] == "It adds export. It is fast."
    assert blocks[0]["label"] == "What this release does."


def test_run_in_label_with_colon_outside_the_bold_span():
    blocks = parse_prose_blocks("**Note**: It adds export.\n")
    assert blocks[0]["text"] == "It adds export." and blocks[0]["label"] == "Note"


def test_label_on_its_own_line_is_a_label_block_with_no_prose():
    blocks = parse_prose_blocks("**What this release does.**\n\nIt adds export.\n")
    assert [(b["kind"], b["text"]) for b in blocks] == [("label", ""), ("paragraph", "It adds export.")]
    assert prose_text(blocks) == "It adds export."


def test_label_line_joined_to_the_next_line_reads_the_next_line():
    blocks = parse_prose_blocks("**Why.**\nBecause it is faster.\n")
    assert blocks[0]["kind"] == "paragraph" and blocks[0]["text"] == "Because it is faster."


def test_list_item_run_in_label_is_stripped():
    blocks = parse_prose_blocks("- **Speed.** Exports finish in seconds.\n")
    assert blocks[0]["kind"] == "list_item"
    assert blocks[0]["text"] == "Exports finish in seconds." and blocks[0]["label"] == "Speed."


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
