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
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException

CASES = HarnessVectorFixture.provide("from-environment")


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any]) -> None:
    path = str(HarnessVectorFixture.get_path(case_input["path"])) if case_input["path"] else case_input["path"]
    environment = {} if path is None else {"VALKYRJA_VECTORS_PATH": path}

    if expect["status"] == "pass":
        assert str(Checkout.from_environment(environment).get_path()) == path

        return

    assert expect["status"] == "defect"

    with pytest.raises(VectorDefectException) as raised:
        Checkout.from_environment(environment)

    for text in expect["messageContains"]:
        assert text in str(raised.value)
