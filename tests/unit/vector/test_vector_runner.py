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
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.throwable.exception.vector_failure_exception import VectorFailureException
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.any_order_list import AnyOrderList
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.data.vector_step import VectorStep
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


def test_the_steps_need_no_projection() -> None:
    steps = [{"call": "a"}, {"call": "same", "args": [0, 0]}, {"call": "same", "args": [0, 0], "catches": True}]

    assert VectorRunner(TREES).run_steps(steps, lambda _: 1) == [1, True, None]


@pytest.mark.parametrize(
    ("args", "message"),
    [
        pytest.param([0], "The test reads an integer, and the vector holds null", id="one-argument"),
        pytest.param([0, 1], "The step `same` names the step 1, which did not run yet", id="a-later-step"),
        pytest.param([-1, 0], "The step `same` names the step -1, which did not run yet", id="a-negative-index"),
    ],
)
def test_a_same_step_names_two_earlier_steps(args: list[object], message: str) -> None:
    with pytest.raises(VectorDefectException) as raised:
        VectorRunner(TREES).run_steps([{"call": "a"}, {"call": "same", "args": args}], lambda _: 1)

    assert str(raised.value) == message


def test_a_step_runs_on_the_parent_unless_it_names_an_object() -> None:
    steps = [{"call": "a"}, {"call": "a", "on": "b"}]

    assert VectorRunner(TREES).run_steps(steps, lambda step: step.on) == ["parent", "b"]


def test_the_result_of_a_same_step_has_no_projection() -> None:
    steps = [{"call": "a"}, {"call": "same", "args": [0, 0]}]

    assert VectorRunner(TREES).run_steps(steps, lambda _: 1, lambda step, result: "b") == ["b", True]


def test_a_step_that_throws_before_the_last_one_names_the_throwable() -> None:
    with pytest.raises(VectorFailureException) as raised:
        VectorRunner(TREES).run_steps([{"call": "b"}, {"call": "b"}], throw_sample)

    assert str(raised.value) == "Step 0 `b` threw before the last step: `SampleFirstExceptionFixture`: a"


def test_a_missing_operation_leaves_the_steps_unchanged() -> None:
    with pytest.raises(VectorFailureException) as raised:
        VectorRunner(TREES).run_steps([{"call": "a"}, {"call": "a"}], report_missing_class)

    assert str(raised.value) == "This port does not implement the operation: no class"


def test_a_nested_step_does_not_catch_a_defect() -> None:
    def call(step: VectorStep) -> None:
        raise VectorDefectException(f"The test maps no call `{step.call}`")

    with pytest.raises(VectorDefectException) as raised:
        VectorRunner(TREES).run_nested_steps([{"call": "a", "catches": True}], call)

    assert str(raised.value) == "The test maps no call `a`"


def test_a_nested_step_names_its_object_only_when_the_vector_does() -> None:
    names: list[str | None] = []

    VectorRunner(TREES).run_nested_steps([{"call": "a"}, {"call": "a", "on": "b"}], lambda step: names.append(step.on))

    assert names == [None, "b"]


def test_a_nested_same_step_can_name_a_caught_step() -> None:
    calls: list[str] = []

    def call(step: VectorStep) -> None:
        calls.append(step.call)

        if step.catches:
            throw_sample(step)

    steps = [{"call": "a", "catches": True}, {"call": "a"}, {"call": "same", "args": [0, 1]}]

    VectorRunner(TREES).run_nested_steps(steps, call)

    assert calls == ["a", "a"]
