#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
from collections.abc import Mapping

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.throwable.exception.vector_failure_exception import VectorFailureException


class VectorParity:
    def __init__(self, checkout: Checkout, manifest: Manifest, environment: Mapping[str, str] | None = None) -> None:
        self._checkout = checkout
        self._manifest = manifest
        self._environment = environment

    def pinned_revision(self) -> Outcome:
        """Check that the checkout is at the revision that the manifest pins, with no local change."""
        try:
            return self._compare_pinned_revision(self._manifest.get_pinned_revision(), self._checkout.get_revision())
        except VectorDefectException as exception:
            return Outcome(OutcomeStatus.DEFECT, str(exception))
        except VectorFailureException as exception:
            return Outcome(OutcomeStatus.FAILURE, str(exception))

    def _compare_pinned_revision(self, pinned: str, revision: str | None) -> Outcome:
        if revision is None:
            return Outcome(
                OutcomeStatus.FAILURE if self._is_continuous_integration() else OutcomeStatus.SKIP,
                "The Forseti checkout is not a git checkout of its own, so its revision is unknown",
            )

        if revision != pinned:
            return Outcome(
                OutcomeStatus.FAILURE, f"The Forseti checkout is at {revision}, and parity.json pins {pinned}"
            )

        changes = self._checkout.get_changes()

        if changes:
            return Outcome(OutcomeStatus.FAILURE, f"The Forseti checkout has local changes: {', '.join(changes)}")

        return Outcome(OutcomeStatus.PASS)

    def _is_continuous_integration(self) -> bool:
        return (os.environ if self._environment is None else self._environment).get("CI", "") != ""
