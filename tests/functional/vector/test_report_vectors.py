#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path

import pytest

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from tests.fixtures.sample_fixture import SampleFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.vector_input import VectorInput
from valkyrja.forseti.vector.vector_loader import VectorLoader
from valkyrja.forseti.vector.vector_reporter import VectorReporter

# A skip that escapes from a test only skips the test, so each test catches both.
REPORTS = (pytest.fail.Exception, pytest.skip.Exception)

REPORTER = VectorReporter(
    VectorLoader(
        Checkout(HarnessVectorFixture.get_path("checkouts/valid")),
        Manifest(HarnessVectorFixture.get_path("manifests/declared.json")),
    ),
    SampleFixture.get_runner(CodeTrees(Path(__file__).parents[2] / "fixtures" / "source", [Path(__file__).parent])),
)


def greet(value: object) -> str | None:
    match VectorInput.string(value):
        case "":
            return None
        case " ":
            raise SampleFixture.get_throwable("SampleFirstException", "The name is unknown.")
        case "nobody" | "refused":
            raise SampleFixture.get_throwable("SampleFirstException")
        case name:
            return f"Hello, {name}"


@REPORTER.provide_vectors("sample.greeter.greet")
def test_vector(case: VectorCase) -> None:
    REPORTER.assert_vector(case, greet)


def test_a_wrong_result_fails_the_test() -> None:
    mark = REPORTER.provide_vectors("sample.greeter.greet")

    with pytest.raises(REPORTS) as raised:
        REPORTER.assert_vector(mark.args[1][0].values[0], lambda _: 1)

    assert raised.type is pytest.fail.Exception
    assert str(raised.value).endswith("Actual: 1")


@pytest.mark.parametrize(
    ("status", "report"),
    [
        pytest.param(OutcomeStatus.FAILURE, pytest.fail.Exception, id="a-failure"),
        pytest.param(OutcomeStatus.DEFECT, pytest.fail.Exception, id="a-defect"),
        pytest.param(OutcomeStatus.GAP, pytest.skip.Exception, id="a-gap"),
        pytest.param(OutcomeStatus.SKIP, pytest.skip.Exception, id="a-skip"),
    ],
)
def test_the_report_of_an_outcome_that_is_no_pass(status: OutcomeStatus, report: type[BaseException]) -> None:
    with pytest.raises(REPORTS) as raised:
        VectorReporter.assert_outcome(Outcome(status, "The reason"))

    assert raised.type is report
    assert str(raised.value) == "The reason"


def test_each_row_has_the_id_of_its_case() -> None:
    mark = REPORTER.provide_vectors("sample.greeter.greet")
    ids = [row.id for row in mark.args[1]]

    assert mark.args[0] == "case"
    assert len(ids) > 1
    assert ids == [row.values[0].case_id for row in mark.args[1]]
