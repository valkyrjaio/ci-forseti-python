#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import atexit
import os
import shutil
import tempfile
from contextlib import suppress
from pathlib import Path

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


class TemporaryCopy:
    @classmethod
    def create(cls, source: Path, parent: Path) -> Path:
        """Copy a file to a new directory of its own, and remove the copy when the process ends."""
        try:
            directory = Path(tempfile.mkdtemp(prefix="valkyrja-vector-", dir=parent))
        except OSError as error:
            raise VectorDefectException(f"Cannot create a directory in `{parent}`") from error

        target = directory / source.name

        atexit.register(cls.remove_at_exit, target, os.getpid())

        try:
            shutil.copyfile(source, target)
        except OSError as error:
            raise VectorDefectException(f"Cannot copy `{source}` to `{target}`") from error

        return target

    @classmethod
    def remove_at_exit(cls, path: Path, process: int) -> None:
        """Remove a copy at the end of the process that made it."""
        # A forked child inherits the exit functions of its parent, and the parent still uses the copy.
        if process == os.getpid():
            cls.remove(path)

    @classmethod
    def remove(cls, path: Path) -> None:
        """Remove a copy, its directory, and everything in that directory."""
        cls._remove_directory(path.parent)

    @classmethod
    def _remove_directory(cls, directory: Path) -> None:
        try:
            # A test can take the permissions of a directory away, and an exit function must not fail.
            directory.chmod(0o700)
            entries = list(directory.iterdir())
        except OSError:
            return

        for entry in entries:
            if entry.is_dir() and not entry.is_symlink():
                cls._remove_directory(entry)
            else:
                with suppress(OSError):
                    entry.unlink()

        with suppress(OSError):
            directory.rmdir()
