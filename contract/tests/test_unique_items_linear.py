"""E90: the validator's uniqueItems check is linear and keeps JSON Schema's meaning.

what-it-is:   tests for contract.validate's replacement uniqueItems keyword
what-it-does: checks it agrees with the stock jsonschema keyword on valid
              and duplicate arrays, and that 8000 distinct objects validate
              inside a bound
why:          the stock keyword compares every pair of objects, which made
              the scripted lanes take minutes on large artifacts. 8000
              findings take well under 1 s here and minutes with the stock
              keyword; the 10 s bound is for slow CI runners.
used-by:      `python -m pytest`
"""

from __future__ import annotations

import time

import jsonschema
import pytest

from contract import validate

_SCHEMA = {"type": "array", "uniqueItems": True}
_STOCK = jsonschema.Draft202012Validator(_SCHEMA)
_FAST = validate._validator_class(jsonschema.Draft202012Validator)(_SCHEMA)


def _messages(validator, instance):
    return [e.message for e in validator.iter_errors(instance)]


@pytest.mark.parametrize(
    "instance",
    [
        [],
        [1, 2, 3],
        [1, 1],
        [1, 1.0],
        [1, True],
        [0, False],
        ["a", "a"],
        ["1", 1],
        [{"a": 1, "b": 2}, {"b": 2, "a": 1}],
        [{"a": 1}, {"a": True}],
        [{"a": [1, {"b": None}]}, {"a": [1, {"b": None}]}],
        [{"a": [1, 2]}, {"a": [2, 1]}],
        [[1, 2], [1, 2]],
        [[1, True], [1, 1]],
        [None, None],
        [None, False],
        [{"a": 1}, {"a": 2}, {"a": 1}],
    ],
)
def test_agrees_with_the_stock_keyword(instance):
    assert _messages(_FAST, instance) == _messages(_STOCK, instance)


def test_eight_thousand_distinct_objects_validate_within_the_bound():
    findings = [{"criterion": f"X-{i}", "evidence": f"quote {i}", "n": i} for i in range(8000)]
    started = time.perf_counter()
    assert _messages(_FAST, findings) == []
    assert time.perf_counter() - started < 10.0
