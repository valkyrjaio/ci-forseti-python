#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from collections.abc import Callable

import pytest

from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.vector_loader import VectorLoader
from valkyrja.forseti.vector.vector_runner import VectorRunner


class VectorReporter:
    def __init__(self, loader: VectorLoader, runner: VectorRunner) -> None:
        self._loader = loader
        self._runner = runner

    def provide_vectors(self, operation: str) -> pytest.MarkDecorator:
        """Run a test once for each case of one operation, with the case in its argument `case`."""
        return pytest.mark.parametrize(
            "case", [pytest.param(case, id=case.case_id) for case in self._loader.get_cases(operation)]
        )

    def assert_vector(self, case: VectorCase, consumer: Callable[[object], object]) -> None:
        """Check one case against the code of the port, which the consumer calls with the input."""
        self.assert_outcome(self._runner.check(case, consumer))

    @staticmethod
    def assert_outcome(outcome: Outcome) -> None:
        """Report an outcome to pytest."""
        match outcome.status:
            case OutcomeStatus.PASS:
                return
            case OutcomeStatus.GAP | OutcomeStatus.SKIP:
                pytest.skip(outcome.message)
            case _:
                # A traceback would not show where the case went wrong, because the runner caught the throwable.
                pytest.fail(outcome.message, pytrace=False)
