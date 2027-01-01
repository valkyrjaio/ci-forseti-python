#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from dataclasses import dataclass

from valkyrja.forseti.vector.data.vector_case import VectorCase


@dataclass(frozen=True)
class VectorFile:
    # None for a file of every port.
    adapter: str | None
    # Each fixture reference in an input stays as the file gives it.
    cases: tuple[VectorCase, ...]
