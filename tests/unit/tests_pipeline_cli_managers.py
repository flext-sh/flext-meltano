"""Real-execution tests for the Meltano pipeline CLI commands.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import multiprocessing
import os
import time
from typing import TYPE_CHECKING

import flext_infra
from flext_cli import cli as flext_cli

import tests
from flext_meltano import FlextMeltanoCli
from tests import u

if TYPE_CHECKING:
    from multiprocessing.process import BaseProcess
    from pathlib import Path

    from tests import p, t


class TestsFlextMeltanoPipelineCliManagers:
    """Exercise pipeline lifecycle commands through the model-driven CLI."""

    @staticmethod
    def _create_pipeline(
        meltano_cli: FlextMeltanoCli,
        pipeline_name: str,
        config_json: str,
        capsys: t.Tests.CaptureFixture[str],
    ) -> p.Result[bool]:
        """Create a pipeline through the real CLI, draining captured output.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        result = meltano_cli.run([
            tests.c.Meltano.CliCommand.PIPELINE,
            tests.c.Meltano.PipelineCommand.CREATE,
            "--pipeline-name",
            pipeline_name,
            "--config-json",
            config_json,
        ])
        capsys.readouterr()
        return result

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def meltano_cli() -> FlextMeltanoCli:
        """Provide the public CLI facade used by every command scenario.

        Returns:
            The resulting ``FlextMeltanoCli``.

        """
        # mro-wkii.17 (codex): tests exercise the public Result boundary, never
        # the private framework runner or application object.
        return FlextMeltanoCli()

    @staticmethod
    def _activate_pipelines_root(tmp_path: Path) -> str | None:
        previous_root = os.environ.get(tests.c.Meltano.CLI_DEFAULT_PIPELINES_ROOT_ENV)
        os.environ[tests.c.Meltano.CLI_DEFAULT_PIPELINES_ROOT_ENV] = str(
            tmp_path / "pipelines",
        )
        return previous_root

    @staticmethod
    def _restore_pipelines_root(previous_root: str | None) -> None:
        if previous_root is None:
            os.environ.pop(tests.c.Meltano.CLI_DEFAULT_PIPELINES_ROOT_ENV, None)
            return
        os.environ[tests.c.Meltano.CLI_DEFAULT_PIPELINES_ROOT_ENV] = previous_root

    @staticmethod
    def _spawn_sleep_process() -> BaseProcess:
        process = multiprocessing.get_context("spawn").Process(
            target=time.sleep,
            args=(30,),
        )
        process.start()
        deadline = time.monotonic() + 5
        while not process.is_alive() and time.monotonic() < deadline:
            time.sleep(0.01)
        return process

    @staticmethod
    def _stop_process(process: BaseProcess) -> None:
        if not process.is_alive():
            return
        process.terminate()
        process.join(timeout=5)
        if process.is_alive():
            process.kill()
            process.join(timeout=5)

    @staticmethod
    def test_pipeline_help_request_lists_subcommands(
        meltano_cli: FlextMeltanoCli,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Pipeline help exposes the model-driven subcommands."""
        result = meltano_cli.run([
            tests.c.Meltano.CliCommand.PIPELINE,
            tests.c.Meltano.CMD_HELP_OPTION,
        ])
        output = capsys.readouterr().out

        tests.tm.ok(result)
        tests.tm.that(output, has=tests.c.Meltano.PipelineCommand.CREATE)
        tests.tm.that(output, has=tests.c.Meltano.PipelineCommand.RUN)
        tests.tm.that(output, has=tests.c.Meltano.PipelineCommand.LIST)
        tests.tm.that(output, has=tests.c.Meltano.PipelineCommand.STATUS)
        tests.tm.that(output, has=tests.c.Meltano.PipelineCommand.STOP)
        tests.tm.that(output, has=tests.c.Meltano.PipelineCommand.DELETE)

    def test_pipeline_create_list_run_and_delete_use_real_storage(
        self,
        capsys: t.Tests.CaptureFixture[str],
        tmp_path: Path,
    ) -> None:
        """Pipeline lifecycle commands persist and execute through real helpers."""
        previous_root = self._activate_pipelines_root(tmp_path)
        meltano_cli = FlextMeltanoCli()
        pipeline_name = "daily-pipeline"
        config_json_result = u.Cli.json_dumps({tests.c.HandlerMode.COMMAND: ["help"]})
        config_path = (
            tmp_path
            / "pipelines"
            / pipeline_name
            / tests.c.Meltano.CLI_DEFAULT_PIPELINE_CONFIG_FILE
        )

        try:
            tests.tm.ok(config_json_result)
            create_result = self._create_pipeline(
                meltano_cli,
                pipeline_name,
                config_json_result.value,
                capsys,
            )
            list_result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.LIST,
            ])
            list_output = capsys.readouterr().out
            status_result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.STATUS,
                "--pipeline-name",
                pipeline_name,
            ])
            status_output = capsys.readouterr().out
            run_result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.RUN,
                "--pipeline-name",
                pipeline_name,
            ])
            run_output = capsys.readouterr().out
            stored_result = flext_cli.read_json_file(config_path)
            delete_result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.DELETE,
                "--pipeline-name",
                pipeline_name,
            ])
            capsys.readouterr()
        finally:
            self._restore_pipelines_root(previous_root)

        tests.tm.ok(create_result)
        tests.tm.ok(list_result)
        tests.tm.ok(status_result)
        tests.tm.ok(run_result)
        tests.tm.ok(stored_result)
        tests.tm.ok(delete_result)

        stored_payload = tests.m.Meltano.ConfigMappingPayload.model_validate({
            "values": stored_result.value,
        })

        tests.tm.that(list_output, has=pipeline_name)
        tests.tm.that(status_output, has="stopped")
        tests.tm.that(run_output.lower(), has="usage:")
        tests.tm.that(stored_payload.values, eq={tests.c.HandlerMode.COMMAND: ["help"]})
        tests.tm.fail((tmp_path / "pipelines" / pipeline_name).exists())

    def test_pipeline_create_requires_runtime_configuration(
        self,
        capsys: t.Tests.CaptureFixture[str],
        tmp_path: Path,
    ) -> None:
        """Pipeline creation without JSON config fails on the real handler path."""
        previous_root = self._activate_pipelines_root(tmp_path)
        meltano_cli = FlextMeltanoCli()

        try:
            result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.CREATE,
                "--pipeline-name",
                "missing-config",
            ])
            output = capsys.readouterr().out
        finally:
            self._restore_pipelines_root(previous_root)

        tests.tm.fail(result, has="not configured")
        tests.tm.that(output, has="not configured")

    def test_pipeline_status_and_stop_use_real_pid_files(
        self,
        capsys: t.Tests.CaptureFixture[str],
        tmp_path: Path,
    ) -> None:
        """Status and stop commands inspect a real background process pid file."""
        previous_root = self._activate_pipelines_root(tmp_path)
        meltano_cli = FlextMeltanoCli()
        pipeline_name = "status-pipeline"
        config_json_result = u.Cli.json_dumps({tests.c.HandlerMode.COMMAND: ["help"]})
        pid_path = (
            tmp_path
            / "pipelines"
            / pipeline_name
            / tests.c.Meltano.CLI_DEFAULT_PIPELINE_PID_FILE
        )
        process = self._spawn_sleep_process()

        try:
            tests.tm.ok(config_json_result)
            create_result = self._create_pipeline(
                meltano_cli,
                pipeline_name,
                config_json_result.value,
                capsys,
            )
            tests.tm.ok(create_result)

            ensure_pid_dir_result = u.Cli.ensure_dir(pid_path.parent)
            tests.tm.ok(ensure_pid_dir_result)
            write_pid_result = u.Cli.files_write_text(pid_path, str(process.pid))
            tests.tm.ok(write_pid_result)

            running_result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.STATUS,
                "--pipeline-name",
                pipeline_name,
            ])
            running_output = capsys.readouterr().out
            stop_result = meltano_cli.run([
                tests.c.Meltano.CliCommand.PIPELINE,
                tests.c.Meltano.PipelineCommand.STOP,
                "--pipeline-name",
                pipeline_name,
            ])
            stop_output = capsys.readouterr().out
        finally:
            self._stop_process(process)
            self._restore_pipelines_root(previous_root)

        tests.tm.ok(running_result)
        tests.tm.ok(stop_result)
        tests.tm.that(running_output, has="running")
        tests.tm.that(stop_output, has="stopped")
        tests.tm.fail(pid_path.exists())
