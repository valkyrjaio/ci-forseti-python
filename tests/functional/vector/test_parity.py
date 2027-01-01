#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from typing import Any

import pytest

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.vector.vector_parity import VectorParity

CASES = HarnessVectorFixture.provide("parity")


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any]) -> None:
    outcome = run(case_input)

    assert outcome.status.value == expect["status"], outcome.message

    for text in expect["messageContains"]:
        assert text in outcome.message


def run(case_input: dict[str, Any]) -> Outcome:
    parity = VectorParity(
        Checkout(HarnessVectorFixture.get_path(f"checkouts/{case_input['checkout']}")),
        Manifest(HarnessVectorFixture.get_path(f"manifests/{case_input['manifest']}.json")),
    )

    match case_input["check"]:
        case "known-components":
            return parity.known_components()
        case "known-adapters":
            return parity.known_adapters()
        case "consumers":
            return parity.consumers(case_input["component"], case_input["consumed"])
        case check:
            raise ValueError(f"Unknown check `{check}`")
