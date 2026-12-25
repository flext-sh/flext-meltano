"""The shared declaration certifies the declarative base itself.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import ClassVar

import flext_meltano
import tests
from tests import p, t


class _Fetcher:
    """A source with three records on one incremental stream."""

    records: ClassVar[tuple[t.JsonMapping, ...]] = tuple(
        {
            "id": str(day),
            "active": True,
            "score": day / 2,
            "updated_at": f"2026-12-{day:02}T00:00:00+00:00",
        }
        for day in (1, 2, 3)
    )

    def fetch(
        self,
        request: p.Meltano.FetchRequest,
    ) -> p.Result[p.Meltano.FetchResult]:
        """Return every record, as a source that cannot filter does."""
        _ = request
        return tests.r[p.Meltano.FetchResult].ok(
            tests.m.Meltano.FetchResult(records=self.records)
        )


_SPEC = tests.m.Meltano.TapSpec(
    tap_name="tap-sample",
    config_jsonschema={"type": "object", "properties": {}},
    streams=(
        tests.m.Meltano.StreamSpec(
            name="orders",
            json_schema={
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "active": {"type": "boolean"},
                    "score": {"type": "number"},
                    "updated_at": {"type": "string", "format": "date-time"},
                },
            },
            primary_keys=("id",),
            replication_key="updated_at",
        ),
    ),
)

TestsFlextMeltanoDeclarativeTapCertification = (
    flext_meltano.FlextMeltanoSingerTesting.tap_tests(_SPEC, _Fetcher(), {})
)
