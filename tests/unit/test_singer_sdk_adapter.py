"""Behavioral tests for the flat public Meltano component factories.

Exercises the observable contract of ``FlextMeltano.tap`` / ``.target`` / ``.dbt``
through the public ``meltano`` facade only: the returned ``r[T]`` outcome, the
public role fields, the derived ``service_name``, instance independence, and the
absence of side effects on the shared singleton. No private state is inspected.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra
import singer_sdk.singerlib as singer_sdk_singerlib

import flext_meltano
import tests


class TestsFlextMeltanoSingerSdkAdapter:
    """Validate the public tap/target/dbt factory contract."""

    _FACTORY_CASES: tuple[tuple[str, str, str], ...] = (
        ("tap", "tap-csv", "source_name"),
        ("target", "target-jsonl", "sink_name"),
        ("dbt", "analytics", "transformation_name"),
    )

    @staticmethod
    def test_sdk_schema_preserves_native_construction_and_wire_format() -> None:
        """The SDK owner exposes the native schema constructor and serialization."""
        schema_type = flext_meltano.FlextMeltanoSingerSdk.SingerSchema
        schema = schema_type(
            type="object",
            properties={"id": schema_type(type="integer")},
            required=["id"],
        )

        tests.tm.that(schema_type is singer_sdk_singerlib.Schema, truth=True)
        tests.tm.that(schema, is_=singer_sdk_singerlib.Schema)
        tests.tm.that(
            schema.to_dict(),
            eq={
                "type": "object",
                "properties": {"id": {"type": "integer"}},
                "required": ["id"],
            },
        )

    @staticmethod
    def test_tap_factory_binds_source_role_only() -> None:
        """The tap factory succeeds and binds only the source role."""
        result = tests.meltano.tap("tap-csv")

        tests.tm.ok(result)
        facade = result.unwrap()
        tests.tm.that(facade.source_name, eq="tap-csv")
        tests.tm.that(facade.sink_name, none=True)
        tests.tm.that(facade.transformation_name, none=True)

    @staticmethod
    def test_target_factory_binds_sink_role_only() -> None:
        """The target factory succeeds and binds only the sink role."""
        result = tests.meltano.target("target-jsonl")

        tests.tm.ok(result)
        facade = result.unwrap()
        tests.tm.that(facade.source_name, none=True)
        tests.tm.that(facade.sink_name, eq="target-jsonl")
        tests.tm.that(facade.transformation_name, none=True)

    @staticmethod
    def test_dbt_factory_binds_transformation_role_only() -> None:
        """The dbt factory succeeds and binds only the transformation role."""
        result = tests.meltano.dbt("analytics")

        tests.tm.ok(result)
        facade = result.unwrap()
        tests.tm.that(facade.source_name, none=True)
        tests.tm.that(facade.sink_name, none=True)
        tests.tm.that(facade.transformation_name, eq="analytics")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "name", "role_field"),
        _FACTORY_CASES,
    )
    def test_factory_derives_service_name_from_component_name(
        factory: str,
        name: str,
        role_field: str,
    ) -> None:
        """Each factory derives ``<name>_service`` as the public service name."""
        result = getattr(tests.meltano, factory)(name)

        facade = result.unwrap()
        tests.tm.that(facade.service_name, eq=f"{name}_service")
        tests.tm.that(getattr(facade, role_field), eq=name)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "name", "role_field"),
        _FACTORY_CASES,
    )
    def test_factory_role_field_survives_public_model_dump(
        factory: str,
        name: str,
        role_field: str,
    ) -> None:
        """The bound role and the two cleared roles appear in the public dump."""
        facade = getattr(tests.meltano, factory)(name).unwrap()

        dumped = facade.model_dump()
        role_fields = {"source_name", "sink_name", "transformation_name"}
        tests.tm.that(dumped[role_field], eq=name)
        tests.tm.that(
            all(dumped[other] is None for other in role_fields - {role_field}),
            truth=True,
        )

    @staticmethod
    def test_factory_returns_new_facade_distinct_from_singleton() -> None:
        """The factory yields a fresh facade, never the shared singleton."""
        facade = tests.meltano.tap("tap-csv").unwrap()

        tests.tm.that(facade, is_=flext_meltano.FlextMeltano)
        tests.tm.that(facade is not tests.meltano, truth=True)

    @staticmethod
    def test_factories_produce_independent_facades() -> None:
        """Building a target does not mutate a previously built tap facade."""
        tap_facade = tests.meltano.tap("tap-csv").unwrap()

        target_facade = tests.meltano.target("target-jsonl").unwrap()

        tests.tm.that(target_facade is not tap_facade, truth=True)
        tests.tm.that(tap_facade.source_name, eq="tap-csv")
        tests.tm.that(tap_facade.sink_name, none=True)

    @staticmethod
    def test_factory_does_not_mutate_shared_singleton() -> None:
        """Specializing a component leaves the shared facade's roles unbound."""
        tests.meltano.tap("tap-csv")
        tests.meltano.target("target-jsonl")
        tests.meltano.dbt("analytics")

        tests.tm.that(tests.meltano.source_name, none=True)
        tests.tm.that(tests.meltano.sink_name, none=True)
        tests.tm.that(tests.meltano.transformation_name, none=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "name"),
        [("tap", "tap-csv"), ("target", "target-jsonl"), ("dbt", "analytics")],
    )
    def test_factory_is_idempotent_across_repeated_calls(
        factory: str,
        name: str,
    ) -> None:
        """Repeated calls yield equal public state on distinct instances."""
        first = getattr(tests.meltano, factory)(name).unwrap()
        second = getattr(tests.meltano, factory)(name).unwrap()

        tests.tm.that(first is not second, truth=True)
        tests.tm.that(first.model_dump(), eq=second.model_dump())
