#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.enum.comparison import Comparison


def test_with_input_gives_a_copy() -> None:
    case = VectorCase("a", "sample", 1, 2, None, False, None, Comparison.EXACT, True)
    copy = case.with_input([3])

    assert case.input == 1
    assert copy == VectorCase("a", "sample", [3], 2, None, False, None, Comparison.EXACT, True)
