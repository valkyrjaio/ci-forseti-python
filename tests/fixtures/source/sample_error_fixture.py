#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from typing import NoReturn


class SampleErrorFixture:
    """The code of the sample component that raises a native error."""

    @staticmethod
    def throw() -> NoReturn:
        """Raise an error that the standard library declares."""
        raise RuntimeError("The source failed")
