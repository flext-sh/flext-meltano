"""Behavior contract for the canonical dbt connection profile protocol.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

import tests
from tests import FlextMeltanoDbtServiceBase, m, p

if TYPE_CHECKING:
    from tests import t


class TestsFlextMeltanoDbtConnectionProfile:
    """Behavior contract of ``p.Meltano.DbtConnectionProfile``."""

    class ProfileModelFixture(m.Value):
        """Fixture model for the ``FlextMeltanoProfile`` behavior contract."""

        type: str = m.Field(description="Dbt adapter type")
        project: str = m.Field(description="Dbt project name")

    @staticmethod
    def _accept_profile(
        profile: p.Meltano.DbtConnectionProfile,
    ) -> p.Meltano.DbtConnectionProfile:
        """Accept one typed profile through the protocol boundary.

        Returns:
            The resulting ``p.Meltano.DbtConnectionProfile``.

        """
        return profile

    @staticmethod
    def test_dbt_connection_profile_accepts_typed_serializable_model() -> None:
        """Test dbt connection profile accepts typed serializable model."""
        profile = TestsFlextMeltanoDbtConnectionProfile.ProfileModelFixture(
            type="test",
            project="dbt-test",
        )

        accepted = TestsFlextMeltanoDbtConnectionProfile._accept_profile(profile)

        tests.tm.that(accepted.model_dump(), eq={"type": "test", "project": "dbt-test"})

    class DbtServiceFixture(FlextMeltanoDbtServiceBase):
        """A concrete dbt consumer with a typed profile."""

        @property
        @override
        def connection_profile(self) -> p.Meltano.DbtConnectionProfile:
            """The declared dbt connection profile."""
            return TestsFlextMeltanoDbtConnectionProfile.ProfileModelFixture(
                type="test",
                project="dbt-test",
            )

    @staticmethod
    def test_dbt_cli_help_prints_usage_and_succeeds(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """The consumer console documents its commands without running dbt."""
        service = TestsFlextMeltanoDbtConnectionProfile.DbtServiceFixture()
        for args in ((), ("-h",), ("--help",)):
            tests.tm.that(service.cli_main(args), eq=0)
            captured = capsys.readouterr()
            tests.tm.that(
                captured.out,
                eq="Usage: dbt {run,test,compile,docs} [models ...]\n",
            )
            tests.tm.that(captured.err, eq="")
