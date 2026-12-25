"""Base service for FLEXT target consumer projects.

Owns the Singer protocol of a target: command line, message routing, sinks, batches
and the loaded position. Consumer targets declare ``sink_factory`` only.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import TYPE_CHECKING, Annotated, ClassVar, override

from flext_cli import cli

from flext_meltano import FlextMeltanoServiceBase, c, m, p, r, t, u

if TYPE_CHECKING:
    from collections.abc import Sequence


class FlextMeltanoTargetServiceBase(FlextMeltanoServiceBase):
    """Base for all FLEXT target service projects.

    Subclasses declare:
    - ``target_name``: canonical target identifier (e.g. ``"target-oracle"``)
    - ``sink_factory``: the member's stateless ``u.<Namespace>.create_sink``

    A driver overrides nothing here and never reads, writes or logs state. Its sink
    raises when it cannot store a record: a sink that hides a failure makes the next
    run skip those records.
    """

    target_name: Annotated[
        t.NonEmptyStr,
        m.Field(description="Canonical target name (e.g. target-oracle)"),
    ] = "target"

    sink_factory: ClassVar[p.Meltano.SinkFactory]

    _target_config: t.JsonMapping = m.PrivateAttr(
        default_factory=dict[str, t.JsonValue]
    )

    _schemas: MutableMapping[str, p.Meltano.SingerSchemaMessage] = m.PrivateAttr(
        default_factory=dict[str, p.Meltano.SingerSchemaMessage],
    )

    _sinks: MutableMapping[str, p.Meltano.SingerDrainSink] = m.PrivateAttr(
        default_factory=dict[str, p.Meltano.SingerDrainSink],
    )

    # ------------------------------------------------------------------
    # CLI dispatch
    # ------------------------------------------------------------------

    def cli_main(self, args: Sequence[str] | None = None) -> int:
        """Run the target command: ``<target> [--config FILE] < messages``.

        Standard output carries only the loaded positions; a failure goes to standard
        error.

        Args:
            args: Command-line tokens; ``sys.argv[1:]`` when omitted.

        Returns:
            The exit code: 0 stored, 1 failed, 2 wrong usage.

        """
        return cli.run_result_command(
            m.Meltano.TargetLoadInput,
            self.load,
            m.Cli.CommandMetadata(name=self.target_name),
            args=args,
        )

    def load(self, request: p.Meltano.TargetLoadInput) -> p.Result[bool]:
        """Store the Singer messages on standard input.

        Args:
            request: The run options; the settings overrides of the service win over
                the configuration file.

        Returns:
            Success once every record received is stored, or the first failure.

        """
        overrides = self.settings_overrides or {}
        if request.config is None:
            self._target_config = overrides
        else:
            config_result = u.Cli.json_read(request.config)
            if config_result.failure:
                return r[bool].from_failure(config_result)
            self._target_config = {**config_result.value, **overrides}
        return u.Meltano.process_stdin(self).flat_map(lambda _: self.flush())

    # ------------------------------------------------------------------
    # Singer messages
    # ------------------------------------------------------------------

    def handle_schema(self, message: p.Meltano.SingerSchemaMessage) -> p.Result[bool]:
        """Create the sink of a stream; a repeated SCHEMA changes nothing.

        Returns:
            Success, or a failure when the schema of a stream changes in the run.

        """
        known = self._schemas.get(message.stream)
        if known is None:
            self._sinks[message.stream] = type(self).sink_factory(
                stream_name=message.stream,
                schema=message.schema_definition,
                key_properties=message.key_properties,
                target_config=self._target_config,
            )
            self._schemas[message.stream] = message
        elif known != message:
            return r[bool].fail(
                f"the schema of {message.stream} changed during the run"
            )
        return r[bool].ok(value=True)

    def handle_record(self, message: p.Meltano.SingerRecordMessage) -> p.Result[bool]:
        """Give a record to the sink of its stream.

        Returns:
            Success, or a failure when no SCHEMA came before the record.

        """
        sink = self._sinks.get(message.stream)
        if sink is None:
            return r[bool].fail(f"a record of {message.stream} came before its SCHEMA")
        context: t.MutableJsonMapping = {}
        sink.process_record(
            u.json_dict_adapter().validate_python(message.record),
            context,
        )
        return r[bool].ok(value=True)

    def handle_state(self, message: p.Meltano.SingerStateMessage) -> p.Result[bool]:
        """Store every pending batch, then return the position to the runner.

        The runner saves what a target writes to standard output, so the value goes
        out only after every sink stored the records received before it (ADR-006).

        Returns:
            Success once the position is written, or the failure of the store.

        """
        position = self.flush().flat_map(
            lambda _: u.Cli.json_dumps(
                u.json_dict_adapter().validate_python(message.value),
            )
        )
        if position.failure:
            return r[bool].from_failure(position)
        u.Cli.emit_raw(f"{position.value}\n")
        return r[bool].ok(value=True)

    def flush(self) -> p.Result[bool]:
        """Store the pending batch of every sink.

        Returns:
            Success, or the failure of the first sink that did not store its batch.

        """
        try:
            for sink in self._sinks.values():
                sink.process_batch(sink.start_drain())
                sink.mark_drained()
        except c.Meltano.SINGER_SAFE_EXCEPTIONS as exc:
            return r[bool].fail(str(exc), exception=exc)
        return r[bool].ok(value=True)

    @override
    def execute(self) -> p.Result[t.JsonMapping]:
        """Execute target service — returns status.

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        return r[t.JsonMapping].ok({
            "service": self.target_name,
            "status": "active",
            "type": "target",
            "active_sinks": len(self._sinks),
        })


__all__: list[str] = ["FlextMeltanoTargetServiceBase"]
