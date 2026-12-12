# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Meltano. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_meltano._utilities.base import FlextMeltanoUtilitiesBase
    from flext_meltano._utilities.runtime import FlextMeltanoUtilitiesRuntime
    from flext_meltano._utilities.singer import FlextMeltanoUtilitiesSinger


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextMeltanoUtilitiesBase": ".base",
    "FlextMeltanoUtilitiesRuntime": ".runtime",
    "FlextMeltanoUtilitiesSinger": ".singer",
}
__all__ = (
    "FlextMeltanoUtilitiesBase",
    "FlextMeltanoUtilitiesRuntime",
    "FlextMeltanoUtilitiesSinger",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
