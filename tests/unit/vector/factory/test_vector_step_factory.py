#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import pytest

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.data.vector_step import VectorStep
from valkyrja.forseti.vector.factory.vector_step_factory import VectorStepFactory


def test_each_key_of_a_step() -> None:
    steps = [{"call": "a", "args": [1, None], "on": "child", "catches": True}]

    assert VectorStepFactory.from_input(steps, "parent") == [VectorStep("a", [1, None], "child", True)]


@pytest.mark.parametrize("on", ["parent", None])
def test_the_default_of_each_key(on: str | None) -> None:
    assert VectorStepFactory.from_input([{"call": "a"}], on) == [VectorStep("a", [], on, False)]


@pytest.mark.parametrize(
    ("steps", "message"),
    [
        pytest.param([{"call": "a"}, {"args": []}], "Step 1 has no `call`", id="a-step-with-no-call"),
        pytest.param([{"call": "a", "argument": 1}], "Step 0 holds the unknown key `argument`", id="an-unknown-key"),
        pytest.param(["a"], 'The test reads a map, and the vector holds "a"', id="a-step-that-is-no-map"),
        pytest.param([{"call": "a", "args": "b"}], 'The test reads a list, and the vector holds "b"', id="other-args"),
        pytest.param(
            [{"call": "a", "catches": 1}], "The test reads a boolean, and the vector holds 1", id="another-catches"
        ),
        pytest.param(None, "The test reads a list, and the vector holds null", id="an-input-that-holds-no-list"),
    ],
)
def test_an_input_that_is_not_valid(steps: object, message: str) -> None:
    with pytest.raises(VectorDefectException) as raised:
        VectorStepFactory.from_input(steps, None)

    assert str(raised.value) == message
