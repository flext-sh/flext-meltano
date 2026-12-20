"""Public API facade for flext-meltano.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

import flext_meltano
from flext_meltano import p, t
from flext_meltano.services import (
    FlextMeltanoAbstractions,
    FlextMeltanoExecutor,
    FlextMeltanoLibraryRunner,
    FlextMeltanoPluginDiscovery,
    FlextMeltanoService,
)
from flext_meltano.services.consumer_bases import FlextMeltanoConsumerBases

if TYPE_CHECKING:
    from typing import Self


class FlextMeltano(
    FlextMeltanoAbstractions,
    FlextMeltanoConsumerBases,
    FlextMeltanoExecutor,
    FlextMeltanoLibraryRunner,
    FlextMeltanoPluginDiscovery,
    FlextMeltanoService,
):
    """MRO facade over all Meltano services. All operations return r[T]."""

    def tap(self, name: str, **settings: t.Scalar) -> p.Result[Self]:
        """Create a specialized Tap facade instance through the public API.

        Returns:
            The resulting ``p.Result[Self]``.

        """
        return self.create_component_service(
            name,
            "source_name",
            "source service",
            settings,
        )

    def target(self, name: str, **settings: t.Scalar) -> p.Result[Self]:
        """Create a specialized Target facade instance through the public API.

        Returns:
            The resulting ``p.Result[Self]``.

        """
        return self.create_component_service(
            name,
            "sink_name",
            "sink service",
            settings,
        )

    def dbt(self, name: str, **settings: t.Scalar) -> p.Result[Self]:
        """Create a specialized DBT facade instance through the public API.

        Returns:
            The resulting ``p.Result[Self]``.

        """
        return self.create_component_service(
            name,
            "transformation_name",
            "transformation service",
            settings,
        )

    @override
    def execute(self) -> p.Result[t.JsonMapping]:
        """Execute Meltano service with railway pattern.

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        handlers_payload: t.JsonValueList = [
            handler.value for handler in flext_meltano.c.Meltano.HANDLER_ALL
        ]
        payload: t.JsonDict = {
            flext_meltano.c.ContextKey.SERVICE_NAME: self.service_name,
            "version": self.service_version,
            "status": "active",
            "timestamp": flext_meltano.u.generate_iso_timestamp(),
            "handlers": handlers_payload,
        }
        return flext_meltano.r[t.JsonMapping].ok(payload)


meltano: FlextMeltano
"""The process-wide meltano facade singleton; resolved on first read."""


def __getattr__(name: str) -> FlextMeltano:
    """Resolve the meltano singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "meltano":
        return FlextMeltano.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextMeltano", "meltano"]
