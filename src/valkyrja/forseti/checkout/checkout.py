#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final, Self

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


class Checkout:
    PATH_VARIABLE: Final[str] = "VALKYRJA_VECTORS_PATH"

    def __init__(self, path: Path) -> None:
        self._path = path

    @classmethod
    def from_environment(cls, environment: Mapping[str, str] | None = None) -> Self:
        """Create a checkout from the path that an environment holds, or that the one of the process holds."""
        path = (os.environ if environment is None else environment).get(cls.PATH_VARIABLE, "")

        if path == "" or not Path(path, "component").is_dir():
            raise VectorDefectException(
                f"Set {cls.PATH_VARIABLE} to the absolute path of a checkout of Forseti at the pinned revision"
            )

        return cls(Path(path))

    def get_path(self) -> Path:
        """Get the path of the checkout."""
        return self._path
