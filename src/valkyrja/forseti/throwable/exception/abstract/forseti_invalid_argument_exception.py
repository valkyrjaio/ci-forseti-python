#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from abc import ABC

from valkyrja.forseti.throwable.contract.forseti_throwable import ForsetiThrowable


class ForsetiInvalidArgumentException(ValueError, ForsetiThrowable, ABC):
    pass
