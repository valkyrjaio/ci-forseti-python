#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from dataclasses import dataclass


@dataclass(frozen=True)
class VectorStep:
    call: str
    args: list[object]
    # The name of the object that the step runs on.
    on: str | None
    # Whether the result of the step is the name of the throwable.
    catches: bool
