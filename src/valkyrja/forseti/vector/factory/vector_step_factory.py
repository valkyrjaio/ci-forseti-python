#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from typing import Final

from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.data.vector_step import VectorStep
from valkyrja.forseti.vector.vector_input import VectorInput


class VectorStepFactory:
    _KEYS: Final[tuple[str, ...]] = ("call", "args", "on", "catches")

    @classmethod
    def from_input(cls, steps: object, on: str | None) -> list[VectorStep]:
        """Create the steps of an input, where a step that names no object gets the given one."""
        return [cls._from_step(step, index, on) for index, step in enumerate(VectorInput.list(steps))]

    @classmethod
    def _from_step(cls, value: object, index: int, on: str | None) -> VectorStep:
        step = VectorInput.map(value)

        for key in step:
            if key not in cls._KEYS:
                raise VectorDefectException(f"Step {index} holds the unknown key `{key}`")

        if "call" not in step:
            raise VectorDefectException(f"Step {index} has no `call`")

        return VectorStep(
            call=VectorInput.string(step["call"]),
            args=VectorInput.list(step.get("args", [])),
            on=VectorInput.optional(step.get("on", on), VectorInput.string),
            catches=VectorInput.boolean(step.get("catches", False)),
        )
