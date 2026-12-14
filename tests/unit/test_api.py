"""Behavioral tests for the public Meltano facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import tests


class TestsFlextMeltanoApi:
    """Behavioral test suite for the public Meltano facade."""

    pytestmark = flext_infra.FlextInfraTestRunner.nodes.mark.unit

    @staticmethod
    def test_public_facade_contract() -> None:
        """The public singleton stays callable and stable."""
        tests.tm.ok(type(tests.meltano).fetch_global() is tests.meltano)
        tests.tm.ok(callable(tests.meltano.tap))
        tests.tm.ok(callable(tests.meltano.target))
        tests.tm.ok(callable(tests.meltano.dbt))
        tests.tm.that(tests.meltano.service_name, none=False, empty=False)

    @staticmethod
    def test_execute_returns_success_payload(meltano_execute_field: str) -> None:
        """The public execute payload exposes the canonical fields."""
        result = tests.meltano.execute()
        tests.tm.ok(result)
        tests.tm.ok(result)
        payload = result.value
        tests.tm.that(payload, is_=dict)
        tests.tm.that(payload, contains=meltano_execute_field)

    @staticmethod
    def test_discover_plugins_requires_active_project() -> None:
        """Plugin discovery fails clearly without an active Meltano project."""
        error = tests.tm.fail(tests.meltano.discover_plugins())
        tests.tm.that(error.lower(), has=["project"])
