"""FLEXT Meltano Singer Types Tests - behavioral contract of the type namespace.

Asserts the OBSERVABLE public contract of the Meltano Singer typing surface
exposed through ``t`` (``TestsFlextMeltanoTypes``): production aliases on
``t.Meltano``, test-only aliases on ``t.Tests``, their resolved values, and
stable/idempotent access.
No private access, no mocks, no I/O.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import tests


class TestsFlextMeltanoTypesSinger:
    """Behavioral contract for the Meltano Singer typing namespace."""

    # (alias name, resolved __value__ repr fragment) — real public contract table.
    _MELTANO_TYPE_ALIASES: tuple[tuple[str, str], ...] = (
        ("DbtProject", "JsonMapping"),
        ("NestedStrMapping", "Mapping"),
        ("ValidatorInput", "JsonValue"),
    )

    @staticmethod
    def test_t_is_the_public_tests_meltano_types_facade() -> None:
        """``t`` exported from tests.typings IS the test types facade class."""
        tests.tm.that(tests.t is tests.TestsFlextMeltanoTypes, truth=True)

    @staticmethod
    def test_typings_exclude_runtime_sdk_wrappers() -> None:
        """Keep runtime SDK types outside the native typing facade."""
        tests.tm.that(hasattr(tests.t.Meltano, "SingerSchema"), truth=False)
        tests.tm.that(hasattr(tests.t.Meltano, "SingerArrayType"), truth=False)

    @staticmethod
    def test_facade_exposes_tests_namespace_alongside_meltano() -> None:
        """Test aliases live on t.Tests without nesting under t.Meltano."""
        tests.tm.that(hasattr(tests.t.Tests, "ComponentCase"), truth=True)
        tests.tm.that(hasattr(tests.t.Tests, "ProjectEnv"), truth=True)
        tests.tm.that(hasattr(tests.t.Meltano, "Tests"), truth=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "alias_name", [n for n, _ in _MELTANO_TYPE_ALIASES]
    )
    def test_meltano_exposes_public_type_alias(alias_name: str) -> None:
        """Each documented Singer/Meltano type alias is publicly reachable."""
        tests.tm.that(hasattr(tests.t.Meltano, alias_name), truth=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("alias_name", "value_fragment"), _MELTANO_TYPE_ALIASES
    )
    def test_type_alias_resolves_to_expected_value(
        alias_name: str,
        value_fragment: str,
    ) -> None:
        """Each type alias is a PEP 695 alias resolving to its contracted target."""
        alias = getattr(tests.t.Meltano, alias_name)
        tests.tm.ok(hasattr(alias, "__value__"))
        tests.tm.that(str(alias.__value__), has=value_fragment)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "alias_name", [n for n, _ in _MELTANO_TYPE_ALIASES]
    )
    def test_type_alias_access_is_idempotent(alias_name: str) -> None:
        """Repeated access yields the same stable alias object (no rebuild)."""
        tests.tm.that(
            getattr(tests.t.Meltano, alias_name)
            is getattr(tests.t.Meltano, alias_name),
            truth=True,
        )
