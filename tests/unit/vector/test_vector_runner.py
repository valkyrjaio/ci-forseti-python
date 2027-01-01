#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

from tests.fixtures.source.sample_error_fixture import SampleErrorFixture
from tests.fixtures.source.sample_first_exception_fixture import SampleFirstExceptionFixture
from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.any_order_list import AnyOrderList
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.enum.comparison import Comparison
from valkyrja.forseti.vector.vector_runner import VectorRunner

TESTS = Path(__file__).parent
TREES = CodeTrees(TESTS.parents[1] / "fixtures" / "source", [TESTS])


def throw_sample(value: object) -> None:
    raise SampleFirstExceptionFixture("a")


def throw_native(value: object) -> None:
    SampleErrorFixture.throw()


def wrap_twice(value: object) -> None:
    try:
        try:
            raise RuntimeError("a")
        except RuntimeError as error:
            raise SampleFirstExceptionFixture from error
    except SampleFirstExceptionFixture as error:
        raise SampleFirstExceptionFixture from error


def replace_native(value: object) -> None:
    try:
        raise RuntimeError("a")
    finally:
        raise SampleFirstExceptionFixture


def hide_native(value: object) -> None:
    try:
        raise RuntimeError("a")
    except RuntimeError:
        raise SampleFirstExceptionFixture from None


def replace_two(value: object) -> None:
    try:
        raise RuntimeError("a")
    except RuntimeError:
        raise SampleFirstExceptionFixture from SampleFirstExceptionFixture("b")


def decode_invalid_json(value: object) -> None:
    json.loads("")


def fail_assertion(value: object) -> None:
    raise AssertionError("a")


def raise_from_itself(value: object) -> None:
    error = SampleFirstExceptionFixture("a")

    raise error from error


@dataclass
class EqualExceptionFixture(Exception):
    """A throwable that equals each other one of its class."""


def wrap_in_equal_errors(value: object) -> None:
    try:
        try:
            raise RuntimeError("a")
        except RuntimeError as error:
            raise EqualExceptionFixture from error
    except EqualExceptionFixture as error:
        raise EqualExceptionFixture from error


def raise_from_stored_error(value: object) -> None:
    stored: list[RuntimeError] = []

    try:
        raise RuntimeError("a")
    except RuntimeError as error:
        stored.append(error)

    raise SampleFirstExceptionFixture from stored[0]


def report_missing_class(value: object) -> None:
    try:
        raise ImportError("a")
    except ImportError:
        VectorRunner.unsupported("no class")


DEFECT = Outcome(OutcomeStatus.DEFECT, "The test itself failed, not the operation: a")


@pytest.mark.parametrize(
    ("names", "consumer", "throws", "expected"),
    [
        pytest.param(
            None, throw_sample, "SampleFirstExceptionFixture", Outcome(OutcomeStatus.PASS), id="the-class-name"
        ),
        pytest.param(
            None, throw_native, "RuntimeError", Outcome(OutcomeStatus.PASS), id="a-native-error-of-the-source"
        ),
        pytest.param(
            lambda _: ["Outer", "Inner"], throw_sample, "Inner", Outcome(OutcomeStatus.PASS), id="an-inner-shared-name"
        ),
        pytest.param(
            lambda _: ["Outer", "Inner"],
            throw_sample,
            None,
            Outcome(OutcomeStatus.FAILURE, "The operation threw `Outer`: a"),
            id="a-message-holds-the-outermost-name",
        ),
        pytest.param(
            lambda _: [],
            throw_sample,
            "SampleFirstExceptionFixture",
            Outcome(
                OutcomeStatus.FAILURE,
                "Expected `SampleFirstExceptionFixture`, and the operation threw `SampleFirstExceptionFixture`: a",
            ),
            id="a-throwable-with-no-shared-name",
        ),
        pytest.param(None, wrap_twice, "SampleFirstExceptionFixture", DEFECT, id="a-defect-that-two-throwables-wrap"),
        pytest.param(None, replace_native, "SampleFirstExceptionFixture", DEFECT, id="a-defect-that-a-raise-replaces"),
        pytest.param(None, hide_native, "SampleFirstExceptionFixture", DEFECT, id="a-defect-that-a-raise-hides"),
        pytest.param(None, replace_two, "SampleFirstExceptionFixture", DEFECT, id="a-defect-beside-another-cause"),
        pytest.param(None, wrap_in_equal_errors, "EqualExceptionFixture", DEFECT, id="a-defect-behind-equal-errors"),
        pytest.param(
            None, raise_from_stored_error, "SampleFirstExceptionFixture", DEFECT, id="a-defect-that-is-only-the-cause"
        ),
        pytest.param(
            None,
            decode_invalid_json,
            "JSONDecodeError",
            Outcome(
                OutcomeStatus.DEFECT,
                "The test itself failed, not the operation: Expecting value: line 1 column 1 (char 0)",
            ),
            id="an-error-of-a-module-in-a-package",
        ),
        pytest.param(
            None, raise_from_itself, "SampleFirstExceptionFixture", Outcome(OutcomeStatus.PASS), id="its-own-cause"
        ),
        pytest.param(
            None,
            report_missing_class,
            None,
            Outcome(OutcomeStatus.FAILURE, "This port does not implement the operation: no class"),
            id="a-missing-operation-in-an-except-block",
        ),
    ],
)
def test_the_outcome_of_a_throwable(
    names: Callable[[Exception], list[str]] | None,
    consumer: Callable[[object], object],
    throws: str | None,
    expected: Outcome,
) -> None:
    case = VectorCase("a", "sample", None, None, throws, False, None, Comparison.EXACT, True)

    assert VectorRunner(TREES, names).check(case, consumer) == expected


def test_a_failed_assertion_is_a_defect_wherever_it_is_raised() -> None:
    case = VectorCase("a", "sample", None, None, "AssertionError", False, None, Comparison.EXACT, True)

    assert VectorRunner(CodeTrees(TESTS, [])).check(case, fail_assertion) == DEFECT


def test_an_interrupt_leaves_the_runner() -> None:
    def interrupt(value: object) -> None:
        raise KeyboardInterrupt

    case = VectorCase("a", "sample", None, None, None, True, None, Comparison.EXACT, True)

    with pytest.raises(KeyboardInterrupt):
        VectorRunner(TREES).check(case, interrupt)


def test_only_a_list_has_no_order() -> None:
    assert VectorRunner.any_order([1, 2]) == AnyOrderList([1, 2])
    assert VectorRunner.any_order({"a": 1}) == {"a": 1}
    assert VectorRunner.any_order(None) is None
