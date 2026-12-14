"""FLEXT Meltano pipeline manager - handlers for pipeline CLI commands.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
import signal
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from flext_cli import cli as flext_cli

import flext_meltano
from flext_meltano import FlextMeltanoServiceBase, FlextMeltanoSettings, services, t

if TYPE_CHECKING:
    from flext_meltano import p


class FlextMeltanoPipelineManager(FlextMeltanoServiceBase):
    """Pipeline manager for FLEXT Meltano CLI."""

    def __init__(self, settings: FlextMeltanoSettings | None = None) -> None:
        """Initialize the pipeline manager with an optional settings snapshot."""
        resolved_settings = (
            settings if settings is not None else type(self).fetch_fresh_settings()
        )
        super().__init__(
            runtime_settings=resolved_settings,
            service_name="FlextMeltanoPipelineManager",
        )

    @classmethod
    def fetch_fresh_settings(cls) -> FlextMeltanoSettings:
        """Build one fresh settings snapshot for pipeline command handling.

        Returns:
            The resulting ``FlextMeltanoSettings``.

        """
        process_environment = flext_meltano.u.resolve_process_environment()
        configured_root = process_environment.get(
            flext_meltano.c.Meltano.CLI_DEFAULT_PIPELINES_ROOT_ENV,
        )
        if configured_root is None:
            with FlextMeltanoSettings.singleton_disabled():
                return FlextMeltanoSettings()
        return FlextMeltanoSettings.model_validate({
            "Meltano": {
                flext_meltano.c.Meltano.CLI_DEFAULT_PIPELINES_ROOT_ENV: configured_root
            },
        })

    def _pipelines_root(self) -> Path:
        # mro-wkii.17 (codex): use the validated snapshot injected at the CLI
        # boundary; the module singleton may predate an external env change.
        runtime_settings = self.runtime_settings
        if not isinstance(runtime_settings, FlextMeltanoSettings):
            msg = "Pipeline manager requires FlextMeltanoSettings"
            raise TypeError(msg)
        return Path(runtime_settings.Meltano.pipelines_dir)

    def _pipeline_dir(self, pipeline_name: str) -> Path:
        return self._pipelines_root() / pipeline_name

    def _config_path(self, pipeline_name: str) -> Path:
        return Path(
            self._pipeline_dir(pipeline_name),
            flext_meltano.c.Meltano.CLI_DEFAULT_PIPELINE_CONFIG_FILE,
        )

    def _pid_path(self, pipeline_name: str) -> Path:
        return Path(
            self._pipeline_dir(pipeline_name),
            flext_meltano.c.Meltano.CLI_DEFAULT_PIPELINE_PID_FILE,
        )

    @staticmethod
    def _normalize_pipeline_name(pipeline_name: str) -> p.Result[str]:
        normalized_name = pipeline_name.strip()
        if not normalized_name:
            return flext_meltano.e.fail_validation(
                "pipeline name", result_type=flext_meltano.r[str]
            )
        return flext_meltano.r[str].ok(normalized_name)

    def _load_pipeline_config(self, pipeline_name: str) -> p.Result[t.JsonMapping]:
        config_result = flext_cli.read_json_file(self._config_path(pipeline_name))
        if config_result.failure:
            return flext_meltano.r[t.JsonMapping].from_failure(config_result)
        try:
            config_mapping = (
                flext_meltano.m.Meltano.ConfigMappingPayload.model_validate({
                    "values": config_result.value,
                })
            )
        except ValueError as exc:
            return flext_meltano.e.fail_validation(
                "pipeline configuration JSON",
                error=exc,
                result_type=flext_meltano.r[t.JsonMapping],
            )
        return flext_meltano.r[t.JsonMapping].ok(config_mapping.values)

    def _pipeline_command(
        self,
        pipeline_name: str,
        args: Sequence[str] | None = None,
    ) -> p.Result[Sequence[str]]:
        config_result = self._load_pipeline_config(pipeline_name)
        if config_result.failure:
            return flext_meltano.r[Sequence[str]].from_failure(config_result)
        command_value = config_result.value.get(flext_meltano.c.HandlerMode.COMMAND)
        if not isinstance(command_value, flext_meltano.c.SEQUENCE_PAIR_TYPES):
            return flext_meltano.r[Sequence[str]].fail(
                "Pipeline execution not configured"
            )
        command = flext_meltano.m.Meltano.StringListValue.model_validate({
            "items": command_value,
        }).items
        return flext_meltano.r[Sequence[str]].ok([
            *command,
            *(list(args) if args is not None else []),
        ])

    def _read_pid(self, pipeline_name: str) -> p.Result[int]:
        pid_result = flext_cli.read_text_file(self._pid_path(pipeline_name))
        if pid_result.failure:
            return flext_meltano.r[int].from_failure(pid_result)
        try:
            pid_value = int(pid_result.value.strip())
        except ValueError as exc:
            return flext_meltano.e.fail_validation(
                "pipeline pid", error=exc, result_type=flext_meltano.r[int]
            )
        return flext_meltano.r[int].ok(pid_value)

    @staticmethod
    def _signal_process(pid_value: int, sig: int) -> bool:
        """Send one POSIX signal to a pid, tolerating only ESRCH.

        Single owner for every ``os.kill`` call this manager makes: signal 0
        probes liveness, ``SIGTERM`` requests termination. ESRCH ("no such
        process") means the process is already gone and is reported as such;
        any other OSError (e.g. EPERM — the process exists but is owned by
        another user) is a genuine failure and propagates.

        Returns:
            The resulting ``bool``.

        Raises:
            OSError: If a ``OSError`` is caught.

        """
        try:
            os.kill(pid_value, sig)
        except OSError as exc:
            if exc.errno == errno.ESRCH:
                return False
            raise
        return True

    @staticmethod
    def _process_running(pid_value: int) -> bool:
        """Return whether ``pid_value`` currently identifies a live process."""
        return FlextMeltanoPipelineManager._signal_process(pid_value, 0)

    def create_pipeline(
        self,
        pipeline_name: str,
        config_payload: t.JsonMapping | None,
    ) -> p.Result[str]:
        """Create and persist a named pipeline configuration.

        Returns:
            The resulting ``p.Result[str]``.

        """
        name_result = self._normalize_pipeline_name(pipeline_name)
        if name_result.failure:
            return flext_meltano.r[str].from_failure(name_result)
        if config_payload is None:
            return flext_meltano.r[str].fail("Pipeline creation not configured")
        try:
            config_mapping = (
                flext_meltano.m.Meltano.ConfigMappingPayload.model_validate({
                    "values": config_payload,
                })
            )
        except ValueError as exc:
            return flext_meltano.e.fail_validation(
                "pipeline configuration JSON",
                error=exc,
                result_type=flext_meltano.r[str],
            )
        ensure_result = flext_meltano.u.Cli.ensure_dir(
            self._pipeline_dir(name_result.value),
        )
        if ensure_result.failure:
            return flext_meltano.r[str].from_failure(ensure_result)
        write_result = flext_cli.write_json_file(
            self._config_path(name_result.value),
            config_mapping.values,
        )
        if write_result.failure:
            return flext_meltano.r[str].from_failure(write_result)
        return flext_meltano.r[str].ok(name_result.value)

    def execute_pipeline(
        self,
        pipeline_name: str,
        args: Sequence[str] | None = None,
    ) -> p.Result[str]:
        """Execute a named pipeline using the persisted command definition.

        Returns:
            The resulting ``p.Result[str]``.

        """
        name_result = self._normalize_pipeline_name(pipeline_name)
        if name_result.failure:
            return flext_meltano.r[str].from_failure(name_result)
        command_result = self._pipeline_command(name_result.value, args)
        if command_result.failure:
            return flext_meltano.r[str].from_failure(command_result)
        execution_result = services.FlextMeltanoExecutor(
            runtime_settings=flext_meltano.settings,
        ).execute_meltano_command(command_result.value)
        if execution_result.failure:
            return flext_meltano.r[str].from_failure(execution_result)
        if not execution_result.value.success:
            return flext_meltano.r[str].fail(
                execution_result.value.error
                or execution_result.value.output
                or "Pipeline execution failed",
            )
        return flext_meltano.r[str].ok(execution_result.value.output)

    def list_pipelines(self) -> p.Result[Sequence[str]]:
        """List all persisted pipeline names.

        Returns:
            The resulting ``p.Result[Sequence[str]]``.

        """
        return flext_cli.list_directory_names(self._pipelines_root())

    def fetch_pipeline_status(self, pipeline_name: str) -> p.Result[str]:
        """Return the current status of a named pipeline."""
        name_result = self._normalize_pipeline_name(pipeline_name)
        if name_result.failure:
            return flext_meltano.r[str].from_failure(name_result)
        pid_path = self._pid_path(name_result.value)
        if not pid_path.exists():
            return flext_meltano.r[str].ok("stopped")
        pid_result = self._read_pid(name_result.value)
        if pid_result.failure:
            return flext_meltano.r[str].from_failure(pid_result)
        if self._process_running(pid_result.value):
            return flext_meltano.r[str].ok("running")
        _ = flext_cli.delete_path(pid_path)
        return flext_meltano.r[str].ok("stopped")

    def stop_pipeline(self, pipeline_name: str) -> p.Result[str]:
        """Stop a named pipeline and remove its persisted pid file.

        Returns:
            The resulting ``p.Result[str]``.

        """
        name_result = self._normalize_pipeline_name(pipeline_name)
        if name_result.failure:
            return flext_meltano.r[str].from_failure(name_result)
        pid_path = self._pid_path(name_result.value)
        if not pid_path.exists():
            return flext_meltano.r[str].ok("stopped")
        pid_result = self._read_pid(name_result.value)
        if pid_result.success and self._process_running(pid_result.value):
            self._signal_process(pid_result.value, signal.SIGTERM)
        delete_result = flext_cli.delete_path(pid_path)
        if delete_result.failure and pid_path.exists():
            return flext_meltano.r[str].fail(
                delete_result.error or "Unable to delete pipeline pid"
            )
        return flext_meltano.r[str].ok("stopped")

    def delete_pipeline(self, pipeline_name: str) -> p.Result[str]:
        """Delete a named pipeline and its persisted artifacts.

        Returns:
            The resulting ``p.Result[str]``.

        """
        name_result = self._normalize_pipeline_name(pipeline_name)
        if name_result.failure:
            return flext_meltano.r[str].from_failure(name_result)
        pipeline_dir = self._pipeline_dir(name_result.value)
        if not pipeline_dir.exists():
            return flext_meltano.r[str].ok(name_result.value)
        delete_result = flext_cli.delete_path(pipeline_dir)
        if delete_result.failure:
            return flext_meltano.r[str].from_failure(delete_result)
        return flext_meltano.r[str].ok(name_result.value)


__all__: list[str] = ["FlextMeltanoPipelineManager"]
