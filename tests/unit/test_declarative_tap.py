"""Real tests for the declarative Singer tap builder (flat Singer CLI).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import contextlib
import io
import signal
from typing import TYPE_CHECKING

import flext_meltano
import tests
from flext_meltano import services
from tests import p, t, u

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextMeltanoDeclarativeTap:
    """Validate the declarative tap through its real flat Singer CLI surface."""

    class _Fetcher:
        """A record fetcher that echoes one record derived from the config."""

        @staticmethod
        def fetch(
            request: p.Meltano.FetchRequest,
        ) -> p.Result[p.Meltano.FetchResult]:
            base_dn = request.config.get("base_dn", "")
            record: t.JsonMapping = {
                "dn": f"cn={request.stream_name},{base_dn}",
                "updated_at": "2026-07-17T00:00:00Z",
            }
            return tests.r[p.Meltano.FetchResult].ok(
                tests.m.Meltano.FetchResult(records=(record,))
            )

    @staticmethod
    def _spec() -> p.Meltano.TapSpec:
        stream = tests.m.Meltano.StreamSpec(
            name="users",
            json_schema={
                "type": "object",
                "properties": {
                    "dn": {"type": "string"},
                    "updated_at": {"type": "string", "format": "date-time"},
                },
            },
            primary_keys=("dn",),
            replication_key="updated_at",
        )
        return tests.m.Meltano.TapSpec(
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
    ) -> tuple[p.Meltano.SingerTapInstance, Path, io.StringIO]:
        """Build the tap instance and write the CLI config for one flat run.

        Returns:
            The resulting ``tuple[p.Meltano.SingerTapInstance, Path, io.StringIO]``.

        """
        instance = services.FlextMeltanoDeclarativeTap.build(
            self._spec(),
            self._Fetcher(),
        )
        config_path = tmp_path / "config.json"
        config_result = u.Cli.json_dumps({"base_dn": "dc=example"})
        tests.tm.ok(config_result)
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
        tests.tm.that(
            tuple(
                signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
            ),
            eq=handlers,
        )

        catalog_result = u.Cli.json_loads(buffer.getvalue())
        tests.tm.ok(catalog_result)
        catalog = u.json_dict_adapter().validate_python(catalog_result.value)
        streams = u.json_list_adapter().validate_python(catalog["streams"])
        stream = u.json_dict_adapter().validate_python(streams[0])
        tests.tm.that(exit_code, eq=0)
        tests.tm.that(stream["tap_stream_id"], eq="users")
        tests.tm.that(stream["key_properties"], eq=["dn"])
        tests.tm.that(stream["replication_key"], eq="updated_at")

    def test_about_reports_the_installed_distribution_version(self) -> None:
        """Resolve the version by package name while retaining the tap alias."""
        instance = flext_meltano.FlextMeltanoTapServiceBase.build_declarative_tap(
            self._spec(),
            self._Fetcher(),
            package_name=flext_meltano.__title__,
        )
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(["--about", "--format", "json"], "tap-sample")

        metadata = u.json_dict_adapter().validate_json(buffer.getvalue())
        tests.tm.that(exit_code, eq=0)
        tests.tm.that(metadata["name"], eq="tap-sample")
        tests.tm.that(metadata["version"], eq=flext_meltano.__version__)

    def test_sync_emits_fetched_record(self, tmp_path: Path) -> None:
        """A flat ``--config`` run emits the fetcher's validated Singer record."""
        instance, config_path, buffer = self._setup(tmp_path)
        handlers = tuple(
            signal.getsignal(signum) for signum in (signal.SIGINT, signal.SIGTERM)
        )
        with contextlib.redirect_stdout(buffer):
            exit_code = instance.run_cli(["--config", str(config_path)], "tap-sample")
        tests.tm.that(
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
        tests.tm.that(exit_code, eq=0)
        tests.tm.that(
            records,
            has={"dn": "cn=users,dc=example", "updated_at": "2026-07-17T00:00:00Z"},
        )
