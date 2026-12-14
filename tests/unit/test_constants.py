"""Behavioral tests for the c.Meltano constants contract.

Asserts the OBSERVABLE public invariants promised by the c.Meltano plugin
type enumeration (enum membership, uniqueness, immutability) rather than any
implementation detail.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from enum import StrEnum

import flext_infra

import tests
from tests import c


class TestsFlextMeltanoConstantsUnit:
    """Public-contract test suite for c.Meltano constants."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("member", "expected"),
        [
            ("EXTRACTORS", "extractors"),
            ("LOADERS", "loaders"),
            ("TRANSFORMS", "transforms"),
            ("ORCHESTRATORS", "orchestrators"),
        ],
    )
    def test_plugin_type_member_exposes_expected_value(
        member: str,
        expected: str,
    ) -> None:
        """Each PluginType member maps to its documented plugin folder name."""
        value = getattr(c.Meltano.PluginType, member)
        tests.tm.that(value, is_=StrEnum)
        tests.tm.that(value, eq=expected)

    @staticmethod
    def test_plugin_type_members_are_unique() -> None:
        """PluginType values form a distinct, collision-free set."""
        values = [member.value for member in c.Meltano.PluginType]
        tests.tm.that(len(values), eq=len(set(values)))

    @staticmethod
    def test_plugin_type_enum_is_immutable() -> None:
        """PluginType members cannot be reassigned through the public enum."""
        tests.tm.rejects_assignment(
            c.Meltano.PluginType,
            "EXTRACTORS",
            "mutated",
            expected=(AttributeError, TypeError),
        )
