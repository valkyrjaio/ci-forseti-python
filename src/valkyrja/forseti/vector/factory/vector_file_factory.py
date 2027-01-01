#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from typing import Final

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.data.vector_file import VectorFile
from valkyrja.forseti.vector.enum.comparison import Comparison


class VectorFileFactory:
    _FILE_KEYS: Final[tuple[str, ...]] = ("operation", "returns", "compare", "adapter", "cases")
    _CASE_KEYS: Final[tuple[str, ...]] = ("id", "input", "expect", "throws", "message", "fails")
    _OUTCOME_KEYS: Final[tuple[str, ...]] = ("expect", "throws", "fails")

    @classmethod
    def from_map(cls, operation: str, data: dict[str, object], declared: bool) -> VectorFile:
        """Create a vector file from its decoded map."""
        for key in data:
            if key not in cls._FILE_KEYS:
                raise cls._get_invalid_exception(operation, f"it holds the unknown key `{key}`")

        cls._validate_operation(operation, data.get("operation"))

        compare = cls._get_compare(operation, data)
        adapter = cls._get_adapter(operation, data)

        return VectorFile(adapter, cls._get_cases(operation, data.get("cases"), compare, declared))

    @classmethod
    def _validate_operation(cls, operation: str, named: object) -> None:
        if named != operation:
            name = named if isinstance(named, str) else ""

            raise cls._get_invalid_exception(operation, f"it names the operation `{name}`")

    @classmethod
    def _get_compare(cls, operation: str, data: dict[str, object]) -> Comparison:
        if "compare" not in data:
            return Comparison.EXACT

        if data["compare"] != Comparison.SUBSET.value:
            raise cls._get_invalid_exception(operation, "`compare` must be `subset`")

        return Comparison.SUBSET

    @classmethod
    def _get_adapter(cls, operation: str, data: dict[str, object]) -> str | None:
        if "adapter" not in data:
            return None

        adapter = data["adapter"]

        if not isinstance(adapter, str):
            raise cls._get_invalid_exception(operation, "`adapter` must be a string")

        return adapter

    @classmethod
    def _get_cases(cls, operation: str, cases: object, compare: Comparison, declared: bool) -> tuple[VectorCase, ...]:
        if not isinstance(cases, list) or not cases:
            raise cls._get_invalid_exception(operation, "it holds no cases")

        created: dict[str, VectorCase] = {}

        for index, case in enumerate(cases):
            case_id = case.get("id") if isinstance(case, dict) else None

            if not isinstance(case_id, str) or case_id == "":
                raise cls._get_invalid_exception(operation, f"case {index} has no id")

            if case_id in created:
                raise cls._get_invalid_exception(operation, f"the id `{case_id}` appears twice")

            created[case_id] = cls._create_case(operation, case_id, case, compare, declared)

        return tuple(created.values())

    @classmethod
    def _create_case(
        cls, operation: str, case_id: str, case: dict[str, object], compare: Comparison, declared: bool
    ) -> VectorCase:
        cls._validate_case_keys(operation, case_id, case)

        throws = cls._get_throws(operation, case_id, case)
        message = cls._get_message(operation, case_id, case)
        fails = cls._get_fails(operation, case_id, case)

        return VectorCase(
            case_id=case_id,
            component=operation.partition(".")[0],
            input=case.get("input"),
            expect=case.get("expect"),
            throws=throws,
            message=message,
            fails=fails,
            compare=compare,
            declared=declared,
        )

    @classmethod
    def _validate_case_keys(cls, operation: str, case_id: str, case: dict[str, object]) -> None:
        for key in case:
            if key not in cls._CASE_KEYS:
                raise cls._get_invalid_exception(operation, f"the case `{case_id}` holds the unknown key `{key}`")

        if sum(key in case for key in cls._OUTCOME_KEYS) != 1:
            raise cls._get_invalid_exception(
                operation, f"the case `{case_id}` must hold one of `expect`, `throws` and `fails`"
            )

    @classmethod
    def _get_throws(cls, operation: str, case_id: str, case: dict[str, object]) -> str | None:
        if "throws" not in case:
            return None

        throws = case["throws"]

        if not isinstance(throws, str):
            raise cls._get_invalid_exception(operation, f"`throws` of the case `{case_id}` must be a string")

        return throws

    @classmethod
    def _get_message(cls, operation: str, case_id: str, case: dict[str, object]) -> str | None:
        if "message" not in case:
            return None

        message = case["message"]

        if not isinstance(message, str) or "throws" not in case:
            raise cls._get_invalid_exception(
                operation, f"`message` of the case `{case_id}` must be a string beside `throws`"
            )

        return message

    @classmethod
    def _get_fails(cls, operation: str, case_id: str, case: dict[str, object]) -> bool:
        if "fails" not in case:
            return False

        if case["fails"] is not True:
            raise cls._get_invalid_exception(operation, f"`fails` of the case `{case_id}` must be `true`")

        return True

    @classmethod
    def _get_invalid_exception(cls, operation: str, reason: str) -> VectorDefectException:
        return VectorDefectException(f"The vector file of the operation `{operation}` is not valid: {reason}")
