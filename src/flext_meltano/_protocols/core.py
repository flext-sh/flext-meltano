# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_meltano/_protocols/core
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_cli import FlextCliProtocols

if TYPE_CHECKING:
    from flext_meltano import t


class FlextMeltanoProtocolsCore:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class StringListValue(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        items: t.StrTuple


__all__: list[str] = [
    "FlextMeltanoProtocolsCore",
]
