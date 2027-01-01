#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path

import pytest

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


def test_from_environment_reads_the_environment_of_the_process(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "component").mkdir()
    monkeypatch.setenv("VALKYRJA_VECTORS_PATH", str(tmp_path))

    assert Checkout.from_environment().get_path() == tmp_path


def test_an_empty_environment_is_not_the_one_of_the_process(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "component").mkdir()
    monkeypatch.setenv("VALKYRJA_VECTORS_PATH", str(tmp_path))

    with pytest.raises(VectorDefectException):
        Checkout.from_environment({})


def test_an_empty_path_is_not_the_working_directory(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "component").mkdir()
    monkeypatch.chdir(tmp_path)

    with pytest.raises(VectorDefectException):
        Checkout.from_environment({"VALKYRJA_VECTORS_PATH": ""})
