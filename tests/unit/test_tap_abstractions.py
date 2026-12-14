"""Test module for flext-meltano.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tempfile
from collections.abc import Mapping

import tests
from flext_meltano import FlextMeltanoAbstractions
from tests import t


class TestsFlextMeltanoAbstractionsComplete:
    """Complete test suite for FlextMeltanoAbstractions."""

    tap_abstractions: FlextMeltanoAbstractions

    def setup_method(self) -> None:
        """Set up the abstractions under test for each test."""
        self.tap_abstractions = FlextMeltanoAbstractions()

    @staticmethod
    def test_tap_config_validation() -> None:
        """Test m.Meltano.TapConfig Pydantic validation."""
        connection_config: t.HeaderMapping = {
            "host": "localhost",
            "port": 5432,
            "database": "test_db",
        }
        stream_config: Mapping[str, str] = {"users": "selected"}
        config = tests.m.Meltano.TapConfig(
            tap_type="tap-postgres",
            connection_config=connection_config,
            stream_config=stream_config,
            tap_version="v1.2.0",
        )
        tests.tm.that(config.tap_type, eq="tap-postgres")
        tests.tm.that(config.tap_version, eq="v1.2.0")
        tests.tm.that(config.stream_config, has="users")

    @staticmethod
    def test_stream_definition_validation() -> None:
        """Test m.Meltano.StreamDefinition Pydantic validation using flext_tests."""
        stream_schema: t.FlatContainerMapping = {
            "type": "t.NormalizedValue",
            "properties": {"id": {"type": "integer"}, "name": {"type": "string"}},
        }
        stream_def = tests.m.Meltano.StreamDefinition(
            stream_name="users",
            stream_schema=stream_schema,
            source_type="tap-postgres",
            status="discovered",
            records_extracted=42,
        )
        tests.tm.that(stream_def.stream_name, eq="users")
        tests.tm.that(stream_def.source_type, eq="tap-postgres")
        tests.tm.that(stream_def.records_extracted, eq=42)

    @staticmethod
    def test_tap_instance_validation() -> None:
        """Test m.Meltano.TapInstance Pydantic validation using flext_tests."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config = tests.m.Meltano.TapConfig(
                tap_type="tap-csv",
                connection_config={"file_path": f"{temp_dir}/data.csv"},
            )
            tap_instance = tests.m.Meltano.TapInstance.model_validate({
                "tap_type": "tap-csv",
                "settings": config,
                "tap_id": "tap_csv_123",
                "status": "initialized",
                "streams": [
                    tests.m.Meltano.StreamInfo(
                        stream_name="test_stream",
                        stream_schema={},
                        stream_created_at="2025-01-01T00:00:00Z",
                    ),
                ],
            })
            tests.tm.that(tap_instance.tap_type, eq="tap-csv")
            tests.tm.that(tap_instance.tap_id, eq="tap_csv_123")
            tests.tm.that(len(tap_instance.streams), eq=1)

    @staticmethod
    def test_tap_abstractions_initialization() -> None:
        """Test FlextMeltanoAbstractions initialization."""
        tap_abs = FlextMeltanoAbstractions()
        tests.tm.not_none(tap_abs)
        tests.tm.that(tap_abs.service_name, eq="FlextMeltanoAbstractions")

    @staticmethod
    def test_tap_abstractions_error_handling() -> None:
        """Test tap abstractions error handling."""
        timeout_error = TimeoutError("Connection timed out")
        tests.tm.that(timeout_error, is_=Exception)
        validation_error = tests.c.ValidationError.from_exception_data(
            title="Validation Error",
            line_errors=[],
        )
        tests.tm.that(validation_error, is_=Exception)

    def test_execute_returns_config_status(self) -> None:
        """Test execute returns configuration status dict."""
        result = self.tap_abstractions.execute()
        tests.tm.that(result, is_=tests.r)
        if result.success:
            value = result.value
            tests.tm.ok(isinstance(value, dict))
