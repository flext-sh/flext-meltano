"""Behavioral tests for the public Meltano facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import tests
from tests import c


class TestsFlextMeltanoServices:
    """Tests for ``FlextMeltanoServices``."""

    pytestmark = flext_infra.FlextInfraTestRunner.nodes.mark.unit

    @staticmethod
    def test_component_factory_returns_specialized_facade(
        meltano_component_case: tuple[str, str, str],
    ) -> None:
        """Each public factory returns a specialized facade with the right name.

        Raises:
            ValueError: If Unsupported Meltano component kind.

        """
        component_kind, component_name, attribute_name = meltano_component_case
        match component_kind:
            case "tap":
                result = tests.meltano.tap(component_name)
            case "target":
                result = tests.meltano.target(component_name)
            case "dbt":
                result = tests.meltano.dbt(component_name)
            case _:
                msg = f"Unsupported Meltano component kind: {component_kind}"
                raise ValueError(msg)
        tests.tm.that(result, ok=True)
        tests.tm.ok(result)
        service = result.value
        tests.tm.that(service, none=False)
        tests.tm.that(getattr(service, attribute_name), eq=component_name)
        tests.tm.that(service.service_version, eq=c.Meltano.DEFAULT_SERVICE_VERSION)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("component_kind", "component_name"),
        [("tap", "tap-postgres"), ("target", "target-postgres"), ("dbt", "warehouse")],
        ids=["tap", "target", "dbt"],
    )
    def test_component_factory_accepts_direct_config(
        component_kind: str,
        component_name: str,
    ) -> None:
        """Component factories accept direct settings without wrappers.

        Raises:
            ValueError: If Unsupported Meltano component kind.

        """
        match component_kind:
            case "tap":
                result = tests.meltano.tap(
                    component_name,
                    host="localhost",
                    database="testdb",
                )
            case "target":
                result = tests.meltano.target(
                    component_name,
                    host="localhost",
                    database="testdb",
                )
            case "dbt":
                result = tests.meltano.dbt(
                    component_name,
                    host="localhost",
                    database="testdb",
                )
            case _:
                msg = f"Unsupported Meltano component kind: {component_kind}"
                raise ValueError(msg)
        tests.tm.that(result, ok=True)
        tests.tm.ok(result)
        service = result.value
        tests.tm.that(service, none=False)
        tests.tm.that(service.service_name, eq=f"{component_name}_service")

    @staticmethod
    def test_component_factories_return_distinct_instances() -> None:
        """Public component factories never alias the same specialized facade."""
        tap_result = tests.meltano.tap("tap-a")
        target_result = tests.meltano.target("target-a")
        dbt_result = tests.meltano.dbt("dbt-a")
        tests.tm.that(tap_result, ok=True)
        tests.tm.that(target_result, ok=True)
        tests.tm.that(dbt_result, ok=True)
        tests.tm.ok(tap_result)
        tests.tm.ok(target_result)
        tests.tm.ok(dbt_result)
        tap_service = tap_result.value
        target_service = target_result.value
        dbt_service = dbt_result.value
        tests.tm.that(tap_service.source_name, eq="tap-a")
        tests.tm.that(target_service.sink_name, eq="target-a")
        tests.tm.that(dbt_service.transformation_name, eq="dbt-a")
        tests.tm.ok(tap_service is not target_service)
        tests.tm.ok(target_service is not dbt_service)
        tests.tm.ok(dbt_service is not tap_service)

    @staticmethod
    def test_execute_returns_active_status_payload() -> None:
        """execute() reports an active service payload keyed to the facade state."""
        result = tests.meltano.execute()
        tests.tm.that(result, ok=True)
        tests.tm.ok(result)
        payload = result.value
        tests.tm.that(payload["status"], eq="active")
        tests.tm.that(payload[c.ContextKey.SERVICE_NAME], eq=tests.meltano.service_name)
        tests.tm.that(payload["version"], eq=tests.meltano.service_version)
        tests.tm.ok("timestamp" in payload)
        tests.tm.ok("handlers" in payload)

    @staticmethod
    def test_execute_is_idempotent_across_calls() -> None:
        """Repeated execute() calls yield the same stable public contract."""
        first = tests.meltano.execute()
        second = tests.meltano.execute()
        tests.tm.that(first, ok=True)
        tests.tm.that(second, ok=True)
        tests.tm.ok(first)
        tests.tm.ok(second)
        tests.tm.that(
            first.value[c.ContextKey.SERVICE_NAME],
            eq=second.value[c.ContextKey.SERVICE_NAME],
        )
        tests.tm.that(first.value["version"], eq=second.value["version"])
        tests.tm.that(first.value["handlers"], eq=second.value["handlers"])
