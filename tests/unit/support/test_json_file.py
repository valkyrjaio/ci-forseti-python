#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
from pathlib import Path

import pytest

from valkyrja.forseti.support.json_file import JsonFile
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


@pytest.mark.parametrize(
    ("content", "data"),
    [
        pytest.param('\n {"a": {"b": [1, 2.0, "\u00e9"]}}', {"a": {"b": [1, 2.0, "\u00e9"]}}, id="a-map"),
        pytest.param("{}", {}, id="an-empty-map"),
    ],
)
def test_a_map(tmp_path: Path, content: str, data: object) -> None:
    path = tmp_path / "file.json"
    path.write_text(content, encoding="utf-8")

    assert JsonFile.read_map(path) == data


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        pytest.param(b"{", "it is not valid JSON", id="no-json"),
        pytest.param(b"", "it is not valid JSON", id="an-empty-file"),
        pytest.param(b'{"a": "\xff"}', "it is not valid JSON", id="no-utf-8"),
        pytest.param(b'{"a": NaN}', "it is not valid JSON", id="a-constant-that-json-does-not-have"),
        pytest.param(b"[1]", "it holds no map", id="a-list"),
        pytest.param(b"[]", "it holds no map", id="an-empty-list"),
        pytest.param(b'"{"', "it holds no map", id="a-string"),
        pytest.param(b"null", "it holds no map", id="null"),
    ],
)
def test_a_broken_content(tmp_path: Path, content: bytes, reason: str) -> None:
    path = tmp_path / "file.json"
    path.write_bytes(content)

    with pytest.raises(VectorDefectException) as raised:
        JsonFile.read_map(path)

    assert str(raised.value) == f"Cannot read `{path}`: {reason}"


def test_a_file_with_no_read_permission(tmp_path: Path) -> None:
    path = tmp_path / "file.json"
    path.write_text("{}")
    path.chmod(0)

    if os.access(path, os.R_OK):
        pytest.skip("The user reads each file, such as root.")

    with pytest.raises(VectorDefectException, match="it is not a readable file"):
        JsonFile.read_map(path)


def test_a_missing_file() -> None:
    with pytest.raises(VectorDefectException) as raised:
        JsonFile.read_map(Path("/absent.json"))

    assert str(raised.value) == "Cannot read `/absent.json`: it is not a readable file"
