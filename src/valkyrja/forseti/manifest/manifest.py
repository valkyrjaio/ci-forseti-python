#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import re
from functools import cached_property
from pathlib import Path
from typing import Final

from valkyrja.forseti.manifest.data.manifest_data import ManifestData
from valkyrja.forseti.support.json_file import JsonFile
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException


class Manifest:
    _KEYS: Final[tuple[str, ...]] = ("vectors", "components", "adapters", "unbuiltProviders")

    def __init__(self, path: Path) -> None:
        self._path = path

    def get_pinned_revision(self) -> str:
        """Get the Forseti revision that the manifest pins."""
        return self._data.vectors

    def get_declared_components(self) -> tuple[str, ...]:
        """Get the components that the manifest declares."""
        return self._data.components

    def get_declared_adapters(self, component: str) -> tuple[str, ...]:
        """Get the adapters that the manifest declares for a component."""
        return self._data.adapters.get(component, ())

    def get_components_with_adapters(self) -> tuple[str, ...]:
        """Get the components for which the manifest declares adapters."""
        return tuple(self._data.adapters)

    def get_unbuilt_providers(self) -> tuple[str, ...]:
        """Get the providers that the manifest lists as not built."""
        return self._data.unbuilt_providers

    @cached_property
    def _data(self) -> ManifestData:
        data = JsonFile.read_map(self._path)

        for key in data:
            if key not in self._KEYS:
                raise self._get_invalid_exception(f"it holds the unknown key `{key}`")

        return ManifestData(
            vectors=self._get_revision(data.get("vectors")),
            components=self._get_names(data.get("components"), "`components` must be a list of names"),
            adapters=self._get_adapters(data.get("adapters", {})),
            unbuilt_providers=self._get_names(
                data.get("unbuiltProviders", []), "`unbuiltProviders` must be a list of names"
            ),
        )

    def _get_revision(self, value: object) -> str:
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{40}", value) is None:
            raise self._get_invalid_exception("`vectors` must be a full commit SHA")

        return value

    def _get_adapters(self, value: object) -> dict[str, tuple[str, ...]]:
        reason = "`adapters` must map each component to a list of names"

        if not isinstance(value, dict):
            raise self._get_invalid_exception(reason)

        return {component: self._get_names(names, reason) for component, names in value.items()}

    def _get_names(self, value: object, reason: str) -> tuple[str, ...]:
        if not isinstance(value, list) or not all(isinstance(name, str) for name in value):
            raise self._get_invalid_exception(reason)

        return tuple(value)

    def _get_invalid_exception(self, reason: str) -> VectorDefectException:
        return VectorDefectException(f"parity.json is not valid: {reason}")
