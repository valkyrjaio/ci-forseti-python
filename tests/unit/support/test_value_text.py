#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import pytest

from valkyrja.forseti.support.value_text import ValueText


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
    ],
)
def test_the_text_of_a_value(value: object, text: str) -> None:
    assert ValueText.from_value(value) == text
