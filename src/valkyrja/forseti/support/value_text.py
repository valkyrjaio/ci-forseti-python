#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import json


class ValueText:
    @classmethod
    def from_value(cls, value: object) -> str:
        """Write a value of a JSON file as the text that a message shows."""
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
