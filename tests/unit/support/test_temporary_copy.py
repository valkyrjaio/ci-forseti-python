#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

import valkyrja.forseti
from valkyrja.forseti.support.temporary_copy import TemporaryCopy
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException

SOURCE = Path(__file__)


def test_each_copy_has_a_directory_of_its_own(tmp_path: Path) -> None:
    first = TemporaryCopy.create(SOURCE, tmp_path)
    second = TemporaryCopy.create(SOURCE, tmp_path)

    assert first.read_bytes() == SOURCE.read_bytes()
    assert second.read_bytes() == SOURCE.read_bytes()
    assert first.name == SOURCE.name
    assert first.parent != second.parent
    assert first.parent.parent == tmp_path
    assert first.parent.stat().st_mode & 0o777 == 0o700


def test_remove_takes_the_directory_and_the_files_beside_the_copy(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "kept").touch()

    copy = TemporaryCopy.create(SOURCE, tmp_path)

    (copy.parent / ".beside").touch()
    (copy.parent / "nested").mkdir()
    (copy.parent / "nested" / "file").touch()
    (copy.parent / "link").symlink_to(outside)

    TemporaryCopy.remove(copy)

    assert not copy.parent.exists()
    assert (outside / "kept").exists()


def test_the_process_removes_its_copies_when_it_ends(tmp_path: Path) -> None:
    code = (
        "import sys; from pathlib import Path; "
        "from valkyrja.forseti.support.temporary_copy import TemporaryCopy; "
        "[print(TemporaryCopy.create(Path(sys.argv[1]), Path(sys.argv[2]))) for _ in range(2)]"
    )
    source_root = str(Path(valkyrja.forseti.__path__[0]).parents[1])

    result = subprocess.run(
        [sys.executable, "-c", code, str(SOURCE), str(tmp_path)],
        env={**os.environ, "PYTHONPATH": source_root},
        capture_output=True,
        check=True,
        text=True,
    )
    copies = [Path(line) for line in result.stdout.splitlines()]

    assert len(copies) == 2
    assert all(copy.parent.name.startswith("valkyrja-vector-") for copy in copies)
    assert list(tmp_path.iterdir()) == []


def test_remove_takes_a_directory_with_no_permissions(tmp_path: Path) -> None:
    copy = TemporaryCopy.create(SOURCE, tmp_path)

    (copy.parent / "locked").mkdir()
    (copy.parent / "locked" / "file").touch()
    (copy.parent / "locked").chmod(0)
    copy.parent.chmod(0)

    TemporaryCopy.remove(copy)

    assert list(tmp_path.iterdir()) == []


def test_another_process_keeps_the_copy(tmp_path: Path) -> None:
    copy = TemporaryCopy.create(SOURCE, tmp_path)

    TemporaryCopy.remove_at_exit(copy, os.getpid() + 1)

    assert copy.exists()

    TemporaryCopy.remove_at_exit(copy, os.getpid())

    assert not copy.parent.exists()


def test_remove_accepts_a_copy_that_a_test_removed(tmp_path: Path) -> None:
    copy = TemporaryCopy.create(SOURCE, tmp_path)
    copy.unlink()

    TemporaryCopy.remove(copy)
    TemporaryCopy.remove(copy)

    assert not copy.parent.exists()


def test_a_parent_that_does_not_exist() -> None:
    with pytest.raises(VectorDefectException) as raised:
        TemporaryCopy.create(SOURCE, Path("/absent"))

    assert str(raised.value) == "Cannot create a directory in `/absent`"


def test_a_source_that_is_not_a_file(tmp_path: Path) -> None:
    with pytest.raises(VectorDefectException, match="Cannot copy `"):
        TemporaryCopy.create(Path(tempfile.gettempdir()), tmp_path)


def test_remove_never_fails(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def fail(path: Path) -> None:
        raise OSError(str(path))

    copy = TemporaryCopy.create(SOURCE, tmp_path)

    with monkeypatch.context() as context:
        context.setattr(Path, "unlink", fail)
        context.setattr(Path, "rmdir", fail)

        TemporaryCopy.remove(copy)

    assert copy.exists()
