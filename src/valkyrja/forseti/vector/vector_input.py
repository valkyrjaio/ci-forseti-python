#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import builtins
from collections.abc import Callable, Mapping

from valkyrja.forseti.support.value_text import ValueText
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


class VectorInput:
    @classmethod
    def map(cls, value: object) -> dict[str, object]:
        """Read a map."""
        if value == []:
            return {}

        if not isinstance(value, dict):
            raise cls._get_defect("a map", value)

        return value

    # The name of this method hides the builtin in the annotations of the class.
    @classmethod
    def list(cls, value: object) -> builtins.list[object]:
        """Read a list."""
        if value == {}:
            return []

        if not isinstance(value, builtins.list):
            raise cls._get_defect("a list", value)

        return value

    @classmethod
    def string(cls, value: object) -> str:
        """Read a string."""
        if not isinstance(value, str):
            raise cls._get_defect("a string", value)

        return value

    @classmethod
    def integer(cls, value: object) -> int:
        """Read a whole number."""
        if isinstance(value, float) and value.is_integer():
            return int(value)

        # A boolean is an integer in Python.
        if not isinstance(value, int) or isinstance(value, bool):
            raise cls._get_defect("an integer", value)

        return value

    @classmethod
    def number(cls, value: object) -> int | float:
        """Read a number."""
        if not isinstance(value, int | float) or isinstance(value, bool):
            raise cls._get_defect("a number", value)

        return value

    @classmethod
    def boolean(cls, value: object) -> bool:
        """Read a boolean."""
        if not isinstance(value, bool):
            raise cls._get_defect("a boolean", value)

        return value

    @classmethod
    def name[T](cls, value: object, names: Mapping[str, T]) -> T:
        """Read a name, and get the value that the test maps to it."""
        name = cls.string(value)

        if name not in names:
            raise VectorDefectException(f"The test maps nothing to the name `{name}`")

        return names[name]

    @classmethod
    def optional[T](cls, value: object, read: Callable[[object], T]) -> T | None:
        """Read a value that can be null."""
        return None if value is None else read(value)

    @classmethod
    def _get_defect(cls, kind: str, value: object) -> VectorDefectException:
        return VectorDefectException(f"The test reads {kind}, and the vector holds {ValueText.from_value(value)}")
