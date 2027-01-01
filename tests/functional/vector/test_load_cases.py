#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path
from typing import Any

import pytest

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.vector_loader import VectorLoader

CASES = HarnessVectorFixture.provide("load-cases")


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any]) -> None:
    checkout = HarnessVectorFixture.get_path(f"checkouts/{case_input['checkout']}")
    manifest = HarnessVectorFixture.get_path(f"manifests/{case_input['manifest']}.json")
    loader = VectorLoader(Checkout(checkout), Manifest(manifest))

    if expect["status"] == "pass":
        copies: list[str] = []

        # The projection leaves the keys of a case in place, so a missing key and a null value differ.
        actual = [project(case, checkout, copies) for case in loader.get_cases(case_input["operation"])]

        assert actual == expect["cases"]
        assert len(set(copies)) == len(copies)

        return

    assert expect["status"] == "defect"

    with pytest.raises(VectorDefectException) as raised:
        loader.get_cases(case_input["operation"])

    for text in expect["messageContains"]:
        assert text in str(raised.value)


def project(case: VectorCase, checkout: Path, copies: list[str]) -> dict[str, object]:
    outcome: dict[str, object] = {}

    if case.fails:
        outcome["fails"] = True
    elif case.throws is None:
        outcome["expect"] = case.expect
    else:
        outcome["throws"] = case.throws

    if case.message is not None:
        outcome["message"] = case.message

    return {
        "id": case.case_id,
        "component": case.component,
        "input": name_copies(case.input, checkout / "component" / case.component / "fixtures", copies),
        **outcome,
        "compare": case.compare.value,
        "declared": case.declared,
    }


def name_copies(value: object, fixtures: Path, copies: list[str]) -> object:
    """Replace the path of each copy with the fixture that it copies, after a check of the copy."""
    if isinstance(value, dict):
        return {key: name_copies(item, fixtures, copies) for key, item in value.items()}

    if isinstance(value, list):
        return [name_copies(item, fixtures, copies) for item in value]

    if not isinstance(value, str) or "valkyrja-vector-" not in value:
        return value

    copy = Path(value)
    [source] = [path for path in fixtures.rglob(copy.name) if path.is_file()]

    assert copy.read_bytes() == source.read_bytes()
    assert copy != source

    copies.append(value)

    return {"copyOf": str(source.relative_to(fixtures))}
