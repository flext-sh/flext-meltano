"""FlextMeltanoConfig — frozen config singleton for flext-meltano (ADR-005 §7).

Model-less: business rules live in ``config/*.yaml`` under the ``Meltano:`` key and
are exposed through the open ``config.Meltano`` namespace (``extra="allow"``), with
no per-domain model. Access is ``config.Meltano.<domain>[<key>...]``.


Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated

from flext_cli import FlextCliConfig, m


class FlextMeltanoConfig(FlextCliConfig):
    """Meltano config auto-loaded model-less from ``config/*.yaml``."""

    class MeltanoNamespace(m.FrozenModel):
        """Open, frozen namespace exposing every ``config/*.yaml`` domain."""

        model_config = m.ConfigDict(extra="allow", frozen=True)

    Meltano: Annotated[
        MeltanoNamespace,
        m.Field(
            description="Open namespace exposing ``config/*.yaml`` under ``Meltano``.",
        ),
    ] = MeltanoNamespace()


config: FlextMeltanoConfig
"""The process-wide frozen config singleton; resolved on first read."""


def __getattr__(name: str) -> FlextMeltanoConfig:
    """Resolve the config singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "config":
        return FlextMeltanoConfig.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextMeltanoConfig", "config"]
