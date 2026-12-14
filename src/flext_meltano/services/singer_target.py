"""Singer Target Abstractions — base service for Singer target entry points.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import override

import flext_meltano
from flext_meltano import FlextMeltanoServiceBase, p, t


class FlextMeltanoTargetAbstractions(FlextMeltanoServiceBase):
    """Base service for Singer target entry points."""

    @override
    def execute(self) -> p.Result[t.JsonMapping]:
        """Execute sink abstraction operations (implements Service).

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        return flext_meltano.r[t.JsonMapping].ok(
            flext_meltano.settings.model_dump(mode="json")
        )


__all__: list[str] = ["FlextMeltanoTargetAbstractions"]
