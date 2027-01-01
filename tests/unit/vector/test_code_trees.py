#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from tests.fixtures.source.sample_error_fixture import SampleErrorFixture
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.code_trees import CodeTrees

TESTS = Path(__file__).parent
SOURCE = TESTS.parents[1] / "fixtures" / "source"
HARNESS = TESTS.parents[2] / "src"


@pytest.mark.parametrize(
    ("source", "tests", "raised"),
    [
        pytest.param(SOURCE, [TESTS], False, id="the-source-tree"),
        pytest.param(SOURCE, [], False, id="no-test-tree"),
        pytest.param(TESTS, [HARNESS, SOURCE], True, id="the-second-test-tree"),
        pytest.param(SOURCE, [SOURCE], True, id="both-trees"),
        pytest.param(HARNESS, [], None, id="no-tree"),
    ],
)
def test_the_innermost_frame_in_a_tree_decides(source: Path, tests: list[Path], raised: bool | None) -> None:
    assert CodeTrees(source, tests).is_raised_by_tests(get_source_error()) is raised


def test_an_error_of_the_standard_library_belongs_to_its_caller() -> None:
    with pytest.raises(ValueError) as error:
        Path("a").relative_to("b")

    assert CodeTrees(SOURCE, [TESTS]).is_raised_by_tests(error.value) is True


def test_an_error_that_a_library_catches_belongs_to_the_caller_of_the_library() -> None:
    library: dict[str, Callable[[], BaseException]] = {}
    exec(
        compile("def catch():\n try:\n  1 / 0\n except Exception as error:\n  return error", "/lib.py", "exec"), library
    )

    error = library["catch"]()

    assert CodeTrees(SOURCE, [TESTS]).is_raised_by_tests(error) is True


def test_an_error_that_nothing_raised_belongs_to_no_tree() -> None:
    assert CodeTrees(SOURCE, [TESTS]).is_raised_by_tests(RuntimeError()) is None


def test_a_frozen_module_is_in_no_tree(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(SOURCE)

    with pytest.raises(KeyError) as raised:
        os.environ["ABSENT_VARIABLE"]

    assert CodeTrees(SOURCE, [TESTS]).is_raised_by_tests(raised.value) is True


def test_a_directory_that_does_not_exist_is_a_defect() -> None:
    with pytest.raises(VectorDefectException) as raised:
        CodeTrees(SOURCE, [TESTS / "absent"])

    assert str(raised.value) == f"Cannot read `{TESTS / 'absent'}`: it is not a readable directory"


def test_a_directory_whose_name_starts_the_same_is_another_tree(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "ab").mkdir()

    error = get_error_of_file(tmp_path / "ab" / "one.py")

    assert CodeTrees(tmp_path / "a", []).is_raised_by_tests(error) is None
    assert CodeTrees(tmp_path / "ab", []).is_raised_by_tests(error) is False


def test_a_frame_of_the_harness_belongs_to_no_tree() -> None:
    error = get_error_of_file(HARNESS / "valkyrja" / "forseti" / "vector" / "vector_loader.py")

    assert CodeTrees(HARNESS, [HARNESS]).is_raised_by_tests(error) is None


def test_a_tree_can_be_a_symbolic_link(tmp_path: Path) -> None:
    link = tmp_path / "source"
    link.symlink_to(SOURCE, target_is_directory=True)

    assert CodeTrees(link, []).is_raised_by_tests(get_source_error()) is False


def get_source_error() -> BaseException:
    with pytest.raises(RuntimeError) as raised:
        SampleErrorFixture.throw()

    return raised.value


def get_error_of_file(file: Path) -> BaseException:
    """Get an error that code with the name of a file raised."""
    with pytest.raises(ZeroDivisionError) as raised:
        exec(compile("1 / 0", str(file), "exec"))

    return raised.value
