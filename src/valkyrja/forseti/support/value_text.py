#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import json
import math

from valkyrja.forseti.vector.data.any_order_list import AnyOrderList


class ValueText:
    @classmethod
    def from_value(cls, value: object) -> str:
        """Write a value as the text that a message shows."""
        if isinstance(value, AnyOrderList):
            value = value.elements

        # An enum that extends str or int is no text and no number, so the exact type counts.
        if type(value) is list:
            return f"[{','.join(cls.from_value(item) for item in value)}]"

        if type(value) is dict:
            entries = sorted((cls._from_key(key), cls.from_value(item)) for key, item in value.items())

            return f"{{{','.join(f'{cls._from_scalar(key)}:{item}' for key, item in entries)}}}"

        if value is None or type(value) in (bool, int, str) or (type(value) is float and math.isfinite(value)):
            return cls._from_scalar(value)

        return f"<{type(value).__name__}>"

    @classmethod
    def _from_key(cls, key: object) -> str:
        """Write the key of a map as its text."""
        if type(key) is str:
            return key

        return cls.from_value(key)

    @classmethod
    def _from_scalar(cls, value: object) -> str:
        return json.dumps(value, ensure_ascii=False)
