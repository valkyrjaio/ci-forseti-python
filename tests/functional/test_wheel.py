#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).parents[2]


def test_the_wheel_adds_to_the_shared_namespace(tmp_path: Path) -> None:
    subprocess.run(
        [sys.executable, "-m", "hatchling", "build", "-t", "wheel", "-d", str(tmp_path)],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    [wheel] = tmp_path.glob("*.whl")

    with ZipFile(wheel) as archive:
        names = archive.namelist()

    assert "valkyrja/forseti/__init__.py" in names
    assert "valkyrja/forseti/py.typed" in names
    # This file would hide every other package of the namespace.
    assert "valkyrja/__init__.py" not in names
