#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import sys
from collections.abc import Callable
from typing import NoReturn

from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.support.value_comparison import ValueComparison
from valkyrja.forseti.support.value_text import ValueText
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.throwable.exception.vector_failure_exception import VectorFailureException
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.any_order_list import AnyOrderList
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.data.vector_step import VectorStep
from valkyrja.forseti.vector.enum.comparison import Comparison
from valkyrja.forseti.vector.factory.vector_step_factory import VectorStepFactory
from valkyrja.forseti.vector.vector_input import VectorInput


class VectorRunner:
    def __init__(self, trees: CodeTrees, names: Callable[[Exception], list[str]] | None = None) -> None:
        self._trees = trees
        # Gives the shared names of a throwable, the outermost first, or None for the class name.
        self._names = names

    @staticmethod
    def any_order(value: object) -> object:
        """Mark a list whose order does not count, and get any other value back unchanged."""
        return AnyOrderList(value) if isinstance(value, list) else value

    @staticmethod
    def unsupported(reason: str) -> NoReturn:
        """Report that the port has no code for the operation."""
        raise VectorFailureException(f"This port does not implement the operation: {reason}")

    def check(self, case: VectorCase, consumer: Callable[[object], object]) -> Outcome:
        """Check one case against the code of the port, which the consumer calls with the input."""
        outcome = self._get_outcome(case, consumer)

        if case.declared or outcome.status is not OutcomeStatus.FAILURE:
            return outcome

        return Outcome(
            OutcomeStatus.GAP,
            f"Gap: parity.json does not declare the component `{case.component}`. {outcome.message}",
        )

    def run_steps(
        self,
        steps: object,
        call: Callable[[VectorStep], object],
        project: Callable[[VectorStep, object], object] | None = None,
    ) -> list[object]:
        """Run the steps of an input in order, and get the result of each step as neutral data."""
        created = VectorStepFactory.from_input(steps, "parent")
        raw: list[object] = []
        results: list[object] = []

        for index, step in enumerate(created):
            try:
                result = self._run_step(step, raw, call)
                results.append(self._project_step(step, result, project))
            except Exception as throwable:
                is_final = self._is_final(throwable)

                if step.catches and not is_final:
                    result = None
                    results.append(self._get_name(throwable))
                elif is_final or index == len(created) - 1:
                    raise
                else:
                    raise VectorFailureException(
                        f"Step {index} `{step.call}` threw before the last step: {self._describe(throwable)}"
                    ) from throwable

            raw.append(result)

        return results

    def run_nested_steps(self, steps: object, call: Callable[[VectorStep], object]) -> None:
        """Run a list of steps inside a call, such as the steps of a factory."""
        raw: list[object] = []

        for step in VectorStepFactory.from_input(steps, None):
            try:
                result = self._run_step(step, raw, call)
            except Exception as throwable:
                if not step.catches or self._is_final(throwable):
                    raise

                result = None

            raw.append(result)

    def _run_step(self, step: VectorStep, raw: list[object], call: Callable[[VectorStep], object]) -> object:
        """Run one step, and get its raw result."""
        if step.call == "same":
            result: object = self._get_earlier_result(step, 0, raw) is self._get_earlier_result(step, 1, raw)
        else:
            result = call(step)

        return None if step.catches else result

    def _project_step(
        self, step: VectorStep, result: object, project: Callable[[VectorStep, object], object] | None
    ) -> object:
        return result if project is None or step.catches or step.call == "same" else project(step, result)

    def _get_earlier_result(self, step: VectorStep, argument: int, raw: list[object]) -> object:
        """Get the raw result of the earlier step that an argument of `same` names."""
        index = VectorInput.integer(step.args[argument] if argument < len(step.args) else None)

        # A negative index counts from the end of a list in Python.
        if index not in range(len(raw)):
            raise VectorDefectException(f"The step `same` names the step {index}, which did not run yet")

        return raw[index]

    def _is_final(self, throwable: Exception) -> bool:
        """Check whether a throwable leaves the steps unchanged, because it is no result of the operation."""
        return self._get_defect(throwable) is not None or self._get_failure_of_throwable(throwable) is not None

    def _get_outcome(self, case: VectorCase, consumer: Callable[[object], object]) -> Outcome:
        try:
            result = consumer(case.input)
        except Exception as throwable:
            return self._get_outcome_of_throwable(case, throwable)

        return self._get_outcome_of_result(case, result)

    def _get_outcome_of_result(self, case: VectorCase, result: object) -> Outcome:
        if case.throws is not None:
            return self._get_failure(
                f"Expected `{case.throws}`, and the operation returned {ValueText.from_value(result)}"
            )

        if case.fails:
            return self._get_failure(f"Expected the operation to fail, and it returned {ValueText.from_value(result)}")

        if case.compare is Comparison.SUBSET:
            result = ValueComparison.get_subset(case.expect, result)

        if ValueComparison.is_equal(case.expect, result):
            return Outcome(OutcomeStatus.PASS)

        return self._get_failure(
            f"Expected: {ValueText.from_value(case.expect)}. Actual: {ValueText.from_value(result)}"
        )

    def _get_outcome_of_throwable(self, case: VectorCase, throwable: Exception) -> Outcome:
        defect = self._get_defect(throwable)

        if defect is not None:
            return Outcome(OutcomeStatus.DEFECT, f"The test itself failed, not the operation: {defect}")

        failure = self._get_failure_of_throwable(throwable)

        if failure is not None:
            return self._get_failure(str(failure))

        if case.fails:
            return Outcome(OutcomeStatus.PASS)

        if case.throws is None:
            return self._get_failure(f"The operation threw {self._describe(throwable)}")

        return self._compare_throwable(case.throws, case.message, throwable)

    def _compare_throwable(self, name: str, message: str | None, throwable: Exception) -> Outcome:
        if name not in self._get_names(throwable):
            return self._get_failure(f"Expected `{name}`, and the operation threw {self._describe(throwable)}")

        if message is not None and message != str(throwable):
            return self._get_failure(
                f"Expected the message {ValueText.from_value(message)}, "
                f"and the operation threw the message {ValueText.from_value(str(throwable))}"
            )

        return Outcome(OutcomeStatus.PASS)

    def _get_defect(self, throwable: Exception) -> BaseException | None:
        """Get the throwable in a chain that is a defect of the test, or None when the operation raised each one."""
        return next((cause for cause in self._get_chain(throwable) if self._is_defect(cause, throwable)), None)

    def _is_defect(self, cause: BaseException, throwable: Exception) -> bool:
        # The code under test never asserts, so a failed assertion belongs to the test.
        if isinstance(cause, VectorDefectException | AssertionError):
            return True

        if not self._is_native(cause):
            return False

        raised_by_tests = self._trees.get_raised_by_tests(cause)

        # A cause of an unknown origin leaves the decision to the throwable that wraps it.
        return cause is throwable if raised_by_tests is None else raised_by_tests

    def _is_native(self, throwable: BaseException) -> bool:
        """Check whether Python or its standard library declares the class of a throwable."""
        return type(throwable).__module__.partition(".")[0] in sys.stdlib_module_names

    def _get_failure_of_throwable(self, throwable: Exception) -> BaseException | None:
        """Get the failure that a throwable carries, which satisfies no case."""
        return next((cause for cause in self._get_chain(throwable) if isinstance(cause, VectorFailureException)), None)

    def _get_chain(self, throwable: Exception) -> list[BaseException]:
        """Get a throwable and each of its causes, the outermost first."""
        chain: list[BaseException] = []
        causes: list[BaseException | None] = [throwable]

        while causes:
            cause = causes.pop(0)

            # An error can be its own cause, and two errors can be equal.
            if cause is None or any(cause is seen for seen in chain):
                continue

            chain.append(cause)
            causes.append(cause.__cause__)

            # A test can report a missing operation from an `except` block, and the caught error is no defect then.
            if not isinstance(cause, VectorFailureException):
                causes.append(cause.__context__)

        return chain

    def _describe(self, throwable: Exception) -> str:
        """Write the name and the message of a throwable."""
        return f"`{self._get_name(throwable)}`: {throwable}"

    def _get_name(self, throwable: Exception) -> str:
        """Get the outermost shared name of a throwable, or its class name where it has none."""
        return next(iter(self._get_names(throwable)), type(throwable).__name__)

    def _get_names(self, throwable: Exception) -> list[str]:
        """Get the shared names of a throwable, the outermost first."""
        return [type(throwable).__name__] if self._names is None else self._names(throwable)

    def _get_failure(self, message: str) -> Outcome:
        return Outcome(OutcomeStatus.FAILURE, message)
