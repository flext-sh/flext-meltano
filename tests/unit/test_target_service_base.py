"""Behavior of the target command that every FLEXT target inherits.

Drives ``cli_main`` through the runnable example target of the ``examples`` tier,
which stores its records in files. The position goes to standard output only after
every sink stored the records before it (ADR-006).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_infra import FlextInfraTestRunner

from examples import ExamplesFlextMeltanoTargetService
from tests import tm, u

if TYPE_CHECKING:
    from pathlib import Path

    from tests import p

_SCHEMA = '{"type":"SCHEMA","stream":"orders","schema":{},"key_properties":["id"]}'
_CHANGED = '{"type":"SCHEMA","stream":"orders","schema":{},"key_properties":["no"]}'
_RECORD = '{"type":"RECORD","stream":"orders","record":{"id":"1"}}'
_FIRST = '{"type":"STATE","value":{"orders":1}}'
_LAST = '{"type":"STATE","value":{"orders":2}}'


def _run(directory: Path, *lines: str) -> p.Cli.CommandOutput:
    """Run the example target over Singer lines, configured by a file.

    Returns:
        The captured output of the command.

    """
    config = directory / "config.json"
    config.write_text(u.Cli.json_dumps({"directory": str(directory)}).unwrap(), "utf-8")
    return u.Tests.cli_in_process(
        ExamplesFlextMeltanoTargetService().cli_main,
        ["--config", str(config)],
        stdin="\n".join(lines),
    )


class TestsFlextMeltanoTargetServiceBase:
    """The base stores what it receives, returns the position, or fails."""

    @staticmethod
    def test_each_position_follows_its_stored_records(tmp_path: Path) -> None:
        """Standard output has only positions; a repeated SCHEMA keeps the records."""
        output = _run(tmp_path, _SCHEMA, _RECORD, _FIRST, _SCHEMA, _RECORD, _LAST)

        tm.that(output.exit_code, eq=0)
        tm.that(output.stdout.splitlines(), eq=['{"orders":1}', '{"orders":2}'])
        tm.that(
            (tmp_path / "orders").read_text("utf-8").splitlines(), eq=['{"id":"1"}'] * 2
        )

    @staticmethod
    def test_records_after_the_last_state_are_stored(tmp_path: Path) -> None:
        """The end of the input stores the pending records and moves no position."""
        output = _run(tmp_path, _SCHEMA, _RECORD)

        tm.that(output.exit_code, eq=0)
        tm.that(output.stdout, eq="")
        tm.that((tmp_path / "orders").read_text("utf-8"), eq='{"id":"1"}\n')

    @staticmethod
    def test_a_failed_store_returns_no_position(tmp_path: Path) -> None:
        """A destination that cannot be written fails the command."""
        (tmp_path / "orders").mkdir()

        output = _run(tmp_path, _SCHEMA, _RECORD, _FIRST)

        tm.that(output.exit_code, eq=1)
        tm.that(output.stdout, eq="")
        tm.that(output.stderr, has="orders")

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("lines", "reason"),
        [
            ((_RECORD,), "came before its SCHEMA"),
            ((_SCHEMA, _CHANGED), "changed during the run"),
            ((_SCHEMA, '{"type":"BATCH","stream":"orders"}'), "unsupported"),
            (("[]",), "must be a JSON object"),
            (("not json",), "Stdin processing"),
        ],
    )
    def test_input_that_would_lose_records_fails(
        tmp_path: Path, lines: tuple[str, ...], reason: str
    ) -> None:
        """No message is dropped in silence, and no later position goes out."""
        output = _run(tmp_path, *lines, _LAST)

        tm.that(output.exit_code, eq=1)
        tm.that(output.stdout, eq="")
        tm.that(output.stderr, has=reason)

    @staticmethod
    def test_a_missing_configuration_file_fails(tmp_path: Path) -> None:
        """The command never falls back to defaults when the file is absent."""
        output = u.Tests.cli_in_process(
            ExamplesFlextMeltanoTargetService().cli_main,
            ["--config", str(tmp_path / "absent.json")],
        )

        tm.that(output.exit_code, eq=1)
        tm.that(output.stderr, has="absent.json")
