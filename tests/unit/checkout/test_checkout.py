#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path

import pytest

from tests.fixtures.git_repository_fixture import GitRepositoryFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.throwable.exception.vector_failure_exception import VectorFailureException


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


def test_from_environment_gives_the_environment_to_git(tmp_path: Path) -> None:
    repository = GitRepositoryFixture(tmp_path)
    repository.initialize()
    revision = repository.commit()
    environment = {"VALKYRJA_VECTORS_PATH": str(repository.root), **repository.get_environment()}

    assert Checkout.from_environment(environment).get_revision() == revision

    # Git reads its configuration from the home directory, and a broken one stops it.
    (tmp_path / ".gitconfig").write_text("[")

    assert Checkout.from_environment(environment).get_revision() is None


def test_changes_are_in_order_and_hold_the_whole_path(tmp_path: Path) -> None:
    repository = GitRepositoryFixture(tmp_path)
    repository.initialize()
    repository.commit()
    vectors = repository.root / "component/sample/vectors"

    (vectors / "greeter.greet.json").unlink()
    (vectors / "greeter.read.json").rename(repository.root / "component/\u00e9 b.json")
    repository.stage()
    (repository.root / "A.md").touch()

    assert Checkout(repository.root, repository.get_environment()).get_changes() == [
        "A.md",
        "component/sample/vectors/greeter.greet.json",
        "component/sample/vectors/greeter.read.json",
        "component/\u00e9 b.json",
    ]


def test_a_missing_git_is_a_failure(tmp_path: Path) -> None:
    with pytest.raises(VectorFailureException) as raised:
        Checkout(tmp_path, {"PATH": "/nonexistent"}).get_revision()

    assert str(raised.value) == "Git cannot read the revision of the Forseti checkout"


def test_a_git_that_does_not_start_is_a_failure(tmp_path: Path) -> None:
    git = tmp_path / "git"
    git.write_text("#!/nonexistent")
    git.chmod(0o700)

    with pytest.raises(VectorFailureException) as raised:
        Checkout(tmp_path, {"PATH": str(tmp_path)}).get_revision()

    assert str(raised.value) == "Git cannot read the revision of the Forseti checkout"
