#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import pytest

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.enum.comparison import Comparison
from valkyrja.forseti.vector.factory.vector_file_factory import VectorFileFactory

CASE: dict[str, object] = {"id": "a", "expect": 1}


def test_a_file_of_every_port() -> None:
    cases = [{"id": "1", "expect": None}, {"id": "b", "fails": True}]
    file = VectorFileFactory.from_map("a.b.c", {"operation": "a.b.c", "returns": "any", "cases": cases}, True)

    assert file.adapter is None
    assert [case.case_id for case in file.cases] == ["1", "b"]
    assert file.cases[0].component == "a"
    assert file.cases[0].compare is Comparison.EXACT
    assert file.cases[0].declared
    assert not file.cases[0].fails
    assert file.cases[1].fails


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        pytest.param({"cases": [CASE]}, "it names the operation ``", id="no-operation"),
        pytest.param({"compare": None, "cases": [CASE]}, "`compare` must be `subset`", id="a-null-compare"),
        pytest.param({"adapter": None, "cases": [CASE]}, "`adapter` must be a string", id="a-null-adapter"),
        pytest.param({"cases": "a"}, "it holds no cases", id="cases-that-are-no-list"),
        pytest.param({"cases": {"a": CASE}}, "it holds no cases", id="a-map-of-cases"),
        pytest.param({"adapter": 1}, "`adapter` must be a string", id="the-adapter-before-the-cases"),
        pytest.param({"case": 1}, "it holds the unknown key `case`", id="an-unknown-key-before-the-operation"),
        pytest.param({"operation": "b", "compare": 1}, "it names the operation `b`", id="the-operation-first"),
        pytest.param({"compare": 1, "adapter": 1}, "`compare` must be `subset`", id="the-compare-before-the-adapter"),
        pytest.param({"cases": [CASE, {**CASE, "id": ""}]}, "case 1 has no id", id="an-empty-id"),
        pytest.param({"cases": [{**CASE, "id": 1}]}, "case 0 has no id", id="an-id-that-is-no-string"),
        pytest.param(
            {"cases": [{"id": "a", "throw": "b"}]},
            "the case `a` holds the unknown key `throw`",
            id="an-unknown-case-key-before-the-outcome",
        ),
        pytest.param(
            {"cases": [CASE, {"id": "a", "throw": "b"}]},
            "the id `a` appears twice",
            id="a-repeated-id-before-the-keys-of-the-case",
        ),
        pytest.param(
            {"cases": [{"id": "a"}, {}]},
            "the case `a` must hold one of `expect`, `throws` and `fails`",
            id="the-first-case-before-the-second",
        ),
        pytest.param(
            {"cases": [{"id": "a", "fails": 1}]},
            "`fails` of the case `a` must be `true`",
            id="a-number-that-equals-true",
        ),
        pytest.param(
            {"cases": [{"id": "a", "throws": 1, "message": 2}]},
            "`throws` of the case `a` must be a string",
            id="the-throws-before-the-message",
        ),
        pytest.param(
            {"cases": [{"id": "a", "fails": 1, "message": "b"}]},
            "`message` of the case `a` must be a string beside `throws`",
            id="the-message-before-the-fails",
        ),
    ],
)
def test_an_invalid_map(data: dict[str, object], reason: str) -> None:
    named = {} if "operation" in data or reason.endswith("``") else {"operation": "a.b"}

    with pytest.raises(VectorDefectException) as raised:
        VectorFileFactory.from_map("a.b", {**named, **data}, True)

    assert str(raised.value) == f"The vector file of the operation `a.b` is not valid: {reason}"
