"""Standard Singer SDK tests of a declarative tap, in one declaration.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, override

from singer_sdk.testing import SuiteConfig, get_tap_test_class
from singer_sdk.testing.runners import TapTestRunner
from singer_sdk.testing.suites import SingerTestSuite
from singer_sdk.testing.templates import TapTestTemplate

from flext_meltano.services import FlextMeltanoDeclarativeTap

if TYPE_CHECKING:
    from singer_sdk.testing.factory import BaseTestClass

    from flext_meltano import p, t


class FlextMeltanoSingerTesting:
    """Certify a declarative tap with the tests of the SDK and an incremental run.

    ADR-006: every tap runs this one declaration. A tap test module assigns the
    result to a ``Tests*`` name. Each incremental stream needs a source with one
    record older than its last one; without it, a second run proves nothing.
    """

    class ResumesAtSavedPosition(TapTestTemplate):
        """Run, save the state, run again on unchanged data."""

        name = "resumes_at_saved_position"

        @staticmethod
        def _older(value: t.JsonValue, saved: t.JsonValue) -> bool:
            """Tell whether a key surely precedes the saved position.

            Returns:
                True for an earlier number or instant; any other key has no order.

            """
            if isinstance(value, int | float) and isinstance(saved, int | float):
                return value < saved
            if not isinstance(value, str) or not isinstance(saved, str):
                return False
            try:
                instants = [datetime.fromisoformat(text) for text in (value, saved)]
            except ValueError:
                return False
            first, last = (
                instant if instant.tzinfo else instant.replace(tzinfo=UTC)
                for instant in instants
            )
            return first < last

        @override
        def test(self) -> None:
            """Send again exactly the records that do not precede the position.

            Raises:
                AssertionError: If a stream saved no position, if its source cannot
                    prove the case, or if the second run sent other records.

            """
            state = self.runner.state_messages[-1]["value"]
            again = TapTestRunner(
                self.runner.singer_class,
                config=self.runner.config,
                suite_config=self.runner.suite_config,
                **self.runner.default_kwargs,
                state=state,
            )
            again.sync_all()
            for stream in self.tap.streams.values():
                key = stream.replication_key
                if key is None:
                    continue
                saved = (
                    state
                    .get("bookmarks", {})
                    .get(stream.name, {})
                    .get("replication_key_value")
                )
                if saved is None:
                    msg = f"{stream.name}: the first run saved no position"
                    raise AssertionError(msg)
                ordered = stream.is_timestamp_replication_key or isinstance(
                    saved, int | float
                )
                records = self.runner.records[stream.name]
                due = [
                    record
                    for record in records
                    if not ordered or not self._older(record.get(key), saved)
                ]
                if ordered and len(due) == len(records):
                    msg = f"{stream.name}: the source has no record before {saved}"
                    raise AssertionError(msg)
                if again.records[stream.name] != due:
                    msg = f"{stream.name}: the second run did not resume at {saved}"
                    raise AssertionError(msg)

    @classmethod
    def tap_tests(
        cls,
        spec: p.Meltano.TapSpec,
        fetcher: p.Meltano.RecordFetcher,
        config: t.JsonMapping,
    ) -> type[BaseTestClass]:
        """Declare the certification of one tap.

        Returns:
            The class that pytest collects.

        """
        return get_tap_test_class(
            FlextMeltanoDeclarativeTap.tap_class(spec, fetcher),
            config=dict(config),
            custom_suites=[
                SingerTestSuite(kind="tap", tests=[cls.ResumesAtSavedPosition])
            ],
            # A run cut by the record limit of the SDK saves no usable position.
            suite_config=SuiteConfig(max_records_limit=None),
        )


__all__: list[str] = ["FlextMeltanoSingerTesting"]
