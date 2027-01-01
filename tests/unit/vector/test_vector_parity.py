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


def test_the_process_says_whether_the_check_runs_in_ci(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    parity = VectorParity(Checkout(tmp_path), Manifest(HarnessVectorFixture.get_path("manifests/declared.json")))

    monkeypatch.setenv("CI", "true")
    assert parity.pinned_revision().status is OutcomeStatus.FAILURE

    monkeypatch.delenv("CI")
    assert parity.pinned_revision().status is OutcomeStatus.SKIP
