#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from unittest.mock import Mock

import pytest

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.vector_input import VectorInput


def test_a_value_that_is_no_list_is_a_defect() -> None:
    with pytest.raises(VectorDefectException) as raised:
        VectorInput.list(None)

    assert str(raised.value) == "The test reads a list, and the vector holds null"


def test_a_boolean_is_no_number() -> None:
    with pytest.raises(VectorDefectException) as raised:
        VectorInput.number(False)

    assert str(raised.value) == "The test reads a number, and the vector holds false"


@pytest.mark.parametrize(("value", "expected"), [(-3.0, -3), (9007199254740993, 9007199254740993), (0, 0)])
def test_an_integer_keeps_its_value(value: object, expected: int) -> None:
    actual = VectorInput.integer(value)

    assert actual == expected
    assert type(actual) is int


def test_a_name_can_map_to_none() -> None:
    assert VectorInput.name("NONE", {"NONE": None}) is None


def test_the_read_of_an_optional_value_does_not_run_for_null() -> None:
    read = Mock()

    assert VectorInput.optional(None, read) is None

    read.assert_not_called()
