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
from tests.fixtures.json_file_fixture import JsonFileFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.vector.vector_parity import VectorParity


def test_a_broken_manifest_is_a_defect_for_a_plain_copy_too(tmp_path: Path) -> None:
    manifest = Manifest(HarnessVectorFixture.get_path("manifests/no-pin.json"))

    assert VectorParity(Checkout(tmp_path), manifest, {}).pinned_revision() == Outcome(
        OutcomeStatus.DEFECT, "parity.json is not valid: `vectors` must be a full commit SHA"
    )


def test_an_undeclared_component_with_every_consumer_is_a_gap_with_no_list() -> None:
    consumed = ["sample.disk.write", "sample.greeter.describe", "sample.greeter.greet", "sample.greeter.read"]

    assert create_parity("undeclared").consumers("sample", consumed) == Outcome(
        OutcomeStatus.GAP, "Gap: parity.json does not declare the component `sample`."
    )


def test_an_undeclared_component_with_no_vectors_is_a_defect() -> None:
    outcome = create_parity("undeclared").consumers("absent", [])

    assert outcome.status is OutcomeStatus.DEFECT
    assert outcome.message.endswith("/component/absent/vectors`: it is not a readable directory")


def test_an_adapter_of_a_component_with_no_vectors_is_unknown(tmp_path: Path) -> None:
    data = {"vectors": "a" * 40, "components": [], "adapters": {"sample": ["disk"], "absent": ["b", "a"]}}
    manifest = Manifest(JsonFileFixture.write(tmp_path / "parity.json", data))
    checkout = Checkout(HarnessVectorFixture.get_path("checkouts/valid"))

    assert VectorParity(checkout, manifest).known_adapters() == Outcome(
        OutcomeStatus.FAILURE, "No vectors exist for the adapters: absent.a, absent.b"
    )


def test_the_process_says_whether_the_check_runs_in_ci(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    parity = VectorParity(Checkout(tmp_path), Manifest(HarnessVectorFixture.get_path("manifests/declared.json")))

    monkeypatch.setenv("CI", "1")
    assert parity.pinned_revision().status is OutcomeStatus.FAILURE

    monkeypatch.delenv("CI")
    assert parity.pinned_revision().status is OutcomeStatus.SKIP


def create_parity(manifest: str) -> VectorParity:
    return VectorParity(
        Checkout(HarnessVectorFixture.get_path("checkouts/valid")),
        Manifest(HarnessVectorFixture.get_path(f"manifests/{manifest}.json")),
    )
