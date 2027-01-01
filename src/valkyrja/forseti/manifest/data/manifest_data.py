#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class ManifestData:
    vectors: str
    components: tuple[str, ...]
    adapters: Mapping[str, tuple[str, ...]]
    unbuilt_providers: tuple[str, ...]
