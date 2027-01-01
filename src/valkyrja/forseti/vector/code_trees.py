#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import traceback
from collections.abc import Iterable, Iterator
from pathlib import Path

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


class CodeTrees:
    def __init__(self, source: Path, tests: Iterable[Path]) -> None:
        self._source = [self._get_directory(source)]
        self._tests = [self._get_directory(directory) for directory in tests]
        self._harness = [Path(__file__).resolve().parent.parent]

    def get_raised_by_tests(self, error: BaseException) -> bool | None:
        """Check whether the tests raised an error, or get None when no frame is in a tree."""
        for file in self._get_files(error):
            if self._is_in(file, self._harness):
                continue

            if self._is_in(file, self._tests):
                return True

            if self._is_in(file, self._source):
                return False

        return None

    def _get_files(self, error: BaseException) -> Iterator[Path]:
        """Get the file of each frame of the stack, from the frame that raised the error outward."""
        if error.__traceback__ is None:
            return

        # A traceback ends at the frame that caught the error, so the callers of that frame follow.
        frames = [frame for frame, _ in traceback.walk_tb(error.__traceback__)]
        callers = [frame for frame, _ in traceback.walk_stack(frames[0].f_back)] if frames[0].f_back else []

        for frame in [*reversed(frames), *callers]:
            # A frozen module of Python has a name such as `<frozen os>`, which is no file.
            if not frame.f_code.co_filename.startswith("<"):
                yield Path(frame.f_code.co_filename).resolve()

    def _get_directory(self, directory: Path) -> Path:
        # A wrong directory could turn a defect of the test into a result of the port.
        if not directory.is_dir():
            raise VectorDefectException(f"Cannot read `{directory}`: it is not a readable directory")

        return directory.resolve()

    def _is_in(self, file: Path, directories: list[Path]) -> bool:
        return any(file.is_relative_to(directory) for directory in directories)
