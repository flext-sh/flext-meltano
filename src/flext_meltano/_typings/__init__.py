# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Meltano. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_meltano._typings.base import FlextMeltanoTypingsBase
    from flext_meltano._typings.domains import FlextMeltanoTypingsDomains
    from flext_meltano._typings.singer import FlextMeltanoTypingsSinger


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextMeltanoTypingsBase": ".base",
    "FlextMeltanoTypingsDomains": ".domains",
    "FlextMeltanoTypingsSinger": ".singer",
}
__all__ = (
    "FlextMeltanoTypingsBase",
    "FlextMeltanoTypingsDomains",
    "FlextMeltanoTypingsSinger",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
