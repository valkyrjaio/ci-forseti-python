#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from valkyrja.forseti.throwable.contract.forseti_throwable import ForsetiThrowable
from valkyrja.forseti.throwable.exception.abstract.forseti_invalid_argument_exception import (
    ForsetiInvalidArgumentException,
)
from valkyrja.forseti.throwable.exception.abstract.forseti_runtime_exception import ForsetiRuntimeException
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


def test_each_base_extends_the_native_exception_and_the_contract() -> None:
    assert issubclass(ForsetiRuntimeException, RuntimeError)
    assert issubclass(ForsetiRuntimeException, ForsetiThrowable)
    assert issubclass(ForsetiInvalidArgumentException, ValueError)
    assert issubclass(ForsetiInvalidArgumentException, ForsetiThrowable)
    assert issubclass(VectorDefectException, ForsetiRuntimeException)
