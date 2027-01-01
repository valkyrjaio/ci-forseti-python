#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from enum import Enum


class OutcomeStatus(Enum):
    PASS = "pass"  # The value is the name of an outcome.  # nosec B105
    FAILURE = "failure"
    GAP = "gap"
    DEFECT = "defect"
    SKIP = "skip"
