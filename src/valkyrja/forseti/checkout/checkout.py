#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
import shutil
import subprocess  # git is the only way to read the revision and the changes.  # nosec B404
from collections.abc import Mapping
from pathlib import Path
from typing import Final, Self

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.throwable.exception.vector_failure_exception import VectorFailureException


class Checkout:
    PATH_VARIABLE: Final[str] = "VALKYRJA_VECTORS_PATH"

    def __init__(self, path: Path, environment: Mapping[str, str] | None = None) -> None:
        self._path = path
        self._environment = environment

    @classmethod
    def from_environment(cls, environment: Mapping[str, str] | None = None) -> Self:
        """Create a checkout from the path that an environment holds, or that the one of the process holds."""
        path = (os.environ if environment is None else environment).get(cls.PATH_VARIABLE, "")

        if path == "" or not Path(path, "component").is_dir():
            raise VectorDefectException(
                f"Set {cls.PATH_VARIABLE} to the absolute path of a checkout of Forseti at the pinned revision"
            )

        return cls(Path(path), environment)

    def get_path(self) -> Path:
        """Get the path of the checkout."""
        return self._path

    def get_revision(self) -> str | None:
        """Get the revision of the checkout, or None when the path is not a git checkout of its own."""
        message = "Git cannot read the revision of the Forseti checkout"

        top_level = self._run_git(["rev-parse", "--show-toplevel"], message)

        # Git also answers inside a directory of another repository, and it then names that repository.
        if top_level.returncode != 0 or not self._is_path(top_level.stdout):
            return None

        revision = self._run_git(["rev-parse", "--verify", "HEAD"], message)

        if revision.returncode != 0:
            raise VectorFailureException(message)

        return revision.stdout.decode().rstrip("\n")

    def get_changes(self) -> list[str]:
        """Get the path of each local change in the checkout, in order."""
        message = "Git cannot read the changes of the Forseti checkout"

        status = self._run_git(
            ["--no-optional-locks", "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all"], message
        )

        if status.returncode != 0:
            raise VectorFailureException(message)

        # Each entry ends with a NUL, and it holds two letters and a space before the path.
        return sorted(os.fsdecode(entry[3:]) for entry in status.stdout.split(b"\0")[:-1])

    def _is_path(self, output: bytes) -> bool:
        # Two spellings can name one directory, such as on a disk that ignores the case of a letter.
        return self._path.samefile(os.fsdecode(output.removesuffix(b"\n")))

    def _run_git(self, arguments: list[str], message: str) -> subprocess.CompletedProcess[bytes]:
        environment = os.environ if self._environment is None else self._environment
        git = shutil.which("git", path=environment.get("PATH"))

        if git is None:
            raise VectorFailureException(message)

        try:
            return subprocess.run(  # No shell runs, and the caller fixes each argument but the path.  # nosec B603
                [git, "-C", str(self._path), *arguments],
                check=False,
                # A git hook exports GIT_DIR, and git then reads the repository of the hook.
                env={name: value for name, value in environment.items() if not name.startswith("GIT_")},
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
        except OSError as error:
            raise VectorFailureException(message) from error
