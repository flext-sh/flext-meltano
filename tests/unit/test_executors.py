"""Real-execution tests for the Meltano public executor surface.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import flext_meltano
import tests


class TestsFlextMeltanoExecutors:
    """Validate the public executor APIs through real Meltano execution paths."""

    @staticmethod
    def test_discovery_reads_real_project_plugins_without_resolving_parents(
        tmp_path: Path,
    ) -> None:
        """Local discovery reads SDK plugin groups without a Hub or installed plugin."""
        project_root = tmp_path / "discovery-project"
        project_root.mkdir()
        meltanofile = project_root / tests.c.Meltano.PATH_MELTANO_PROJECT_FILE
        tests.u.Cli.yaml_dump(
            meltanofile,
            {"project_id": "discovery-project"},
        ).unwrap()
        executor = flext_meltano.FlextMeltano(
            runtime_settings=flext_meltano.FlextMeltanoSettings.model_validate({
                "Meltano": {"MELTANO_PROJECT_ROOT": str(project_root)},
            }),
        )
        tests.tm.that(
            executor.fetch_project_plugins(_cwd=project_root).unwrap(), empty=True
        )
        plugin_cases = (
            (tests.c.Meltano.PluginType.EXTRACTORS.value, "tap-regression-unresolved"),
            (tests.c.Meltano.PluginType.LOADERS.value, "target-regression-unresolved"),
        )
        configuration = tests.u.Cli.yaml_safe_load(meltanofile).unwrap()
        tests.u.Cli.yaml_dump(
            meltanofile,
            {
                **configuration,
                "plugins": {
                    plugin_type: [{"name": plugin_name}]
                    for plugin_type, plugin_name in plugin_cases
                },
            },
        ).unwrap()

        discovered = executor.fetch_project_plugins(_cwd=project_root).unwrap()
        tests.tm.that(
            {(plugin["type"], plugin["name"]) for plugin in discovered},
            eq=set(plugin_cases),
        )
        tests.tm.that(
            set(executor.discover_installed_plugins().unwrap()),
            eq={plugin_name for _, plugin_name in plugin_cases},
        )
        for plugin_type, plugin_name in plugin_cases:
            filtered = executor.fetch_project_plugins(
                plugin_type=plugin_type,
                _cwd=project_root,
            ).unwrap()
            tests.tm.that([item["name"] for item in filtered], eq=[plugin_name])

    @staticmethod
    def test_executor_initialization() -> None:
        """The public Meltano facade is available as a singleton executor."""
        tests.tm.that(tests.meltano, none=False)

    @staticmethod
    def test_health_and_execute_surfaces() -> None:
        """Health and execute expose stable public payloads."""
        health_result = tests.meltano.health()
        execute_result = tests.meltano.execute()

        tests.tm.ok(health_result)
        tests.tm.ok(execute_result)
        tests.tm.that(health_result.value["health"], eq="OK")
        tests.tm.that(health_result.value["status"], eq="healthy")
        tests.tm.that(
            execute_result.value[tests.c.ContextKey.SERVICE_NAME],
            eq=tests.meltano.service_name,
        )
        tests.tm.that(execute_result.value["status"], eq="active")

    @staticmethod
    def test_fetch_version_and_run_cli_surfaces() -> None:
        """Version lookup and the CLI readiness payload stay available."""
        fetch_result = tests.meltano.fetch_version()
        ready_result = tests.meltano.run_cli()

        tests.tm.ok(fetch_result)
        tests.tm.ok(ready_result)
        tests.tm.that(fetch_result.value, is_=str)
        tests.tm.that(ready_result.value["status"], eq="ready")

    @staticmethod
    def test_execute_meltano_command_normalizes_runtime_commands() -> None:
        """Executor runtime commands normalize both prefixed and unprefixed forms."""
        prefixed_result = tests.meltano.execute_meltano_command(["meltano", "version"])
        unprefixed_result = tests.meltano.execute_meltano_command(["help"])

        tests.tm.ok(prefixed_result)
        tests.tm.ok(unprefixed_result)
        tests.tm.ok(prefixed_result.value.success)
        tests.tm.ok(unprefixed_result.value.success)
        tests.tm.that(prefixed_result.value.command[0], eq="--version")
        tests.tm.that(unprefixed_result.value.command[0], eq="--help")

    @staticmethod
    def test_execute_meltano_command_rejects_empty_command() -> None:
        """Executor runtime commands fail fast on an empty command sequence."""
        result = tests.meltano.execute_meltano_command([])

        tests.tm.fail(result, has="empty")

    @staticmethod
    def test_project_root_property_returns_path() -> None:
        """Executor project_root remains a concrete filesystem path."""
        tests.tm.that(tests.meltano.project_root, is_=Path)

    @staticmethod
    def test_cli_run_version_returns_successful_result() -> None:
        """The public CLI runs the version command and returns a successful result."""
        cli_instance = flext_meltano.FlextMeltanoCli()

        result = cli_instance.run(["version"])

        tests.tm.ok(result)
        tests.tm.ok(result.value)
