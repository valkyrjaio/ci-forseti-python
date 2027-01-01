#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from dataclasses import dataclass

from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus


@dataclass(frozen=True)
class Outcome:
    status: OutcomeStatus
    # The reason for any other status than a pass.
    message: str = ""
