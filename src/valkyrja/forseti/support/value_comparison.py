#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from valkyrja.forseti.vector.data.any_order_list import AnyOrderList


class ValueComparison:
    @classmethod
    def is_equal(cls, expected: object, actual: object) -> bool:
        """Check that a result has the value that a case expects."""
        if isinstance(actual, AnyOrderList):
            return cls._is_equal_in_any_order(expected, actual.elements)

        # An enum that extends str or int equals its value in Python, so the exact type counts.
        if type(expected) is list and type(actual) is list:
            return len(expected) == len(actual) and all(map(cls.is_equal, expected, actual, strict=True))

        if type(expected) is dict and type(actual) is dict:
            return cls._is_equal_map(expected, actual)

        if type(expected) in (int, float) and type(actual) in (int, float):
            return expected == actual

        if type(expected) in (list, dict) and type(actual) in (list, dict):
            return not expected and not actual

        return type(expected) is type(actual) and expected == actual

    @classmethod
    def get_subset(cls, expected: object, actual: object) -> object:
        """Drop each key of a result that the expected map does not list, in each map inside a map."""
        # A list and an empty map compare in full.
        if type(expected) is not dict or type(actual) is not dict or not expected:
            return actual

        return {
            key: cls.get_subset(expected[text], item)
            for key, item in actual.items()
            if (text := cls._get_key(key)) in expected
        }

    @classmethod
    def _is_equal_map(cls, expected: dict[str, object], actual: dict[object, object]) -> bool:
        items = {cls._get_key(key): item for key, item in actual.items()}

        return (
            len(actual) == len(expected)
            and items.keys() == expected.keys()
            and all(cls.is_equal(item, items[key]) for key, item in expected.items())
        )

    @classmethod
    def _get_key(cls, key: object) -> str | None:
        """Get the text that the key of a map compares as, or None for a key that is no text and no integer."""
        if type(key) is int:
            return str(key)

        return key if type(key) is str else None

    @classmethod
    def _is_equal_in_any_order(cls, expected: object, actual: list[object]) -> bool:
        """Check that a list holds each expected element as often as the expected list does.

        Each expected element takes the first equal one, so a projection marks each list inside a marked list, or none.
        """
        if type(expected) is not list:
            return cls.is_equal(expected, actual)

        remaining = list(actual)

        for element in expected:
            index = next((index for index, item in enumerate(remaining) if cls.is_equal(element, item)), None)

            if index is None:
                return False

            del remaining[index]

        return not remaining
