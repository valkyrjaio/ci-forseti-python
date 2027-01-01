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
from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.vector_loader import VectorLoader

VALID = HarnessVectorFixture.get_path("checkouts/valid")


def get_loader(tmp_path: Path, manifest: dict[str, object], checkout: Path) -> VectorLoader:
    data = {"vectors": "0123456789abcdef0123456789abcdef01234567", **manifest}

    return VectorLoader(Checkout(checkout), Manifest(JsonFileFixture.write(tmp_path / "parity.json", data)))


def write_mail(tmp_path: Path, case: dict[str, object], **keys: object) -> None:
    JsonFileFixture.write(
        tmp_path / "component/mail/vectors/send.json",
        {"operation": "mail.send", **keys, "cases": [{"id": "a", "expect": 1, **case}]},
    )


def test_a_case_is_declared_only_when_its_own_component_is(tmp_path: Path) -> None:
    loader = get_loader(tmp_path, {"components": ["other"], "adapters": {"sample": ["disk"]}}, VALID)

    assert not loader.get_cases("sample.disk.write")[0].declared


def test_an_adapter_of_another_component_is_not_declared(tmp_path: Path) -> None:
    loader = get_loader(tmp_path, {"components": ["sample"], "adapters": {"other": ["disk"]}}, VALID)

    with pytest.raises(VectorDefectException, match=r"parity\.json does not declare it for `sample`"):
        loader.get_cases("sample.disk.write")


def test_the_adapter_is_checked_before_the_fixtures(tmp_path: Path) -> None:
    write_mail(tmp_path, {"input": {"fixture": "absent"}}, adapter="smtp")
    loader = get_loader(tmp_path, {"components": []}, tmp_path)

    with pytest.raises(VectorDefectException, match="needs the adapter `smtp`"):
        loader.get_cases("mail.send")


def test_the_adapter_of_any_component_can_be_declared(tmp_path: Path) -> None:
    write_mail(tmp_path, {}, adapter="smtp")
    loader = get_loader(tmp_path, {"components": [], "adapters": {"mail": ["smtp"]}}, tmp_path)

    assert loader.get_cases("mail.send")[0].component == "mail"


def test_the_manifest_is_checked_before_the_operation(tmp_path: Path) -> None:
    loader = get_loader(tmp_path, {"components": None}, VALID)

    with pytest.raises(VectorDefectException, match=r"parity\.json is not valid: `components` must be a list of names"):
        loader.get_cases("sample.greeter.leave")


def test_a_fixture_reference_with_no_path(tmp_path: Path) -> None:
    write_mail(tmp_path, {"input": {"fixture": ["\u00e9/a.json"]}})
    loader = get_loader(tmp_path, {"components": []}, tmp_path)

    with pytest.raises(VectorDefectException) as raised:
        loader.get_cases("mail.send")

    assert str(raised.value) == 'The fixture `["\u00e9/a.json"]` of the component `mail` is not a file'


def test_get_operations_gives_the_operations_of_the_port_in_order(tmp_path: Path) -> None:
    for name, keys in {"send-all": {}, "send": {}, "smtp": {"adapter": "smtp"}, "log": {"adapter": "log"}}.items():
        JsonFileFixture.write(
            tmp_path / f"component/mail/vectors/{name}.json",
            {"operation": f"mail.{name}", **keys, "cases": [{"id": "a", "expect": 1}]},
        )

    (tmp_path / "component/mail/vectors/README.md").touch()
    loader = get_loader(tmp_path, {"components": ["mail"], "adapters": {"mail": ["smtp"]}}, tmp_path)

    assert loader.get_operations("mail") == ["mail.send", "mail.send-all", "mail.smtp"]


def test_get_unknown_adapters_gives_the_names_in_order(tmp_path: Path) -> None:
    loader = get_loader(
        tmp_path, {"components": [], "adapters": {"sample": ["b", "disk", "a"], "absent": ["c"]}}, VALID
    )

    assert loader.get_unknown_adapters() == ["absent.c", "sample.a", "sample.b"]


def test_get_known_components_gives_only_the_entries_of_the_component_directory(tmp_path: Path) -> None:
    for path in ("vectors", "component/view/vectors", "component/mail/vectors", "component/bare"):
        (tmp_path / path).mkdir(parents=True)

    (tmp_path / "component/README.md").touch()

    assert get_loader(tmp_path, {"components": []}, tmp_path).get_known_components() == ["mail", "view"]


def test_get_fixture_gives_the_source_of_a_file_or_a_directory(tmp_path: Path) -> None:
    loader = get_loader(tmp_path, {"components": []}, VALID)
    fixtures = VALID / "component/sample/fixtures"

    assert loader.get_fixture("sample", "letters") == fixtures / "letters"
    assert loader.get_fixture("sample", "letters/greeting.json") == fixtures / "letters/greeting.json"


def test_get_fixture_rejects_a_missing_fixture(tmp_path: Path) -> None:
    loader = get_loader(tmp_path, {"components": []}, VALID)

    with pytest.raises(VectorDefectException) as raised:
        loader.get_fixture("sample", "absent")

    assert str(raised.value) == "The fixture `absent` of the component `sample` does not exist"


def test_an_absolute_fixture_does_not_exist(tmp_path: Path) -> None:
    loader = get_loader(tmp_path, {"components": []}, VALID)

    with pytest.raises(VectorDefectException, match="does not exist"):
        loader.get_fixture("sample", __file__)
