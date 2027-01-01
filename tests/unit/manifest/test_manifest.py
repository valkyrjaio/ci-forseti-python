#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from pathlib import Path

import pytest

from tests.fixtures.harness_vector_fixture import HarnessVectorFixture
from tests.fixtures.json_file_fixture import JsonFileFixture
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException

PIN = "0123456789abcdef0123456789abcdef01234567"
COMPONENTS = "`components` must be a list of names"
ADAPTERS = "`adapters` must map each component to a list of names"
UNBUILT_PROVIDERS = "`unbuiltProviders` must be a list of names"


def test_every_key() -> None:
    manifest = Manifest(HarnessVectorFixture.get_path("manifests/every-key.json"))

    assert manifest.get_pinned_revision() == PIN
    assert manifest.get_declared_components() == ("sample",)
    assert manifest.get_declared_adapters("sample") == ("disk",)
    assert manifest.get_declared_adapters("other") == ()
    assert manifest.get_components_with_adapters() == ("sample",)
    assert manifest.get_unbuilt_providers() == ("view",)


def test_optional_keys() -> None:
    manifest = Manifest(HarnessVectorFixture.get_path("manifests/undeclared-adapter.json"))

    assert manifest.get_declared_adapters("sample") == ()
    assert manifest.get_components_with_adapters() == ()
    assert manifest.get_unbuilt_providers() == ()


def test_the_manifest_of_this_package_is_valid() -> None:
    assert Manifest(Path(__file__).parents[3] / "parity.json").get_pinned_revision() != ""


def test_the_file_is_read_once(tmp_path: Path) -> None:
    path = JsonFileFixture.write(tmp_path / "parity.json", {"vectors": PIN, "components": ["sample"]})
    manifest = Manifest(path)

    assert manifest.get_declared_components() == ("sample",)

    path.unlink()

    assert manifest.get_declared_components() == ("sample",)


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        pytest.param({"vectors": f"{PIN}\n", "components": []}, "`vectors` must be a full commit SHA", id="line-break"),
        pytest.param({"vectors": PIN, "components": [1]}, COMPONENTS, id="a-component-that-is-no-name"),
        pytest.param({"vectors": PIN, "components": {"a": "b"}}, COMPONENTS, id="a-map-of-components"),
        pytest.param({"vectors": PIN, "components": [], "adapters": None}, ADAPTERS, id="null-adapters"),
        pytest.param({"vectors": PIN, "components": [], "adapters": [["disk"]]}, ADAPTERS, id="a-list-of-adapters"),
        pytest.param(
            {"vectors": PIN, "components": [], "unbuiltProviders": None}, UNBUILT_PROVIDERS, id="null-unbuilt-providers"
        ),
        pytest.param({"vectors": "a"}, "`vectors` must be a full commit SHA", id="the-pin-before-the-components"),
        pytest.param({"pin": "a"}, "it holds the unknown key `pin`", id="an-unknown-key-before-the-pin"),
    ],
)
def test_invalid_content(tmp_path: Path, data: object, reason: str) -> None:
    manifest = Manifest(JsonFileFixture.write(tmp_path / "parity.json", data))

    with pytest.raises(VectorDefectException) as raised:
        manifest.get_pinned_revision()

    assert str(raised.value) == f"parity.json is not valid: {reason}"
