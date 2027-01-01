#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import json
from pathlib import Path
from typing import NoReturn

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


class JsonFile:
    @classmethod
    def read_map(cls, path: Path) -> dict[str, object]:
        """Read a file that holds one JSON map."""
        try:
            content = path.read_bytes()
        except OSError as error:
            raise VectorDefectException(f"Cannot read `{path}`: it is not a readable file") from error

        try:
            data: object = json.loads(content.decode(), parse_constant=cls._reject_constant)
        except ValueError as error:
            raise VectorDefectException(f"Cannot read `{path}`: it is not valid JSON") from error

        if not isinstance(data, dict):
            raise VectorDefectException(f"Cannot read `{path}`: it holds no map")

        return data

    @classmethod
    def _reject_constant(cls, name: str) -> NoReturn:
        # The json module accepts NaN and Infinity, and JSON has neither.
        raise ValueError(name)
