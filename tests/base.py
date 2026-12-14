"""Service base for flext-meltano tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import override

from flext_tests import FlextTestsServiceBase

import tests
from tests import p


class TestsFlextMeltanoServiceBase(FlextTestsServiceBase):
    """Meltano test service base with source and test settings namespaces."""

    # NOTE (multi-agent): flext-tests owns fetch_settings; this project
    # declares only its more-specific bootstrap settings type.
    @classmethod
    @override
    def runtime_bootstrap_options(cls) -> p.RuntimeBootstrapOptions:
        return tests.m.RuntimeBootstrapOptions(
            settings_type=tests.TestsFlextMeltanoSettings
        )


s = TestsFlextMeltanoServiceBase

__all__: list[str] = ["TestsFlextMeltanoServiceBase", "s"]
