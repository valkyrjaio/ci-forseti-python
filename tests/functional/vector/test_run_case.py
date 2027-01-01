#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path
from typing import Any, NoReturn

import pytest

from tests.fixtures.double_exception_fixture import DoubleExceptionFixture
from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from tests.fixtures.sample_fixture import SampleFixture
from tests.fixtures.source.sample_error_fixture import SampleErrorFixture
from tests.fixtures.source.sample_first_exception_fixture import SampleFirstExceptionFixture
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.vector_runner import VectorRunner

CASES = {
    case_id: case
    for case_id, case in HarnessVectorFixture.provide("run-case").items()
    if case[0].get("requires", "exceptions") == "exceptions"
}


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any]) -> None:
    runner = SampleFixture.get_runner(get_trees(case_input.get("trees", "two")))
    outcome = runner.check(SampleFixture.get_case(case_input), lambda value: consume(case_input["consumer"], value))

    assert outcome.status.value == expect["status"], outcome.message

    for text in expect["messageContains"]:
        assert text in outcome.message


def get_trees(trees: str) -> CodeTrees:
    tests = Path(__file__).parent

    match trees:
        case "two":
            return CodeTrees(tests.parents[1] / "fixtures" / "source", [tests])
        case "one":
            return CodeTrees(tests, [tests])
        case "none":
            return CodeTrees(HarnessVectorFixture.get_path("vectors"), [HarnessVectorFixture.get_path("manifests")])
        case _:
            raise ValueError(f"Unknown trees `{trees}`")


def consume(script: dict[str, Any], value: object) -> object:
    match script:
        case {"returns": result}:
            return result
        case {"returnsInput": _}:
            return value
        case {"returnsDecimal": number}:
            return float(number)
        case {"returnsIntegerKeys": keys}:
            return {int(key): item for key, item in keys.items()}
        case {"returnsAnyOrder": result}:
            return VectorRunner.any_order(result)
        case {"returnsAnyOrderIn": result}:
            return {"list": VectorRunner.any_order(result)}
        case {"returnsObject": result}:
            return type("ObjectFixture", (), {"value": result})()
        case _:
            raise_for(script)


def raise_for(script: dict[str, Any]) -> NoReturn:
    match script:
        case {"throws": name}:
            raise SampleFixture.get_throwable(name, script.get("message", ""))
        case {"throwsDouble": _}:
            raise DoubleExceptionFixture
        case {"nativeErrorIn": tree}:
            raise_native_error(tree)
        case {"assertionFails": _}:
            raise AssertionError("The assertion failed")
        case {"defect": reason}:
            raise VectorDefectException(reason)
        case {"unsupported": reason}:
            VectorRunner.unsupported(reason)
        case _:
            wrap(script)


def wrap(script: dict[str, Any]) -> NoReturn:
    try:
        match script:
            case {"wrapsDefect": reason}:
                raise VectorDefectException(reason)
            case {"wrapsNativeErrorIn": tree}:
                raise_native_error(tree)
            case {"wrapsUnsupported": reason}:
                VectorRunner.unsupported(reason)
    except Exception as error:
        raise SampleFirstExceptionFixture from error

    raise ValueError(f"Unknown consumer `{script}`")


def raise_native_error(tree: str) -> NoReturn:
    match tree:
        case "test":
            raise RuntimeError("The test failed")
        case "source":
            SampleErrorFixture.throw()
        case _:
            raise ValueError(f"Unknown tree `{tree}`")
