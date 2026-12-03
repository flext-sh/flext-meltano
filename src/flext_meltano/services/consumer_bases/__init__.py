# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Meltano.services.consumer Bases package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_meltano.services.consumer_bases.dbt_service_base import (
        FlextMeltanoDbtServiceBase,
    )
    from flext_meltano.services.consumer_bases.facade import FlextMeltanoConsumerBases
    from flext_meltano.services.consumer_bases.tap_service_base import (
        FlextMeltanoTapServiceBase,
    )
    from flext_meltano.services.consumer_bases.target_service_base import (
        FlextMeltanoTargetServiceBase,
    )


__all__: tuple[str, ...] = (
    "FlextMeltanoConsumerBases",
    "FlextMeltanoDbtServiceBase",
    "FlextMeltanoTapServiceBase",
    "FlextMeltanoTargetServiceBase",
)

install_lazy_exports(
    __name__,
    globals(),
    {
        "FlextMeltanoConsumerBases": ".facade",
        "FlextMeltanoDbtServiceBase": ".dbt_service_base",
        "FlextMeltanoTapServiceBase": ".tap_service_base",
        "FlextMeltanoTargetServiceBase": ".target_service_base",
    },
    public_exports=__all__,
)
