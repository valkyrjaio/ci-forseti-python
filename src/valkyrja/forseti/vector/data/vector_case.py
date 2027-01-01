#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from dataclasses import dataclass, replace
from typing import Self

from valkyrja.forseti.vector.enum.comparison import Comparison


@dataclass(frozen=True)
class VectorCase:
    case_id: str
    component: str
    input: object
    # The case states a result only when `throws` is None and `fails` is False.
    expect: object
    throws: str | None
    fails: bool
    message: str | None
    compare: Comparison
    # Whether the manifest declares the component.
    declared: bool

    def with_input(self, value: object) -> Self:
        """Create a copy with another input."""
        return replace(self, input=value)
