# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests import api, d, e, h, r, td, tf, tk, tm, x

    from flext_meltano import (
        FlextMeltano,
        FlextMeltanoAbstractions,
        FlextMeltanoCli,
        FlextMeltanoConfig,
        FlextMeltanoConstants,
        FlextMeltanoDbtServiceBase,
        FlextMeltanoLibraryRunner,
        FlextMeltanoModels,
        FlextMeltanoPipelineManager,
        FlextMeltanoProtocols,
        FlextMeltanoServiceBase,
        FlextMeltanoSettings,
        FlextMeltanoSingerSdk,
        FlextMeltanoSingerTapAdapter,
        FlextMeltanoSingerTesting,
        FlextMeltanoTapServiceBase,
        FlextMeltanoTargetAbstractions,
        FlextMeltanoTargetServiceBase,
        FlextMeltanoTypes,
        FlextMeltanoUtilities,
        FlextMeltanoVersion,
        config,
        main,
        meltano,
        settings,
    )
    from flext_meltano.services import (
        FlextMeltanoDeclarativeTap,
        FlextMeltanoExecutor,
        FlextMeltanoExecutorBase,
        FlextMeltanoPluginDiscovery,
        FlextMeltanoProjectService,
        FlextMeltanoService,
    )
    from flext_meltano.services.consumer_bases import FlextMeltanoConsumerBases
    from tests.base import TestsFlextMeltanoServiceBase, s
    from tests.constants import TestsFlextMeltanoConstants, c
    from tests.models import TestsFlextMeltanoModels, m
    from tests.protocols import TestsFlextMeltanoProtocols, p
    from tests.settings import TestsFlextMeltanoSettings
    from tests.typings import TestsFlextMeltanoTypes, t
    from tests.utilities import TestsFlextMeltanoUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextMeltano": "flext_meltano",
    "FlextMeltanoAbstractions": "flext_meltano",
    "FlextMeltanoCli": "flext_meltano",
    "FlextMeltanoConfig": "flext_meltano",
    "FlextMeltanoConstants": "flext_meltano",
    "FlextMeltanoConsumerBases": "flext_meltano.services.consumer_bases",
    "FlextMeltanoDbtServiceBase": "flext_meltano",
    "FlextMeltanoDeclarativeTap": "flext_meltano.services",
    "FlextMeltanoExecutor": "flext_meltano.services",
    "FlextMeltanoExecutorBase": "flext_meltano.services",
    "FlextMeltanoLibraryRunner": "flext_meltano",
    "FlextMeltanoModels": "flext_meltano",
    "FlextMeltanoPipelineManager": "flext_meltano",
    "FlextMeltanoPluginDiscovery": "flext_meltano.services",
    "FlextMeltanoProjectService": "flext_meltano.services",
    "FlextMeltanoProtocols": "flext_meltano",
    "FlextMeltanoService": "flext_meltano.services",
    "FlextMeltanoServiceBase": "flext_meltano",
    "FlextMeltanoSettings": "flext_meltano",
    "FlextMeltanoSingerSdk": "flext_meltano",
    "FlextMeltanoSingerTapAdapter": "flext_meltano",
    "FlextMeltanoSingerTesting": "flext_meltano",
    "FlextMeltanoTapServiceBase": "flext_meltano",
    "FlextMeltanoTargetAbstractions": "flext_meltano",
    "FlextMeltanoTargetServiceBase": "flext_meltano",
    "FlextMeltanoTypes": "flext_meltano",
    "FlextMeltanoUtilities": "flext_meltano",
    "FlextMeltanoVersion": "flext_meltano",
    "TestsFlextMeltanoConstants": ".constants",
    "TestsFlextMeltanoModels": ".models",
    "TestsFlextMeltanoProtocols": ".protocols",
    "TestsFlextMeltanoServiceBase": ".base",
    "TestsFlextMeltanoSettings": ".settings",
    "TestsFlextMeltanoTypes": ".typings",
    "TestsFlextMeltanoUtilities": ".utilities",
    "api": "flext_tests",
    "c": ".constants",
    "config": "flext_meltano",
    "d": "flext_tests",
    "e": "flext_tests",
    "h": "flext_tests",
    "m": ".models",
    "main": "flext_meltano",
    "meltano": "flext_meltano",
    "p": ".protocols",
    "r": "flext_tests",
    "s": ".base",
    "settings": "flext_meltano",
    "t": ".typings",
    "td": "flext_tests",
    "tf": "flext_tests",
    "tk": "flext_tests",
    "tm": "flext_tests",
    "u": ".utilities",
    "x": "flext_tests",
}
__all__ = (
    "FlextMeltano",
    "FlextMeltanoAbstractions",
    "FlextMeltanoCli",
    "FlextMeltanoConfig",
    "FlextMeltanoConstants",
    "FlextMeltanoConsumerBases",
    "FlextMeltanoDbtServiceBase",
    "FlextMeltanoDeclarativeTap",
    "FlextMeltanoExecutor",
    "FlextMeltanoExecutorBase",
    "FlextMeltanoLibraryRunner",
    "FlextMeltanoModels",
    "FlextMeltanoPipelineManager",
    "FlextMeltanoPluginDiscovery",
    "FlextMeltanoProjectService",
    "FlextMeltanoProtocols",
    "FlextMeltanoService",
    "FlextMeltanoServiceBase",
    "FlextMeltanoSettings",
    "FlextMeltanoSingerSdk",
    "FlextMeltanoSingerTapAdapter",
    "FlextMeltanoSingerTesting",
    "FlextMeltanoTapServiceBase",
    "FlextMeltanoTargetAbstractions",
    "FlextMeltanoTargetServiceBase",
    "FlextMeltanoTypes",
    "FlextMeltanoUtilities",
    "FlextMeltanoVersion",
    "TestsFlextMeltanoConstants",
    "TestsFlextMeltanoModels",
    "TestsFlextMeltanoProtocols",
    "TestsFlextMeltanoServiceBase",
    "TestsFlextMeltanoSettings",
    "TestsFlextMeltanoTypes",
    "TestsFlextMeltanoUtilities",
    "api",
    "c",
    "config",
    "d",
    "e",
    "h",
    "m",
    "main",
    "meltano",
    "p",
    "r",
    "s",
    "settings",
    "t",
    "td",
    "tf",
    "tk",
    "tm",
    "u",
    "x",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
