"""Differential test: the scorer's block parser and the generator's re-derivation
must agree on every document (E95, issue 168).

`bench/metrics/markdown_blocks.py` is normative (bench/README.md, "The block
parser (normative)"). `bench/generator/blockparse.py` is an independent copy
that the generator uses to check its own addresses. They are kept independent on
purpose, so this test is what keeps them from drifting: it parses each case with
both and compares block kind, heading level, heading title, and the 1-based
paragraph numbering the scorer resolves locations against.
"""

from __future__ import annotations

import pytest

from bench.generator.blockparse import parse_markdown_blocks
from bench.metrics.markdown_blocks import parse_blocks

CASES: dict[str, str] = {
    "backtick_fence_blank_inside": "intro\n\n```\ncode\n\nmore\n```\n\nafter\n",
    "tilde_fence_holds_backtick_line": "intro\n\n~~~\ncode\n```\n\nstill code\n~~~\n\nafter paragraph\n",
    "backtick_fence_holds_tilde_line": "intro\n\n```\ncode\n~~~\n\nstill code\n```\n\nafter\n",
    "longer_opener_short_inner_fence": "a\n\n````\nx\n```\n\ny\n````\n\nb\n",
    "longer_closing_fence": "a\n\n```\nx\n\n`````\n\nb\n",
    "closing_fence_shorter_than_opener": "a\n\n`````\nx\n```\n\ny\n`````\n\nb\n",
    "tilde_longer_closing": "a\n\n~~~\nx\n\n~~~~~\n\nb\n",
    "unclosed_backtick_fence": "a\n\n```\nx\n\ny\n\nz\n",
    "unclosed_tilde_fence": "a\n\n~~~\nx\n\ny\n",
    "fence_with_info_string": "a\n\n```python\nx = 1\n\ny = 2\n```\n\nb\n",
    "fence_closer_with_trailing_text_is_not_closer": "a\n\n```\nx\n``` not a closer\n\ny\n```\n\nb\n",
    "fence_closer_with_trailing_spaces": "a\n\n```\nx\n```   \n\nb\n",
    "fence_indented_three": "a\n\n   ```\nx\n\n   ```\n\nb\n",
    "fence_indented_four_is_indented_code": "a\n\n    ```\nx\n\nb\n",
    "inner_fence_lookalike_indented_four": "a\n\n```\nx\n    ```\n\ny\n```\n\nb\n",
    "two_fences_back_to_back": "```\na\n```\n```\nb\n\nc\n```\n\nend\n",
    "fence_directly_after_paragraph_line": "para\n```\nnot a fence block\n\nnext\n",
    "two_backticks_is_not_a_fence": "a\n\n``\nx\n\nb\n",
    "table": "a\n\n| h1 | h2 |\n|----|----|\n| 1 | 2 |\n\nb\n",
    "table_then_paragraph_adjacent": "| h |\n| - |\nwords\n\nb\n",
    "blockquote": "a\n\n> quoted\n> more\n\nb\n",
    "blockquote_with_fence_inside": "a\n\n> ```\n> x\n\nb\n",
    "bullet_list": "a\n\n- one\n- two\n\nb\n",
    "ordered_list_dot_and_paren": "a\n\n1. one\n\n2) two\n\nb\n",
    "list_marker_without_space_is_paragraph": "a\n\n-not a list\n\n*emph*\n\nb\n",
    "list_marker_with_tab": "a\n\n-\tone\n\nb\n",
    "atx_heading_levels": "# H1\n\n## H2\n\ntext\n\n### H3 ##\n\nmore\n",
    "atx_without_space_is_paragraph": "#nospace\n\ntext\n",
    "bare_hash_heading": "#\n\ntext\n",
    "seven_hashes_is_paragraph": "####### x\n\ntext\n",
    "setext_h1_and_h2": "Title\n=====\n\nSub\n---\n\ntext\n",
    "setext_three_lines_is_paragraph": "a\nb\n---\n\nx\n",
    "setext_underline_with_trailing_space": "Title\n===  \n\nx\n",
    "html_block": "a\n\n<div>\nx\n</div>\n\nb\n",
    "html_comment_and_closing": "<!-- c -->\n\n</p>\n\nb\n",
    "lt_digit_is_paragraph": "<3 hearts\n\nb\n",
    "indented_code_four_spaces": "a\n\n    code\n\nb\n",
    "indented_code_tab": "a\n\n\tcode\n\nb\n",
    "three_space_indented_paragraph": "a\n\n   indented para\n\nb\n",
    "whitespace_only_lines_are_blank": "a\n \t \nb\n\n\n\nc\n",
    "multiple_blank_lines_and_no_trailing_newline": "a\n\n\n\nb",
    "crlf_free_leading_and_trailing_blank": "\n\na\n\n\n",
    "empty_document": "",
    "only_blank": "\n \n",
    "mixed_realistic": (
        "# Notice\n\nIntro text.\n\n## Steps\n\n1. one\n2. two\n\n```sh\n"
        "run\n\nrun again\n```\n\nClosing paragraph.\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n> note\n\nEnd.\n"
    ),
}


def _scorer(text: str) -> list[tuple[str, int, str | None]]:
    return [(b.kind, b.level or 0, b.title) for b in parse_blocks(text)]


def _generator(text: str) -> list[tuple[str, int, str | None]]:
    return [(b.kind, b.level, b.title) for b in parse_markdown_blocks(text)]


@pytest.mark.parametrize("name", sorted(CASES))
def test_parsers_agree_on_block_structure(name: str) -> None:
    text = CASES[name]
    assert _scorer(text) == _generator(text)


@pytest.mark.parametrize("name", sorted(CASES))
def test_parsers_agree_on_paragraph_numbering(name: str) -> None:
    text = CASES[name]
    scorer_paragraphs = [b for b in parse_blocks(text) if b.kind == "paragraph"]
    generator_paragraphs = [b for b in parse_markdown_blocks(text) if b.kind == "paragraph"]
    assert len(scorer_paragraphs) == len(generator_paragraphs)


def test_tilde_fence_holding_a_backtick_line_is_one_block() -> None:
    """The E95 probe: a backtick line inside a tilde fence does not close it."""
    blocks = parse_blocks(CASES["tilde_fence_holds_backtick_line"])
    assert [b.kind for b in blocks] == ["paragraph", "other", "paragraph"]
    assert blocks[1].lines[-1] == "~~~"
