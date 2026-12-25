"""Real tests for the declarative Singer tap builder (flat Singer CLI).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import contextlib
import io
import signal
from typing import TYPE_CHECKING

from flext_infra import FlextInfraTestRunner

from flext_meltano import __title__, __version__
from tests import (
    FlextMeltanoDeclarativeTap,
    FlextMeltanoTapServiceBase,
    m,
    p,
    r,
    t,
    tm,
    u,
)

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextMeltanoDeclarativeTap:
    """Validate the declarative tap through its real flat Singer CLI surface."""

    class _Fetcher:
        """A record fetcher that echoes one record derived from the config."""

        def __init__(self, updated_at: str | None = "2026-07-17T00:00:00Z") -> None:
            """Keep the replication key value of the echoed record."""
            self._updated_at = updated_at
            self.start_values: list[t.JsonValue] = []

        def fetch(
            self,
            request: p.Meltano.FetchRequest,
        ) -> p.Result[p.Meltano.FetchResult]:
            self.start_values.append(request.start_value)
            base_dn = request.config.get("base_dn", "")
            record: t.JsonMapping = {
                "dn": f"cn={request.stream_name},{base_dn}",
                "updated_at": self._updated_at,
            }
            return r[p.Meltano.FetchResult].ok(m.Meltano.FetchResult(records=(record,)))

    @staticmethod
    def _spec() -> p.Meltano.TapSpec:
        stream = m.Meltano.StreamSpec(
            name="users",
            json_schema={
                "type": "object",
                "properties": {
                    "dn": {"type": "string"},
                    "updated_at": {
                        "type": ["string", "null"],
                        "format": "date-time",
                    },
                },
            },
            primary_keys=("dn",),
            replication_key="updated_at",
        )
        return m.Meltano.TapSpec(
            tap_name="tap-sample",
            config_jsonschema={
                "type": "object",
                "properties": {"base_dn": {"type": "string"}},
            },
            streams=(stream,),
        )

    def _setup(
        self,
        tmp_path: Path,
        updated_at: str | None = "2026-07-17T00:00:00Z",
    ) -> tuple[p.Meltano.SingerTapInstance, Path, io.StringIO]:
        """Build the tap instance and write the CLI config for one flat run.

        Returns:
            The resulting ``tuple[p.Meltano.SingerTapInstance, Path, io.StringIO]``.

        """
        instance = FlextMeltanoDeclarativeTap.build(
            self._spec(),
            self._Fetcher(updated_at),
        )
        config_path = tmp_path / "config.json"
        config_result = u.Cli.json_dumps({"base_dn": "dc=example"})
        tm.ok(config_result)
        config_path.write_text(config_result.value)
        return instance, config_path, io.StringIO()

    def test_discover_emits_catalog_with_declared_stream(self, tmp_path: Path) -> None:
        """A flat ``--config --discover`` run emits the declared stream catalog."""
        instance, config_path, buffer = self._setup(tmp_path)
        handlers = tuple(
            signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
        )
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(
                ["--config", str(config_path), "--discover"],
                "tap-sample",
            )
        tm.that(
            tuple(
                signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
            ),
            eq=handlers,
        )

        catalog_result = u.Cli.json_loads(buffer.getvalue())
        tm.ok(catalog_result)
        catalog = u.json_dict_adapter().validate_python(catalog_result.value)
        streams = u.json_list_adapter().validate_python(catalog["streams"])
        stream = u.json_dict_adapter().validate_python(streams[0])
        tm.that(exit_code, eq=0)
        tm.that(stream["tap_stream_id"], eq="users")
        tm.that(stream["key_properties"], eq=["dn"])
        tm.that(stream["replication_key"], eq="updated_at")

    def test_about_reports_the_installed_distribution_version(self) -> None:
        """Resolve the version by package name while retaining the tap alias."""
        instance = FlextMeltanoTapServiceBase.build_declarative_tap(
            self._spec(),
            self._Fetcher(),
            package_name=__title__,
        )
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(["--about", "--format", "json"], "tap-sample")

        metadata = u.json_dict_adapter().validate_json(buffer.getvalue())
        tm.that(exit_code, eq=0)
        tm.that(metadata["name"], eq="tap-sample")
        tm.that(metadata["version"], eq=__version__)

    def test_a_refused_configuration_is_no_success(self, tmp_path: Path) -> None:
        """A setting of the wrong type ends the command with a failure code."""
        instance, config_path, buffer = self._setup(tmp_path)
        config_path.write_text('{"base_dn": 1}')
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(["--config", str(config_path)], "tap-sample")
        tm.that(exit_code, eq=1)
        tm.that(buffer.getvalue(), eq="")

    def test_sync_emits_fetched_record(self, tmp_path: Path) -> None:
        """A flat ``--config`` run emits the fetcher's validated Singer record."""
        instance, config_path, buffer = self._setup(tmp_path)
        handlers = tuple(
            signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
        )
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(["--config", str(config_path)], "tap-sample")
        tm.that(
            tuple(
                signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
            ),
            eq=handlers,
        )

        messages: list[t.JsonMapping] = [
            u.json_dict_adapter().validate_json(line)
            for line in buffer.getvalue().splitlines()
        ]
        records = [
            message["record"] for message in messages if message.get("type") == "RECORD"
        ]
        tm.that(exit_code, eq=0)
        tm.that(
            records,
            has={"dn": "cn=users,dc=example", "updated_at": "2026-07-17T00:00:00Z"},
        )

    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("updated_at", "emitted"),
        [
            ("2026-07-16T23:59:59Z", 0),
            ("2026-07-16T21:30:00-03:00", 1),
            ("2026-07-17T00:00:00Z", 1),
            ("2026-07-17T00:00:00+00:00", 1),
            ("2026-07-17T00:00:00.500Z", 1),
            ("2026-07-17T01:00:00+02:00", 0),
            ("n/a", 1),
            (None, 1),
        ],
    )
    def test_sync_resumes_from_the_saved_bookmark(
        self, tmp_path: Path, updated_at: str | None, emitted: int
    ) -> None:
        """Only a record surely older than the ``--state`` bookmark is left out."""
        instance, config_path, buffer = self._setup(tmp_path, updated_at)
        state_path = tmp_path / "state.json"
        state = tm.ok(
            u.Cli.json_dumps({
                "bookmarks": {
                    "users": {
                        "replication_key": "updated_at",
                        "replication_key_value": "2026-07-17T00:00:00Z",
                    }
                }
            })
        )
        state_path.write_text(state)
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(
                ["--config", str(config_path), "--state", str(state_path)],
                "tap-sample",
            )
        messages: list[t.JsonMapping] = [
            u.json_dict_adapter().validate_json(line)
            for line in buffer.getvalue().splitlines()
        ]
        tm.that(exit_code, eq=0)
        tm.that(
            sum(message.get("type") == "RECORD" for message in messages), eq=emitted
        )

    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("key_schema", "value", "emitted"),
        [
            ({"type": "string", "format": "date-time"}, "2026-07-16T00:00:00Z", 0),
            ({"type": "string", "format": "date-time"}, "2026-07-17T00:00:00Z", 1),
            ({"type": "string", "format": "date"}, "2026-07-17", 1),
            ({"type": "string"}, "1000", 1),
        ],
    )
    def test_start_date_positions_only_a_date_time_key(
        self, tmp_path: Path, key_schema: t.JsonDict, value: str, emitted: int
    ) -> None:
        """A first run with ``start_date`` never loses a key without a sure order."""
        spec = self._spec()
        stream = spec.streams[0]
        schema: t.JsonDict = {
            "type": "object",
            "properties": {"dn": {"type": "string"}, "updated_at": key_schema},
        }
        instance = FlextMeltanoDeclarativeTap.build(
            m.Meltano.TapSpec(
                tap_name=spec.tap_name,
                config_jsonschema={
                    "type": "object",
                    "properties": {
                        "base_dn": {"type": "string"},
                        "start_date": {"type": "string"},
                    },
                },
                streams=(
                    m.Meltano.StreamSpec(
                        name=stream.name,
                        json_schema=schema,
                        primary_keys=("dn",),
                        replication_key="updated_at",
                    ),
                ),
            ),
            self._Fetcher(value),
        )
        config_path = tmp_path / "config.json"
        config_path.write_text(
            tm.ok(u.Cli.json_dumps({"start_date": "2026-07-17T00:00:00Z"}))
        )
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(["--config", str(config_path)], "tap-sample")
        messages: list[t.JsonMapping] = [
            u.json_dict_adapter().validate_json(line)
            for line in buffer.getvalue().splitlines()
        ]
        tm.that(exit_code, eq=0)
        tm.that(
            sum(message.get("type") == "RECORD" for message in messages), eq=emitted
        )

    @FlextInfraTestRunner.nodes.mark.parametrize(
        "saved", ["2026-07-17T00:00:00Z", None]
    )
    def test_fetch_request_carries_the_saved_position(
        self, tmp_path: Path, saved: str | None
    ) -> None:
        """The fetcher learns where to start, or that there is no position yet."""
        fetcher = self._Fetcher()
        instance = FlextMeltanoDeclarativeTap.build(self._spec(), fetcher)
        config_path, state_path = tmp_path / "config.json", tmp_path / "state.json"
        config_path.write_text(tm.ok(u.Cli.json_dumps({"base_dn": "dc=x"})))
        bookmark: t.JsonDict = (
            {"replication_key": "updated_at", "replication_key_value": saved}
            if saved
            else {}
        )
        state_path.write_text(
            tm.ok(u.Cli.json_dumps({"bookmarks": {"users": bookmark}}))
        )
        with contextlib.redirect_stdout(io.StringIO()):
            exit_code = instance.run_cli(
                ["--config", str(config_path), "--state", str(state_path)],
                "tap-sample",
            )
        tm.that(exit_code, eq=0)
        tm.that(fetcher.start_values, eq=[saved])
