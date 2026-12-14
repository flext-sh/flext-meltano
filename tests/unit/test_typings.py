"""FLEXT Meltano Typings Unit Tests - Enterprise ELT testing patterns.

Behavioral contract tests for the flattened Meltano type namespace
(``t.Meltano``) and its companion domain models (``m.Meltano``). Tests
tm.that(the OBSERVABLE public contract: which symbols the flat namespace, truth=True)
exposes, which legacy nested namespaces and duplicate aliases it refuses,
where runtime Singer SDK wrappers live, and the public model behavior of
the exported Singer catalog model.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import flext_meltano
import tests
from tests import c


class TestsFlextMeltanoTypingsUnit:
    """Behavioral contract for the flat ``t.Meltano`` namespace and models."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "dbt_type_name", ["DbtProject"]
    )
    def test_dbt_types_are_flat_members_of_meltano_namespace(
        dbt_type_name: str,
    ) -> None:
        """DBT types are exposed flat (``Dbt`` prefix) directly on ``t.Meltano``."""
        tests.tm.that(hasattr(tests.t.Meltano, dbt_type_name), truth=True)
        tests.tm.that(getattr(tests.t.Meltano, dbt_type_name), none=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "composition_type_name",
        [
            "NestedStrMapping",
            "ValidatorInput",
        ],
    )
    def test_composition_types_are_exposed_on_meltano_namespace(
        composition_type_name: str,
    ) -> None:
        """Composed types that add value over base ``t.*``.

        Exposed on ``t.Meltano``.
        """
        tests.tm.that(hasattr(tests.t.Meltano, composition_type_name), truth=True)

    @staticmethod
    def test_composition_types_are_distinct_symbols() -> None:
        """Each composed type is a distinct object, not a shared re-alias."""
        composed = {
            tests.t.Meltano.NestedStrMapping,
            tests.t.Meltano.ValidatorInput,
        }
        tests.tm.that(len(composed), eq=2)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "legacy_namespace",
        ["Singer", "Dbt", "Project", "Pipeline", "Bridge", "CLI", "ELT", "Processing"],
    )
    def test_legacy_nested_namespaces_are_absent(legacy_namespace: str) -> None:
        """Flat namespace refuses the old nested sub-namespaces."""
        tests.tm.that(not hasattr(tests.t.Meltano, legacy_namespace), truth=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "removed_alias",
        [
            "MeltanoConfigDict",
            "ExecutionResultDict",
            "ResultDict",
            "DbtResultDict",
            "PluginConfiguration",
            "PluginConfigDict",
            "JsonValue",
            "JsonMapping",
            "JsonMappingList",
            "PluginDefinition",
            "FileConfigDict",
            "CliProcessResult",
            "SingerCatalogEntry",
            "SingerStreamCatalog",
            "PluginCatalog",
        ],
    )
    def test_duplicate_aliases_are_absent(removed_alias: str) -> None:
        """Simple aliases duplicating existing ``t.*`` types.

        Not exposed on ``t.Meltano``.
        """
        tests.tm.that(not hasattr(tests.t.Meltano, removed_alias), truth=True)

    @staticmethod
    def test_jsonmapping_remains_a_top_level_type_alias() -> None:
        """``JsonMapping`` stays available at the top ``t.*`` level.

        Not exposed on ``t.Meltano``.
        """
        tests.tm.that(hasattr(tests.t, "JsonMapping"), truth=True)
        tests.tm.that(not hasattr(tests.t.Meltano, "JsonMapping"), truth=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "wrapper_name", ["SingerProperty", "SingerStringType"]
    )
    def test_runtime_singer_sdk_wrappers_use_lazy_export(
        wrapper_name: str,
    ) -> None:
        """Runtime Singer SDK wrappers belong to the lazy SDK export.

        Never on ``t.Meltano``.
        """
        sdk = flext_meltano.FlextMeltanoSingerSdk
        tests.tm.that(getattr(sdk, wrapper_name), none=False)
        tests.tm.that(not hasattr(tests.m.Meltano, wrapper_name), truth=True)
        tests.tm.that(not hasattr(tests.t.Meltano, wrapper_name), truth=True)

    @staticmethod
    def test_singer_catalog_entry_is_exposed_as_domain_model() -> None:
        """The Singer catalog entry is exposed as a real model on ``m.Meltano``."""
        entry = tests.m.Meltano.SingerCatalogEntry.model_validate({
            "tap_stream_id": "users",
            c.ProcessingMode.STREAM: "users",
            "schema": {"type": "object"},
        })

        tests.tm.that(tests.m.Meltano.SingerCatalogEntry, is_=type)
        tests.tm.that(entry.model_dump(), has="tap_stream_id")

    @staticmethod
    def test_singer_catalog_entry_constructs_and_exposes_public_state() -> None:
        """A valid Singer catalog entry constructs and exposes its fields publicly."""
        entry = tests.m.Meltano.SingerCatalogEntry.model_validate({
            "tap_stream_id": "users",
            c.ProcessingMode.STREAM: "users",
            "schema": {"type": "object"},
        })

        tests.tm.that(entry.tap_stream_id, eq="users")
        tests.tm.that(entry.stream, eq="users")

    @staticmethod
    def test_singer_catalog_entry_model_dump_round_trips() -> None:
        """``model_dump`` output re-validates to an equal public state (idempotence)."""
        entry = tests.m.Meltano.SingerCatalogEntry.model_validate({
            "tap_stream_id": "orders",
            c.ProcessingMode.STREAM: "orders",
            "schema": {"type": "object"},
        })

        dumped = entry.model_dump(by_alias=True)
        restored = tests.m.Meltano.SingerCatalogEntry.model_validate(dumped)

        tests.tm.that(restored.model_dump(by_alias=True), eq=dumped)
        tests.tm.that(restored.tap_stream_id, eq=entry.tap_stream_id)

    @staticmethod
    def test_singer_catalog_entry_rejects_missing_required_fields() -> None:
        """Constructing without required fields raises a validation error."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(tests.m.ValidationError):
            tests.m.Meltano.SingerCatalogEntry.model_validate({})
