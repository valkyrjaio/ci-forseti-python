#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import json
from pathlib import Path


class JsonFileFixture:
    """Writes the JSON files of a test."""

    @staticmethod
    def write(path: Path, value: object) -> Path:
        """Write a value as JSON, and get the path of the file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

        return path
