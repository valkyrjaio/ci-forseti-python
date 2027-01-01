#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import ast
import os
from collections.abc import Callable, Collection, Mapping
from pathlib import Path
from typing import ClassVar

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.outcome.data.outcome import Outcome
from valkyrja.forseti.outcome.enum.outcome_status import OutcomeStatus
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.throwable.exception.vector_failure_exception import VectorFailureException
from valkyrja.forseti.vector.vector_loader import VectorLoader


class VectorParity:
    # The method of the loader and the method of the reporter that take an operation.
    _CONSUMER_METHODS: ClassVar[tuple[str, ...]] = ("get_cases", "provide_vectors")

    def __init__(self, checkout: Checkout, manifest: Manifest, environment: Mapping[str, str] | None = None) -> None:
        self._checkout = checkout
        self._manifest = manifest
        self._environment = environment
        self._loader = VectorLoader(checkout, manifest)

    def pinned_revision(self) -> Outcome:
        """Check that the checkout is at the revision that the manifest pins, with no local change."""
        return self._get_outcome(
            lambda: self._compare_pinned_revision(self._manifest.get_pinned_revision(), self._checkout.get_revision())
        )

    def known_components(self) -> Outcome:
        """Check that Forseti has vectors for each component that the manifest declares."""
        return self._get_outcome(self._compare_known_components)

    def known_adapters(self) -> Outcome:
        """Check that a vector file names each adapter that the manifest declares."""
        return self._get_outcome(
            lambda: self._get_outcome_of_missing(
                "No vectors exist for the adapters: ", self._loader.get_unknown_adapters()
            )
        )

    def consumers(self, component: str, consumed: Collection[str]) -> Outcome:
        """Check that the tests consume each operation of a component."""
        return self._get_outcome(lambda: self._compare_consumers(component, consumed))

    def get_consumed_operations(self, directory: Path) -> list[str]:
        """Get the operations that the Python files of a test tree take from the loader or the reporter, in order."""
        files = self._get_source_files(directory)

        return sorted({operation for file in files for operation in self._get_operations_of_file(file)})

    def _get_source_files(self, directory: Path) -> list[Path]:
        try:
            paths = list(directory.iterdir())
        except OSError as error:
            raise VectorDefectException(f"Cannot read `{directory}`: it is not a readable directory") from error

        files: list[Path] = []

        for path in paths:
            if path.is_dir():
                files.extend(self._get_source_files(path))
            elif path.suffix == ".py":
                files.append(path)

        return files

    def _get_operations_of_file(self, file: Path) -> list[str]:
        try:
            tree = ast.parse(file.read_bytes())
        except OSError as error:
            raise VectorDefectException(f"Cannot read `{file}`: it is not a readable file") from error
        except SyntaxError as error:
            raise VectorDefectException(f"Cannot read `{file}`: it is not valid Python") from error

        operations: list[str] = []

        for node in ast.walk(tree):
            match node:
                case ast.Call(
                    func=ast.Name(id=name) | ast.Attribute(attr=name), args=[ast.Constant(value=str(operation)), *_]
                ) if name in self._CONSUMER_METHODS:
                    operations.append(operation)

        return operations

    def _get_outcome(self, check: Callable[[], Outcome]) -> Outcome:
        try:
            return check()
        except VectorDefectException as exception:
            return Outcome(OutcomeStatus.DEFECT, str(exception))
        except VectorFailureException as exception:
            return Outcome(OutcomeStatus.FAILURE, str(exception))

    def _get_outcome_of_missing(self, message: str, missing: list[str]) -> Outcome:
        if missing:
            return Outcome(OutcomeStatus.FAILURE, message + ", ".join(sorted(missing)))

        return Outcome(OutcomeStatus.PASS)

    def _compare_known_components(self) -> Outcome:
        declared = self._manifest.get_declared_components()
        known = self._loader.get_known_components()

        return self._get_outcome_of_missing(
            "No vectors exist for the components: ", [name for name in declared if name not in known]
        )

    def _compare_consumers(self, component: str, consumed: Collection[str]) -> Outcome:
        operations = self._loader.get_operations(component)
        outcome = self._get_outcome_of_missing(
            "No test consumes: ", [operation for operation in operations if operation not in consumed]
        )

        if component in self._manifest.get_declared_components():
            return outcome

        gap = f"Gap: parity.json does not declare the component `{component}`. {outcome.message}"

        return Outcome(OutcomeStatus.GAP, gap.rstrip())

    def _compare_pinned_revision(self, pinned: str, revision: str | None) -> Outcome:
        if revision is None:
            return Outcome(
                OutcomeStatus.FAILURE if self._is_continuous_integration() else OutcomeStatus.SKIP,
                "The Forseti checkout is not a git checkout of its own, so its revision is unknown",
            )

        if revision != pinned:
            return Outcome(
                OutcomeStatus.FAILURE, f"The Forseti checkout is at {revision}, and parity.json pins {pinned}"
            )

        changes = self._checkout.get_changes()

        if changes:
            return Outcome(OutcomeStatus.FAILURE, f"The Forseti checkout has local changes: {', '.join(changes)}")

        return Outcome(OutcomeStatus.PASS)

    def _is_continuous_integration(self) -> bool:
        return (os.environ if self._environment is None else self._environment).get("CI", "") != ""
