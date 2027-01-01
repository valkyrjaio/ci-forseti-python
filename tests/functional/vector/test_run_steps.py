#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from tests.fixtures.sample_fixture import SampleFixture
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.vector_step import VectorStep
from valkyrja.forseti.vector.vector_input import VectorInput
from valkyrja.forseti.vector.vector_runner import VectorRunner

CASES = HarnessVectorFixture.provide("run-steps")
RUNNER = SampleFixture.get_runner(CodeTrees(Path(__file__).parents[2] / "fixtures" / "source", [Path(__file__).parent]))


@dataclass
class ObjectFixture:
    """An object that a step returns, which equals each other one with its label."""

    label: str


class ScriptedFixture:
    """The scripted object of the vectors, which keeps one total for each name."""

    def __init__(self) -> None:
        self._totals: dict[str, int] = {}
        self._objects: dict[str, ObjectFixture] = {}

    def call(self, step: VectorStep, on: str = "parent") -> object:
        """Run one step."""
        name = step.on or on
        argument = step.args[0] if step.args else None

        match step.call:
            case "add":
                self._totals[name] = self._totals.get(name, 0) + VectorInput.integer(argument)
            case "total":
                return self._totals.get(name, 0)
            case "object":
                label = VectorInput.string(argument)

                return self._objects.setdefault(label, ObjectFixture(label))
            case "newObject":
                return ObjectFixture(VectorInput.string(argument))
            case "throw":
                raise SampleFixture.get_throwable(VectorInput.string(argument))
            case "nativeError":
                raise RuntimeError("The test failed")
            case "rejected":
                return None
            case "unsupported":
                VectorRunner.unsupported("no greeter")
            case "nested":
                RUNNER.run_nested_steps(argument, lambda nested: self.call(nested, name))
            case _:
                raise VectorDefectException(f"The test maps no call `{step.call}`")

        return None

    def project(self, step: VectorStep, result: object) -> object:
        """Turn the raw result of a step into neutral data."""
        if step.call == "rejected":
            raise SampleFixture.get_throwable(VectorInput.string(step.args[0]))

        return result.label if isinstance(result, ObjectFixture) else result


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any]) -> None:
    scripted = ScriptedFixture()
    outcome = RUNNER.check(
        SampleFixture.get_case(case_input),
        lambda value: RUNNER.run_steps(VectorInput.map(value).get("steps"), scripted.call, scripted.project),
    )

    assert outcome.status.value == expect["status"], outcome.message

    for text in expect["messageContains"]:
        assert text in outcome.message
