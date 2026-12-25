"""Build Singer taps from FLEXT specs with the lazy Meltano SDK adapter.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import signal
import threading
from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING, Any, override

from flext_meltano import FlextMeltanoSingerSdk, m, t

if TYPE_CHECKING:
    from singer_sdk import Stream, Tap

if TYPE_CHECKING:
    from flext_meltano import p


class FlextMeltanoDeclarativeTap:
    """Build and run a ``singer_sdk`` tap from declarative FLEXT specs."""

    class Instance:
        """Adapt a declarative Singer tap class to the internal runtime contract."""

        def __init__(self, tap_class: type[Tap]) -> None:
            """Store the built Singer tap class used for flat-CLI dispatch."""
            self._tap_class = tap_class

        def run_cli(self, args: Sequence[str], prog_name: str) -> int:
            """Run the Singer flat CLI (``--config/--discover/--catalog/--state``).

            Returns:
                The code that the command chose, or zero when it ran to its end.

            """
            command = self._tap_class.get_singer_command()
            handlers = (
                {
                    signum: signal.getsignal(signum)
                    for signum in (signal.SIGINT, signal.SIGTERM)
                }
                if threading.current_thread() is threading.main_thread()
                else {}
            )
            try:
                code = command.main(
                    args=list(args),
                    prog_name=prog_name,
                    standalone_mode=False,
                )
            except SystemExit as exc:
                return exc.code if isinstance(exc.code, int) else 1
            finally:
                # Singer installs process handlers even for an embedded CLI call.
                for signum, handler in handlers.items():
                    signal.signal(signum, handler)
            return code if isinstance(code, int) else 0

    @staticmethod
    def _precedes(stream: Stream, value: t.JsonValue, start: t.JsonValue) -> bool:
        """Tell whether a replication key is surely older than the starting value.

        Only instants and numbers have a sure order. Any other key is sent again,
        because a repeated record is harmless and a missing one is not.

        Returns:
            True only when the record was already delivered.

        """
        if isinstance(value, int | float) and isinstance(start, int | float):
            return value < start
        if (
            isinstance(value, str)
            and isinstance(start, str)
            and stream.is_timestamp_replication_key
        ):
            try:
                return stream.compare_start_date(value, start) != value
            except ValueError:
                return False
        return False

    @classmethod
    def _resume(
        cls,
        stream: Stream,
        records: Iterable[t.JsonMapping],
        start: t.JsonValue | None,
    ) -> list[dict[str, Any]]:
        """Drop the records that precede the starting value of the stream.

        Returns:
            The records to send, including the one at the starting value.

        """
        key = stream.replication_key
        return [
            dict(record)
            for record in records
            if key is None or not cls._precedes(stream, record.get(key), start)
        ]

    @classmethod
    def build(
        cls,
        spec: p.Meltano.TapSpec,
        fetcher: p.Meltano.RecordFetcher,
        *,
        package_name: str | None = None,
    ) -> p.Meltano.SingerTapInstance:
        """Return a Singer tap instance driven by ``spec`` and ``fetcher``.

        Singer resolves distribution metadata from ``package_name`` and
        defaults to the tap name when the distribution shares its name.
        """
        return cls.Instance(cls.tap_class(spec, fetcher, package_name=package_name))

    @classmethod
    def tap_class(
        cls,
        spec: p.Meltano.TapSpec,
        fetcher: p.Meltano.RecordFetcher,
        *,
        package_name: str | None = None,
    ) -> type[Tap]:
        """Return the native Singer class that ``build`` runs.

        Returns:
            The Singer tap class with the declared streams.

        """
        stream_specs = tuple(spec.streams)
        resume = cls._resume

        class _DeclarativeStream(FlextMeltanoSingerSdk.SingerStreamBase):
            """A Singer stream whose records come from the FLEXT fetcher."""

            def __init__(
                self,
                tap: Tap,
                stream_spec: p.Meltano.StreamSpec,
                config: t.JsonMapping,
            ) -> None:
                super().__init__(
                    tap,
                    schema=dict(stream_spec.json_schema),
                    name=stream_spec.name,
                )
                self._declared_primary_keys: Sequence[str] = stream_spec.primary_keys
                self._declared_replication_key: str | None = stream_spec.replication_key
                self._stream_config: t.JsonMapping = config

            @property
            @override
            def primary_keys(self) -> Sequence[str]:
                """Keys declared by the canonical stream specification."""
                return self._declared_primary_keys

            @primary_keys.setter
            @override
            def primary_keys(self, new_value: Sequence[str]) -> None:
                """Accept Singer catalog key selection through its public contract."""
                self._declared_primary_keys = new_value

            @property
            @override
            def replication_key(self) -> str | None:
                """Replication key from the canonical stream specification."""
                return self._declared_replication_key

            @replication_key.setter
            @override
            def replication_key(self, new_value: str | None) -> None:
                """Accept Singer catalog replication selection through its contract."""
                self._declared_replication_key = new_value

            @override
            def get_records(
                self,
                context: FlextMeltanoSingerSdk.SingerContext | None,
            ) -> Iterable[dict[str, Any]]:
                request = m.Meltano.FetchRequest(
                    stream_name=self.name,
                    config=self._stream_config,
                    start_value=self.get_starting_replication_key_value(context),
                )
                result = fetcher.fetch(request)
                if result.failure:
                    msg = (
                        f"Failed to fetch records for stream '{self.name}': "
                        f"{result.error}"
                    )
                    raise RuntimeError(msg)
                return resume(self, result.value.records, request.start_value)

        class _DeclarativeTap(FlextMeltanoSingerSdk.SingerTapBase):
            """A Singer tap that discovers the declared streams."""

            @override
            def discover_streams(self) -> list[Stream]:
                config: t.JsonMapping = dict(self.config)
                return [
                    _DeclarativeStream(self, stream_spec, config)
                    for stream_spec in stream_specs
                ]

        _DeclarativeTap.name = spec.tap_name
        _DeclarativeTap.package_name = package_name
        _DeclarativeTap.config_jsonschema = dict(spec.config_jsonschema)
        return _DeclarativeTap


__all__: list[str] = ["FlextMeltanoDeclarativeTap"]
