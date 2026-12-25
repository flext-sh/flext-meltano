"""The shared declaration certifies the declarative base and refuses a wrong tap.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import override

from flext_infra import FlextInfraTestRunner
from singer_sdk.testing import SuiteConfig
from singer_sdk.testing.runners import TapTestRunner

from tests import FlextMeltanoDeclarativeTap, FlextMeltanoSingerTesting, m, p, r, t, tm


class _Source:
    """A source that cannot filter: it returns every record in each run."""

    def __init__(self, *instants: str | None) -> None:
        """Keep one record per replication key value."""
        self._records: tuple[t.JsonMapping, ...] = tuple(
            {
                "id": str(position),
                "active": True,
                "score": position / 2,
                "updated_at": instant,
            }
            for position, instant in enumerate(instants)
        )

    def fetch(
        self,
        request: p.Meltano.FetchRequest,
    ) -> p.Result[p.Meltano.FetchResult]:
        """Return every record."""
        _ = request
        return r[p.Meltano.FetchResult].ok(m.Meltano.FetchResult(records=self._records))


class _LosingSource(_Source):
    """A source that filters and leaves out one record of the saved position."""

    @override
    def fetch(
        self,
        request: p.Meltano.FetchRequest,
    ) -> p.Result[p.Meltano.FetchResult]:
        """Lose the last record of a run that starts at a saved position.

        Returns:
            Every record on a first run, all but the last one afterwards.

        """
        records = self._records if request.start_value is None else self._records[:-1]
        return r[p.Meltano.FetchResult].ok(m.Meltano.FetchResult(records=records))


def _spec(key_schema: t.JsonMapping) -> p.Meltano.TapSpec:
    """Declare one incremental stream whose key has the given schema.

    Returns:
        The specification of the sample tap.

    """
    return m.Meltano.TapSpec(
        tap_name="tap-sample",
        config_jsonschema={"type": "object", "properties": {}},
        streams=(
            m.Meltano.StreamSpec(
                name="orders",
                json_schema={
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "active": {"type": "boolean"},
                        "score": {"type": "number"},
                        "updated_at": key_schema,
                    },
                },
                primary_keys=("id",),
                replication_key="updated_at",
            ),
        ),
    )


_INSTANT: t.JsonMapping = {"type": ["string", "null"], "format": "date-time"}
_PAST = tuple(f"2026-01-01T00:{n // 60:02}:{n % 60:02}Z" for n in range(200))

TestsFlextMeltanoInstantKeyCertification = FlextMeltanoSingerTesting.tap_tests(
    _spec({"type": "string", "format": "date-time"}),
    _Source(*_PAST, "2026-12-03T00:00:00Z", "2026-12-03T00:00:00+00:00"),
    {},
)
TestsFlextMeltanoTextKeyCertification = FlextMeltanoSingerTesting.tap_tests(
    _spec({"type": "string", "format": "date"}),
    _Source("2026-12-01", "2026-12-02", "2026-12-03"),
    {},
)


class TestsFlextMeltanoSingerTesting:
    """The incremental case refuses what a second run would lose or cannot prove."""

    @staticmethod
    def test_a_wrong_or_silent_source_is_refused() -> None:
        """A lost record, one single position and an empty stream all fail."""
        first, last = "2026-12-01T00:00:00Z", "2026-12-03T00:00:00Z"
        refusals = (
            (_LosingSource(first, last, last), "did not resume"),
            (_LosingSource(first, last, None), "did not resume"),
            (_Source(last), "no record before"),
            (_Source(), "saved no position"),
        )
        for source, cause in refusals:
            runner = TapTestRunner(
                FlextMeltanoDeclarativeTap.tap_class(_spec(_INSTANT), source)
            )
            runner.sync_all()
            case = FlextMeltanoSingerTesting.ResumesAtSavedPosition()

            with FlextInfraTestRunner.nodes.raises(AssertionError) as refused:
                case.run(SuiteConfig(), None, runner)

            tm.that(str(refused.value), has=cause)
