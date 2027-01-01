#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from collections.abc import Callable, Mapping
from typing import Any, Final

import pytest

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.vector_input import VectorInput

CASES = HarnessVectorFixture.provide("read-input")

READS: Final[Mapping[str, Callable[[object], object]]] = {
    "map": VectorInput.map,
    "list": VectorInput.list,
    "string": VectorInput.string,
    "integer": VectorInput.integer,
    "number": VectorInput.number,
    "boolean": VectorInput.boolean,
}


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any]) -> None:
    if expect["status"] == "pass":
        actual = read(case_input)

        assert actual == expect["result"]
        # The values 7 and 7.0 are equal in Python.
        assert type(actual) is type(expect["result"])

        return

    assert expect["status"] == "defect"

    with pytest.raises(VectorDefectException) as raised:
        read(case_input)

    for text in expect["messageContains"]:
        assert text in str(raised.value)


def read(case_input: dict[str, Any]) -> object:
    value = case_input["value"]

    match case_input["read"]:
        case "name":
            return VectorInput.name(value, case_input["names"])
        case "optional":
            return VectorInput.optional(value, READS[case_input["of"]])
        case name:
            return READS[name](value)
