#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path
from typing import Any

import pytest

from tests.fixtures.git_repository_fixture import GitRepositoryFixture
from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from tests.fixtures.json_file_fixture import JsonFileFixture
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.vector.vector_parity import VectorParity

CASES = HarnessVectorFixture.provide("pinned-revision")
NO_REVISION = "a" * 40


@pytest.mark.parametrize(("case_input", "expect"), CASES.values(), ids=CASES.keys())
def test_vector(case_input: dict[str, Any], expect: dict[str, Any], tmp_path: Path) -> None:
    checkout, pin = build(case_input["state"], tmp_path)
    manifest = JsonFileFixture.write(tmp_path / "parity.json", {"vectors": pin, "components": []})
    environment = {"CI": "true" if case_input["continuousIntegration"] else ""}

    outcome = VectorParity(checkout, Manifest(manifest), environment).pinned_revision()

    assert outcome.status.value == expect["status"], outcome.message

    for text in expect["messageContains"]:
        assert text in outcome.message


def build(state: str, directory: Path) -> tuple[Checkout, str]:
    """Build the repository of a state, and get its checkout and the revision to pin."""
    repository = GitRepositoryFixture(directory, "copy" if state == "inside-another-repository" else ".")
    environment = repository.get_environment()
    root = path = repository.root

    if state == "plain-copy":
        return Checkout(root, environment), NO_REVISION

    repository.initialize()

    if state == "no-commit":
        return Checkout(root, environment), NO_REVISION

    pin = repository.commit()

    match state:
        case "at-the-pin":
            pass
        case "at-another-revision":
            repository.commit("Add one more commit")
        case "changed-vector":
            JsonFileFixture.write(root / "component/sample/vectors/greeter.greet.json", {})
        case "new-vector":
            JsonFileFixture.write(root / "component/sample/vectors/greeter.leave.json", {})
        case "new-directory":
            JsonFileFixture.write(root / "component/added/vectors/greeter.greet.json", {})
        case "changed-elsewhere":
            (root / "NOTES.md").write_text("Notes")
        case "broken-index":
            (root / ".git/index").write_text("broken")
        case "inside-another-repository":
            path = root / "copy"
        case "git-variable-names-another-repository":
            other = GitRepositoryFixture(directory / "other")
            other.initialize()
            other.commit("Add the vectors to another repository")
            environment["GIT_DIR"] = str(other.root / ".git")
        case "through-a-symbolic-link":
            path = directory / "link"
            path.symlink_to(root)
        case _:
            raise ValueError(f"Unknown state `{state}`")

    return Checkout(path, environment), pin
