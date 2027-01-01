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

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from tests.fixtures.provide_vector_parity_fixture import ProvideVectorParityFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.vector_parity import VectorParity


def create_parity(parity: type[VectorParity] = VectorParity) -> VectorParity:
    return parity(
        Checkout(HarnessVectorFixture.get_path("checkouts/valid")),
        Manifest(HarnessVectorFixture.get_path("manifests/declared.json")),
    )


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param("loader.get_cases('mail.send')", ["mail.send"], id="the-loader"),
        pytest.param("provide_vectors('mail.send')", ["mail.send"], id="the-reporter"),
        pytest.param("get_cases(\n    # The operation\n    'mail.send',\n)", ["mail.send"], id="a-line-of-its-own"),
        pytest.param("provide_vectors('mail.send', 1)", ["mail.send"], id="a-second-argument"),
        pytest.param("@parametrize(provide_vectors('mail.send'))\ndef a(): ...", ["mail.send"], id="a-decorator"),
        pytest.param("a(get_cases('mail.send'), get_cases('mail.log'))", ["mail.log", "mail.send"], id="several"),
        pytest.param("get_cases('mail.send'); get_cases('mail.send')", ["mail.send"], id="the-same-operation-twice"),
        pytest.param("# loader.get_cases('mail.send')", [], id="a-comment"),
        pytest.param("a = \"get_cases('mail.send')\"", [], id="a-string-that-holds-a-call"),
        pytest.param("loader.get_fixture('mail.send')", [], id="another-method"),
        pytest.param("loader.get_cases('mail.' + name)", [], id="a-joined-string"),
        pytest.param("loader.get_cases(OPERATION)", [], id="a-constant"),
        pytest.param("loader.get_cases(f'mail.{name}')", [], id="a-variable-in-the-string"),
        pytest.param("loader.get_cases(operation='mail.send')", [], id="a-named-argument"),
        pytest.param("loader.get_cases(1)", [], id="a-number"),
        pytest.param("loader.get_cases()", [], id="no-argument"),
        pytest.param("def get_cases(operation): ...", [], id="a-declaration"),
        pytest.param("a = [get_cases, 'mail.send']", [], id="a-name-that-is-no-call"),
    ],
)
def test_a_source_gives_each_literal_operation(tmp_path: Path, source: str, expected: list[str]) -> None:
    (tmp_path / "test_a.py").write_text(source)

    assert create_parity().get_consumed_operations(tmp_path) == expected


def test_each_python_file_of_the_tree_is_read_in_order_of_the_operations(tmp_path: Path) -> None:
    (tmp_path / "unit/mail").mkdir(parents=True)
    (tmp_path / "test_a.py").write_text("get_cases('mail.send-all')")
    (tmp_path / "unit/mail/test_b.py").write_text("get_cases('mail.send')")
    (tmp_path / "unit/notes.md").write_text("get_cases('mail.log')")

    assert create_parity().get_consumed_operations(tmp_path) == ["mail.send", "mail.send-all"]


def test_a_subclass_names_its_own_consumer_methods(tmp_path: Path) -> None:
    (tmp_path / "test_a.py").write_text("provide('mail.send'); get_cases('mail.log')")

    assert create_parity(ProvideVectorParityFixture).get_consumed_operations(tmp_path) == ["mail.send"]


def test_a_missing_tree_is_a_defect(tmp_path: Path) -> None:
    with pytest.raises(VectorDefectException) as raised:
        create_parity().get_consumed_operations(tmp_path / "absent")

    assert str(raised.value) == f"Cannot read `{tmp_path}/absent`: it is not a readable directory"


def test_a_file_can_declare_its_encoding(tmp_path: Path) -> None:
    (tmp_path / "test_a.py").write_bytes(b"# coding: latin-1\n# \xe9\nget_cases('mail.send')\n")

    assert create_parity().get_consumed_operations(tmp_path) == ["mail.send"]


@pytest.mark.parametrize("content", [b"get_cases(", b"# \xe9\n"], ids=["a-call-with-no-end", "no-utf-8"])
def test_a_file_that_is_not_python_is_a_defect(tmp_path: Path, content: bytes) -> None:
    (tmp_path / "test_a.py").write_bytes(content)

    with pytest.raises(VectorDefectException) as raised:
        create_parity().get_consumed_operations(tmp_path)

    assert str(raised.value) == f"Cannot read `{tmp_path}/test_a.py`: it is not valid Python"


def test_a_file_that_cannot_be_read_is_a_defect(tmp_path: Path) -> None:
    file = tmp_path / "test_a.py"
    file.touch()
    file.chmod(0)

    if os.access(file, os.R_OK):
        pytest.skip("This user can read each file, such as root.")

    with pytest.raises(VectorDefectException) as raised:
        create_parity().get_consumed_operations(tmp_path)

    assert str(raised.value) == f"Cannot read `{file}`: it is not a readable file"
