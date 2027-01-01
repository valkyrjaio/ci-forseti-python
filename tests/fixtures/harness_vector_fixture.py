#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import json
import os
from pathlib import Path
from typing import Any


class HarnessVectorFixture:
    """Reads the vectors of the harness itself, with no class of the harness."""

    @staticmethod
    def get_path(path: str) -> Path:
        """Get the path of a file or directory in `test-vector-harness/`."""
        checkout = os.environ.get("VALKYRJA_VECTORS_PATH", "")

        if checkout == "":
            raise RuntimeError(
                "Set VALKYRJA_VECTORS_PATH to a checkout of Forseti at the revision that parity.json pins"
            )

        return Path(checkout, "test-vector-harness", path)

    @staticmethod
    def provide(name: str) -> dict[str, tuple[dict[str, Any], dict[str, Any]]]:
        """Get the input and the expected result of each case of one vector file, by the case id."""
        file = json.loads(HarnessVectorFixture.get_path(f"vectors/{name}.json").read_bytes())

        return {case["id"]: (case["input"], case["expect"]) for case in file["cases"]}
