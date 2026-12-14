"""Behavioral tests for FlextMeltanoExecutionResult module.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import TYPE_CHECKING

import flext_infra

import tests
from tests import c, m

if TYPE_CHECKING:
    from tests import p


class TestsFlextMeltanoExecutionResult:
    """Behavioral contract of ``m.Meltano.CommandExecutionResult``."""

    _ISO_TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")

    _ExecutionResultCase = tuple[Sequence[str], bool, int, str, str, float]

    class ExecutionResultJsonFixture(m.BaseModel):
        """Fixture model mirroring the ``CommandExecutionResult`` JSON shape."""

        command: list[str]
        success: bool
        exit_code: int
        output: str
        error: str
        execution_time: float
        timestamp: str

    @staticmethod
    def _build_result(
        case: TestsFlextMeltanoExecutionResult._ExecutionResultCase,
    ) -> p.Meltano.CommandExecutionResult:
        """Construct the public result from one parametrized case tuple.

        Returns:
            The resulting ``m.Meltano.CommandExecutionResult``.

        """
        command, success, exit_code, output, error, execution_time = case
        return m.Meltano.CommandExecutionResult(
            command=command,
            success=success,
            exit_code=exit_code,
            output=output,
            error=error,
            execution_time=execution_time,
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "case",
        [
            (
                ["meltano", "run", "tap-postgres", "target-csv"],
                True,
                0,
                "Successfully executed",
                "",
                1.5,
            ),
            (
                ["meltano", "run", "invalid-plugin"],
                False,
                1,
                "",
                "Plugin not found",
                0.5,
            ),
            ([], False, -1, "", "No command provided", 0.0),
        ],
    )
    def test_public_fields_reflect_constructor_arguments(
        case: TestsFlextMeltanoExecutionResult._ExecutionResultCase,
    ) -> None:
        """Public fields expose exactly the values supplied at construction."""
        command, success, exit_code, output, error, execution_time = case
        result = TestsFlextMeltanoExecutionResult._build_result(case)
        tests.tm.that(list(result.command), eq=list(command))
        tests.tm.that(result.success, eq=success)
        tests.tm.that(result.exit_code, eq=exit_code)
        tests.tm.that(result.output, eq=output)
        tests.tm.that(result.error, eq=error)
        tests.tm.that(abs(result.execution_time - execution_time), lt=1e-9)

    @staticmethod
    def test_timestamp_is_populated_iso_string() -> None:
        """The computed ``timestamp`` field is a non-empty ISO-8601 string."""
        result = m.Meltano.CommandExecutionResult(
            command=["meltano", "version"],
            success=True,
            exit_code=0,
            output="meltano, version 1.0.0",
            error="",
            execution_time=0.2,
        )
        tests.tm.that(
            result.timestamp,
            match=TestsFlextMeltanoExecutionResult._ISO_TIMESTAMP.pattern,
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "case",
        [
            (
                ["meltano", "invoke", "tap-postgres", "discover"],
                True,
                0,
                '{"streams": []}',
                "",
                2.0,
            ),
            (
                ["meltano", "settings", "invalid-plugin"],
                False,
                2,
                "",
                "Configuration error: invalid settings",
                0.3,
            ),
            (
                ["meltano", "run", "--full-refresh", "tap-postgres", "target-csv"],
                True,
                0,
                "Pipeline completed successfully",
                "",
                5.5,
            ),
        ],
    )
    def test_model_dump_json_round_trips_through_public_schema(
        case: TestsFlextMeltanoExecutionResult._ExecutionResultCase,
    ) -> None:
        """Serialized JSON validates back into the documented public shape."""
        command, success, exit_code, output, error, execution_time = case
        result = TestsFlextMeltanoExecutionResult._build_result(case)
        json_str = result.model_dump_json()
        fixture = TestsFlextMeltanoExecutionResult.ExecutionResultJsonFixture
        parsed = fixture.model_validate_json(json_str)
        tests.tm.that(list(parsed.command), eq=list(command))
        tests.tm.that(parsed.success, eq=success)
        tests.tm.that(parsed.exit_code, eq=exit_code)
        tests.tm.that(parsed.output, eq=output)
        tests.tm.that(parsed.error, eq=error)
        tests.tm.that(abs(parsed.execution_time - execution_time), lt=1e-9)
        tests.tm.that(
            parsed.timestamp,
            match=TestsFlextMeltanoExecutionResult._ISO_TIMESTAMP.pattern,
        )

    @staticmethod
    def test_special_characters_survive_serialization() -> None:
        """Newlines and quotes in output/error are preserved verbatim."""
        error = (
            "Error: Connection failed to host 'localhost:5432'\nCheck your credentials!"
        )
        result = m.Meltano.CommandExecutionResult(
            command=["meltano", "run", "tap-postgres"],
            success=False,
            exit_code=1,
            output="",
            error=error,
            execution_time=1.2,
        )
        result_dict = result.model_dump()
        tests.tm.that(result_dict["error"], eq=error)
        tests.tm.that(
            result_dict[c.HandlerMode.COMMAND], eq=["meltano", "run", "tap-postgres"]
        )
        tests.tm.fail(result_dict["success"])

    @staticmethod
    def test_negative_execution_time_is_rejected() -> None:
        """The non-negative execution-time invariant is enforced on construction."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(m.ValidationError):
            m.Meltano.CommandExecutionResult(
                command=["meltano", "run"],
                success=True,
                exit_code=0,
                output="",
                error="",
                execution_time=-1.0,
            )
