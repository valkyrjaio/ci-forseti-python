#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import math
from collections import OrderedDict
from enum import StrEnum

import pytest

from valkyrja.forseti.support.value_text import ValueText
from valkyrja.forseti.vector.data.any_order_list import AnyOrderList


class TextFixture(StrEnum):
    """An enum whose cases are texts."""

    A = "a"


@pytest.mark.parametrize(
    ("value", "text"),
    [
        pytest.param(None, "null", id="null"),
        pytest.param(1, "1", id="a-number"),
        pytest.param("\u00e9/\u2028", '"\u00e9/\u2028"', id="an-unescaped-text"),
        pytest.param('"\\\n', '"\\"\\\\\\n"', id="an-escaped-text"),
        pytest.param([10, 9, "a"], '[10,9,"a"]', id="a-list-in-its-order"),
        pytest.param(
            {"b": [{"d": 1, "c": 2}], "B": 3, "10": 4, "9": 5},
            '{"10":4,"9":5,"B":3,"b":[{"c":2,"d":1}]}',
            id="the-keys-of-each-map",
        ),
        pytest.param({10: "a", 9: "b"}, '{"10":"a","9":"b"}', id="a-map-with-integer-keys"),
        pytest.param({}, "{}", id="an-empty-map"),
        pytest.param(True, "true", id="a-boolean"),
        pytest.param(1.5, "1.5", id="a-decimal"),
        pytest.param(math.inf, "<float>", id="an-endless-number"),
        pytest.param({"a": object()}, '{"a":<object>}', id="an-object"),
        pytest.param([TextFixture.A], "[<TextFixture>]", id="an-enum-case"),
        pytest.param({TextFixture.A: 1}, '{"<TextFixture>":1}', id="a-key-that-is-an-enum-case"),
        pytest.param((1,), "<tuple>", id="a-tuple"),
        pytest.param(OrderedDict(a=1), "<OrderedDict>", id="another-class-of-map"),
        pytest.param(AnyOrderList([2, 1]), "[2,1]", id="a-marked-list"),
    ],
)
def test_the_text_of_a_value(value: object, text: str) -> None:
    assert ValueText.from_value(value) == text
