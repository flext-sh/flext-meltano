"""Behavioral tests for the declared sink factory of the target service base.

Drives the public ``FlextMeltanoTargetServiceBase`` surface through the runnable
example target of the ``examples`` tier: sinks come from ``sink_factory``, are
reused per stream, receive records and drain on flush. The drained position goes
to standard output only after every sink stored the records before it (ADR-006).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
from typing import TYPE_CHECKING, ClassVar, override

import examples
import pytest

import tests

if TYPE_CHECKING:
    from tests import p, t

_SCHEMA = '{"type":"SCHEMA","stream":"orders","schema":{},"key_properties":["id"]}'
_RECORD = '{"type":"RECORD","stream":"orders","record":{"id":"order-1"}}'
_FIRST_STATE = '{"type":"STATE","value":{"bookmarks":{"orders":1}}}'
_LAST_STATE = '{"type":"STATE","value":{"bookmarks":{"orders":2}}}'


class _SecondBatchFailsSink(examples.ExamplesFlextMeltanoTargetSink):
    """Sink whose store works once and then fails, like a dropped connection."""

    @override
    def process_batch(self, context: t.Meltano.MutableContainerValueMapping) -> None:
        if self.drained:
            msg = "store unavailable"
            raise OSError(msg)


class _SecondBatchFailsTarget(examples.ExamplesFlextMeltanoTargetService):
    """Example target bound to the sink that fails on its second batch."""

    sink_factory: ClassVar[p.Meltano.SinkFactory] = _SecondBatchFailsSink


def _feed(monkeypatch: pytest.MonkeyPatch, *lines: str) -> None:
    """Put Singer lines on the standard input the target reads."""
    monkeypatch.setattr("sys.stdin", io.StringIO("\n".join(lines) + "\n"))


class TestsFlextMeltanoTargetServiceBase:
    """Validate the sink lifecycle the base runs over the declared factory."""

    @staticmethod
    def test_declared_factory_builds_one_sink_per_stream() -> None:
        """The base builds the sink through sink_factory and reuses it per stream."""
        service = examples.ExamplesFlextMeltanoTargetService()
        first = service.fetch_or_create_sink("orders", {"properties": {}})
        again = service.fetch_or_create_sink("orders", {"properties": {}})
        other = service.fetch_or_create_sink("items", {"properties": {}})

        tests.tm.ok(first)
        tests.tm.ok(again)
        tests.tm.ok(other)
        tests.tm.that(first.value, is_=examples.ExamplesFlextMeltanoTargetSink)
        tests.tm.that(again.value is first.value, eq=True)
        tests.tm.that(other.value is first.value, eq=False)

    @staticmethod
    def test_records_reach_the_stream_sink_and_flush_drains_it() -> None:
        """process_record routes into the stream sink; flush marks it drained."""
        service = examples.ExamplesFlextMeltanoTargetService()
        record = {"id": "order-1"}

        tests.tm.ok(service.process_record("orders", record, {"properties": {}}))
        tests.tm.ok(service.flush())

        sink = service.fetch_or_create_sink("orders", {"properties": {}}).value
        tests.tm.that(sink, is_=examples.ExamplesFlextMeltanoTargetSink)
        if isinstance(sink, examples.ExamplesFlextMeltanoTargetSink):
            tests.tm.that(sink.records, eq=[record])
            tests.tm.that(sink.drained, eq=True)

    @staticmethod
    def test_position_is_written_after_each_stored_batch(
        monkeypatch: pytest.MonkeyPatch,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Standard output carries the value of each STATE and nothing else."""
        _feed(monkeypatch, _SCHEMA, _RECORD, _FIRST_STATE, _RECORD, _LAST_STATE)

        exit_code = examples.ExamplesFlextMeltanoTargetService().cli_main([])

        tests.tm.that(exit_code, eq=0)
        tests.tm.that(
            capsys.readouterr().out.splitlines(),
            eq=['{"bookmarks":{"orders":1}}', '{"bookmarks":{"orders":2}}'],
        )

    @staticmethod
    def test_failed_store_writes_no_later_position(
        monkeypatch: pytest.MonkeyPatch,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """A failed store keeps the last stored position and fails the command."""
        _feed(monkeypatch, _SCHEMA, _RECORD, _FIRST_STATE, _RECORD, _LAST_STATE)

        with pytest.raises(SystemExit) as failure:
            _SecondBatchFailsTarget().cli_main([])

        tests.tm.that(failure.value.code, eq=1)
        tests.tm.that(
            capsys.readouterr().out.splitlines(),
            eq=['{"bookmarks":{"orders":1}}'],
        )

    @staticmethod
    def test_no_position_without_a_state_message(
        monkeypatch: pytest.MonkeyPatch,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """A run without STATE stores its records and writes nothing."""
        _feed(monkeypatch, _SCHEMA, _RECORD)

        tests.tm.that(examples.ExamplesFlextMeltanoTargetService().cli_main([]), eq=0)
        tests.tm.that(capsys.readouterr().out, eq="")
