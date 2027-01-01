#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from tests.fixtures.source.sample_parent_exception_fixture import SampleParentExceptionFixture


class SampleSecondExceptionFixture(SampleParentExceptionFixture):
    """Another throwable that the sample component declares."""
