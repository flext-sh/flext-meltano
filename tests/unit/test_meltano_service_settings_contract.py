"""Behavioral contract for Meltano service settings resolution.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_infra
from flext_cli import config as cli_config

import flext_meltano
import tests
from flext_meltano import FlextMeltanoConfig

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextMeltanoServiceSettingsContract:
    """Tests for the settings contract of ``FlextMeltanoServiceBase`` services."""

    pytestmark = flext_infra.FlextInfraTestRunner.nodes.mark.unit

    class YamlConfig(FlextMeltanoConfig):
        """Real config subclass consuming the typed SSOT round-trip payload."""

    @staticmethod
    def test_facade_settings_resolve_project_settings() -> None:
        """The public facade resolves the project settings type and SSOT values."""
        tests.tm.that(tests.meltano.settings_type, eq=type(flext_meltano.settings))
        resolved = tests.meltano.settings
        tests.tm.that(resolved, is_=type(flext_meltano.settings))
        tests.tm.that(resolved.model_dump(), eq=flext_meltano.settings.model_dump())

    @staticmethod
    def test_config_has_frozen_per_subclass_identity() -> None:
        """Public config access stays frozen and distinct from upstream settings."""
        current = FlextMeltanoConfig.fetch_global()
        tests.tm.that(current is flext_meltano.config, truth=True)
        tests.tm.that(FlextMeltanoConfig.fetch_global() is current, truth=True)
        tests.tm.that(cli_config is not current, truth=True)
        before = current.model_dump()
        for field_name, value in before.items():
            with flext_infra.FlextInfraTestRunner.nodes.raises(
                tests.m.ValidationError, match="frozen_instance"
            ):
                setattr(current, field_name, value)
        tests.tm.that(current.model_dump(), eq=before)

    @staticmethod
    def test_adjustable_settings_do_not_change_config() -> None:
        """Runtime settings can be adjusted without changing business-rule config."""
        before = flext_meltano.config.model_dump()
        adjusted = flext_meltano.settings.clone(debug=not flext_meltano.settings.debug)
        tests.tm.that(adjusted.debug, eq=not flext_meltano.settings.debug)
        tests.tm.that(adjusted is not flext_meltano.settings, truth=True)
        tests.tm.that(
            FlextMeltanoConfig.fetch_global() is flext_meltano.config, truth=True
        )
        tests.tm.that(flext_meltano.config.model_dump(), eq=before)

    @staticmethod
    def test_config_fetch_global_loads_yaml_roundtrip(tmp_path: Path) -> None:
        """A child config loads YAML independently without changing its parent."""
        owner = TestsFlextMeltanoServiceSettingsContract.YamlConfig
        namespace = flext_meltano.config.Meltano.model_copy(
            update={"lifecycle_probe": "yaml-roundtrip"},
        )
        expected = flext_meltano.config.model_copy(update={"Meltano": namespace})
        tests.tm.ok(
            tests.u.Cli.yaml_dump(
                tmp_path / "roundtrip.yaml",
                {
                    "Meltano": namespace.model_dump(
                        mode="json",
                        include={"lifecycle_probe"},
                    ),
                },
            ),
        )
        prefix = owner.__module__.split(".", 1)[0].upper()
        with tests.u.Tests.env_vars_context({f"{prefix}_CONFIG_DIR": str(tmp_path)}):
            owner.reset_for_testing()
            try:
                loaded = owner.fetch_global()
                tests.tm.that(loaded is owner.fetch_global(), truth=True)
                tests.tm.that(loaded is not flext_meltano.config, truth=True)
                tests.tm.that(loaded.model_dump(), eq=expected.model_dump())
                for field_name, value in loaded.model_dump().items():
                    with flext_infra.FlextInfraTestRunner.nodes.raises(
                        tests.m.ValidationError, match="frozen_instance"
                    ):
                        setattr(loaded, field_name, value)
            finally:
                owner.reset_for_testing()
        tests.tm.that(
            FlextMeltanoConfig.fetch_global() is flext_meltano.config, truth=True
        )
