#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from collections.abc import Callable, Sequence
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
    ],
)
def test_the_outcome_of_a_throwable(
    names: Callable[[Exception], Sequence[str]] | None,
    consumer: Callable[[object], object],
    throws: str | None,
    expected: Outcome,
) -> None:
    case = VectorCase("a", "sample", None, None, throws, False, None, Comparison.EXACT, True)

    assert VectorRunner(TREES, names).check(case, consumer) == expected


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
