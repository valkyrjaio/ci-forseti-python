#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import math
from collections import OrderedDict
from enum import IntEnum

import pytest

from tests.fixtures.text_fixture import TextFixture
from valkyrja.forseti.support.value_comparison import ValueComparison
from valkyrja.forseti.vector.data.any_order_list import AnyOrderList

OBJECT = object()


class NumberFixture(IntEnum):
    """An enum whose cases are numbers."""

    ONE = 1


@pytest.mark.parametrize(
    ("expected", "actual"),
    [
        pytest.param(None, None, id="null"),
        pytest.param("a", "a", id="a-string"),
        pytest.param(False, False, id="a-boolean"),
        pytest.param(1, 1.0, id="an-integer-and-a-float"),
        pytest.param(1.0, 1, id="a-float-and-an-integer"),
        pytest.param([1], [1.0], id="an-integer-in-a-list"),
        pytest.param([], [], id="an-empty-list"),
        pytest.param({}, [], id="an-empty-map-and-an-empty-list"),
        pytest.param([], {}, id="an-empty-list-and-an-empty-map"),
        pytest.param({"a": 1, "b": {"c": 2, "d": 3}}, {"b": {"d": 3, "c": 2}, "a": 1}, id="the-keys-in-another-order"),
        pytest.param({"7": "a"}, {7: "a"}, id="an-integer-key"),
        pytest.param([1, 2, 1], AnyOrderList([2, 1, 1]), id="a-marked-list"),
        pytest.param([], AnyOrderList([]), id="an-empty-marked-list"),
        pytest.param({}, AnyOrderList([]), id="an-empty-map-and-an-empty-marked-list"),
        pytest.param([[1, 2], [3]], AnyOrderList([[3], AnyOrderList([2, 1])]), id="a-marked-list-in-a-marked-one"),
    ],
)
def test_equal_values(expected: object, actual: object) -> None:
    assert ValueComparison.is_equal(expected, actual)


@pytest.mark.parametrize(
    ("expected", "actual"),
    [
        pytest.param(None, False, id="null-and-false"),
        pytest.param(None, [], id="null-and-an-empty-list"),
        pytest.param([], None, id="an-empty-list-and-null"),
        pytest.param("a", "b", id="two-strings"),
        pytest.param(True, False, id="two-booleans"),
        pytest.param([], {"a": 1}, id="an-empty-list-and-a-map"),
        pytest.param({}, [1], id="an-empty-map-and-a-list"),
        pytest.param({"null": 1}, {None: 1}, id="a-key-that-is-no-text"),
        pytest.param({"a": 1}, {TextFixture.A: 1}, id="a-key-that-is-an-enum-case"),
        pytest.param({"1": 1}, {NumberFixture.ONE: 1}, id="a-key-that-is-a-number-enum-case"),
        pytest.param({"a": 1}, OrderedDict(a=1), id="a-map-and-another-class-of-map"),
        pytest.param(1, "1", id="a-number-and-its-text"),
        pytest.param(1, True, id="a-number-and-a-boolean"),
        pytest.param(False, 0, id="a-boolean-and-a-number"),
        pytest.param(1, 1.5, id="an-integer-and-another-float"),
        pytest.param(0.08, 0.09, id="two-floats"),
        pytest.param(1, math.nan, id="a-number-and-nan"),
        pytest.param([1, 2], [2, 1], id="the-order-of-a-list"),
        pytest.param([1], [1, 2], id="an-extra-element"),
        pytest.param([1, 2], [1], id="a-missing-element"),
        pytest.param({"a": 1}, {"a": 1, "b": 2}, id="an-extra-key"),
        pytest.param({"a": 1}, {"a": 2}, id="another-value"),
        pytest.param({"a": None}, {"b": None}, id="another-key"),
        pytest.param({"1": "a"}, {1: "a", "1": "a"}, id="two-keys-with-one-text"),
        pytest.param([1], {"0": 1}, id="a-list-and-a-map"),
        pytest.param({"a": 1}, [], id="a-map-and-an-empty-list"),
        pytest.param({"a": 1}, OBJECT, id="a-map-and-an-object"),
        pytest.param([1], (1,), id="a-list-and-a-tuple"),
        pytest.param(1, NumberFixture.ONE, id="a-number-and-an-enum-case"),
        pytest.param(None, AnyOrderList([]), id="a-marked-list-and-null"),
        pytest.param({"a": 1}, AnyOrderList([1]), id="a-marked-list-and-a-map"),
        pytest.param([1, 1, 2], AnyOrderList([1, 2, 2]), id="a-marked-list-with-another-count"),
        pytest.param([1], AnyOrderList([1, 1]), id="a-marked-list-with-more-elements"),
    ],
)
def test_other_values(expected: object, actual: object) -> None:
    assert not ValueComparison.is_equal(expected, actual)


@pytest.mark.parametrize(
    ("expected", "actual", "subset"),
    [
        pytest.param(
            {"a": {"b": 1}}, {"a": {"b": 2, "c": 3}, "d": 4}, {"a": {"b": 2}}, id="a-key-that-the-map-does-not-list"
        ),
        pytest.param({"a": None, "b": 1}, {"b": None}, {"b": None}, id="a-missing-key"),
        pytest.param({"7": 1}, {7: 2, 8: 3}, {7: 2}, id="an-integer-key"),
        pytest.param({"7": {"a": 1}}, {7: {"a": 2, "b": 3}}, {7: {"a": 2}}, id="a-map-under-an-integer-key"),
        pytest.param({"a": [1]}, {"a": [1, 2]}, {"a": [1, 2]}, id="a-list"),
        pytest.param([{"a": 1}], [{"a": 1, "b": 2}], [{"a": 1, "b": 2}], id="a-map-inside-a-list"),
        pytest.param({"a": {}}, {"a": {"b": 1}}, {"a": {"b": 1}}, id="an-empty-map"),
        pytest.param({"1": 2}, [1, 2], [1, 2], id="a-list-where-a-map-is-expected"),
        pytest.param({"a": 1}, OBJECT, OBJECT, id="a-result-that-is-no-map"),
    ],
)
def test_a_subset_keeps_the_listed_keys_only(expected: object, actual: object, subset: object) -> None:
    assert ValueComparison.get_subset(expected, actual) == subset


def test_a_subset_keeps_another_class_of_map_as_it_is() -> None:
    actual = OrderedDict(a=1, b=2)

    assert ValueComparison.get_subset({"a": 1}, actual) is actual


def test_the_comparison_keeps_a_marked_list() -> None:
    marked = AnyOrderList([2, 1])

    assert ValueComparison.is_equal([1, 2], marked)
    assert marked.elements == [2, 1]
