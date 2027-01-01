#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from typing import Any

from tests.fixtures.source.sample_first_exception_fixture import SampleFirstExceptionFixture
from tests.fixtures.source.sample_second_exception_fixture import SampleSecondExceptionFixture
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.enum.comparison import Comparison
from valkyrja.forseti.vector.vector_runner import VectorRunner


class SampleFixture:
    """Builds what the vectors of the runner describe for the sample component."""

    @staticmethod
    def get_case(case_input: dict[str, Any]) -> VectorCase:
        """Get the case that the input of a vector describes."""
        case = case_input["case"]

        return VectorCase(
            case_id="sample-case",
            component="sample",
            input=case.get("input"),
            expect=case.get("expect"),
            throws=case.get("throws"),
            fails=case.get("fails", False),
            message=case.get("message"),
            compare=Comparison(case_input.get("compare", "exact")),
            declared=case_input["declared"],
        )

    @staticmethod
    def get_runner(trees: CodeTrees) -> VectorRunner:
        """Get a runner that knows a fixture by its name without the suffix."""
        return VectorRunner(trees, lambda throwable: [type(throwable).__name__.removesuffix("Fixture")])

    @staticmethod
    def get_throwable(name: str, message: str = "") -> Exception:
        """Get the throwable of a shared name."""
        match name:
            case "SampleFirstException":
                return SampleFirstExceptionFixture(message)
            case "SampleSecondException":
                return SampleSecondExceptionFixture(message)
            case _:
                raise ValueError(f"Unknown throwable `{name}`")
