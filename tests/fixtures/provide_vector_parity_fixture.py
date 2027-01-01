#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from valkyrja.forseti.vector.vector_parity import VectorParity


class ProvideVectorParityFixture(VectorParity):
    """Names a consumer method of its own."""

    _CONSUMER_METHODS = ("provide",)
