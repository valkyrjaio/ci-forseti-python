#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
import shutil
import subprocess
from pathlib import Path

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture


class GitRepositoryFixture:
    """A git repository with a copy of a valid checkout that a test changes."""

    def __init__(self, directory: Path, copy: str = ".") -> None:
        self.directory = directory
        self.root = directory / "repository"

        shutil.copytree(HarnessVectorFixture.get_path("checkouts/valid"), self.root / copy)

    def initialize(self) -> None:
        """Make the directory a repository with no commit."""
        self._git("init", "--quiet")

    def stage(self) -> None:
        """Stage every change."""
        self._git("add", "--all")

    def commit(self, message: str = "Add the vectors") -> str:
        """Commit every file, and get the revision."""
        identity = ("-c", "user.name=Forseti", "-c", "user.email=forseti@example.com")

        self.stage()
        self._git(*identity, "commit", "--quiet", "--allow-empty", "-m", message)

        return self._git("rev-parse", "HEAD")

    def get_environment(self) -> dict[str, str]:
        """Get an environment with which git reads no configuration of the user."""
        return {"PATH": os.environ["PATH"], "HOME": str(self.directory)}

    def _git(self, *arguments: str) -> str:
        # No hook and no configuration of the user reaches the repository.
        environment = {"PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1"}
        command = ["git", "-C", str(self.root), *arguments]

        return subprocess.run(command, capture_output=True, check=True, env=environment, text=True).stdout.strip()
