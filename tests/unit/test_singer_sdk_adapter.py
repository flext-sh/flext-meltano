"""Behavioral tests for the flat public Meltano component factories.

Exercises the observable contract of ``FlextMeltano.tap`` / ``.target`` / ``.dbt``
through the public ``meltano`` facade only: the returned ``r[T]`` outcome, the
public role fields, the derived ``service_name``, instance independence, and the
absence of side effects on the shared singleton. No private state is inspected.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import singer_sdk.singerlib as singer_sdk_singerlib
from flext_infra import FlextInfraTestRunner

from tests import FlextMeltano, FlextMeltanoSingerSdk, meltano, tm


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
        schema_type = FlextMeltanoSingerSdk.SingerSchema
        schema = schema_type(
            type="object",
            properties={"id": schema_type(type="integer")},
            required=["id"],
        )

        tm.that(schema_type is singer_sdk_singerlib.Schema, truth=True)
        tm.that(schema, is_=singer_sdk_singerlib.Schema)
        tm.that(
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
        result = meltano.tap("tap-csv")

        tm.ok(result)
        facade = result.unwrap()
        tm.that(facade.source_name, eq="tap-csv")
        tm.that(facade.sink_name, none=True)
        tm.that(facade.transformation_name, none=True)

    @staticmethod
    def test_target_factory_binds_sink_role_only() -> None:
        """The target factory succeeds and binds only the sink role."""
        result = meltano.target("target-jsonl")

        tm.ok(result)
        facade = result.unwrap()
        tm.that(facade.source_name, none=True)
        tm.that(facade.sink_name, eq="target-jsonl")
        tm.that(facade.transformation_name, none=True)

    @staticmethod
    def test_dbt_factory_binds_transformation_role_only() -> None:
        """The dbt factory succeeds and binds only the transformation role."""
        result = meltano.dbt("analytics")

        tm.ok(result)
        facade = result.unwrap()
        tm.that(facade.source_name, none=True)
        tm.that(facade.sink_name, none=True)
        tm.that(facade.transformation_name, eq="analytics")

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "name", "role_field"),
        _FACTORY_CASES,
    )
    def test_factory_derives_service_name_from_component_name(
        factory: str,
        name: str,
        role_field: str,
    ) -> None:
        """Each factory derives ``<name>_service`` as the public service name."""
        result = getattr(meltano, factory)(name)

        facade = result.unwrap()
        tm.that(facade.service_name, eq=f"{name}_service")
        tm.that(getattr(facade, role_field), eq=name)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "name", "role_field"),
        _FACTORY_CASES,
    )
    def test_factory_role_field_survives_public_model_dump(
        factory: str,
        name: str,
        role_field: str,
    ) -> None:
        """The bound role and the two cleared roles appear in the public dump."""
        facade = getattr(meltano, factory)(name).unwrap()

        dumped = facade.model_dump()
        role_fields = {"source_name", "sink_name", "transformation_name"}
        tm.that(dumped[role_field], eq=name)
        tm.that(
            all(dumped[other] is None for other in role_fields - {role_field}),
            truth=True,
        )

    @staticmethod
    def test_factory_returns_new_facade_distinct_from_singleton() -> None:
        """The factory yields a fresh facade, never the shared singleton."""
        facade = meltano.tap("tap-csv").unwrap()

        tm.that(facade, is_=FlextMeltano)
        tm.that(facade is not meltano, truth=True)

    @staticmethod
    def test_factories_produce_independent_facades() -> None:
        """Building a target does not mutate a previously built tap facade."""
        tap_facade = meltano.tap("tap-csv").unwrap()

        target_facade = meltano.target("target-jsonl").unwrap()

        tm.that(target_facade is not tap_facade, truth=True)
        tm.that(tap_facade.source_name, eq="tap-csv")
        tm.that(tap_facade.sink_name, none=True)

    @staticmethod
    def test_factory_does_not_mutate_shared_singleton() -> None:
        """Specializing a component leaves the shared facade's roles unbound."""
        meltano.tap("tap-csv")
        meltano.target("target-jsonl")
        meltano.dbt("analytics")

        tm.that(meltano.source_name, none=True)
        tm.that(meltano.sink_name, none=True)
        tm.that(meltano.transformation_name, none=True)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "name"),
        [("tap", "tap-csv"), ("target", "target-jsonl"), ("dbt", "analytics")],
    )
    def test_factory_is_idempotent_across_repeated_calls(
        factory: str,
        name: str,
    ) -> None:
        """Repeated calls yield equal public state on distinct instances."""
        first = getattr(meltano, factory)(name).unwrap()
        second = getattr(meltano, factory)(name).unwrap()

        tm.that(first is not second, truth=True)
        tm.that(first.model_dump(), eq=second.model_dump())
