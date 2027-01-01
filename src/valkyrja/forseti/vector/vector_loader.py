#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import tempfile
from pathlib import Path

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.support.json_file import JsonFile
from valkyrja.forseti.support.temporary_copy import TemporaryCopy
from valkyrja.forseti.support.value_text import ValueText
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.data.vector_file import VectorFile
from valkyrja.forseti.vector.factory.vector_file_factory import VectorFileFactory


class VectorLoader:
    def __init__(self, checkout: Checkout, manifest: Manifest) -> None:
        self._checkout = checkout
        self._manifest = manifest

    def get_cases(self, operation: str) -> list[VectorCase]:
        """Get the cases of one operation, in the order of the file."""
        component = operation.partition(".")[0]
        file = self._get_file(operation)

        self._validate_adapter(operation, component, file.adapter)

        return [case.with_input(self._copy_fixtures(component, case.input)) for case in file.cases]

    def get_fixture(self, component: str, fixture: str) -> Path:
        """Get the path of a fixture file or directory of a component, for a test that only reads it."""
        # The `/` operator drops the checkout when the fixture starts with a slash.
        path = Path(f"{self._checkout.get_path()}/component/{component}/fixtures/{fixture}")

        if not path.exists():
            raise VectorDefectException(f"The fixture `{fixture}` of the component `{component}` does not exist")

        return path

    def _get_file(self, operation: str) -> VectorFile:
        declared = operation.partition(".")[0] in self._manifest.get_declared_components()

        return VectorFileFactory.from_map(operation, JsonFile.read_map(self._get_vector_path(operation)), declared)

    def _get_vector_path(self, operation: str) -> Path:
        component, _, name = operation.partition(".")
        path = self._checkout.get_path() / "component" / component / "vectors" / f"{name}.json"

        if not path.is_file():
            raise VectorDefectException(f"No vectors exist for the operation `{operation}`")

        return path

    def _validate_adapter(self, operation: str, component: str, adapter: str | None) -> None:
        if adapter is not None and adapter not in self._manifest.get_declared_adapters(component):
            raise VectorDefectException(
                f"The operation `{operation}` needs the adapter `{adapter}`, "
                f"and parity.json does not declare it for `{component}`"
            )

    def _copy_fixtures(self, component: str, value: object) -> object:
        """Replace each fixture reference in a value with the path of a copy of its own."""
        if isinstance(value, list):
            return [self._copy_fixtures(component, item) for item in value]

        if not isinstance(value, dict):
            return value

        if value.keys() != {"fixture"}:
            return {key: self._copy_fixtures(component, item) for key, item in value.items()}

        reference = value["fixture"]
        path = self.get_fixture(component, reference) if isinstance(reference, str) else None

        if path is None or not path.is_file():
            fixture = reference if isinstance(reference, str) else ValueText.from_value(reference)

            raise VectorDefectException(f"The fixture `{fixture}` of the component `{component}` is not a file")

        return str(TemporaryCopy.create(path, Path(tempfile.gettempdir())))
