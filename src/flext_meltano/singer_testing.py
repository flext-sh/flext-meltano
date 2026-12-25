"""Standard Singer SDK tests of a declarative tap, in one declaration.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from singer_sdk.testing import get_tap_test_class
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
    result to a ``Test*`` name and gives it a source with records.
    """

    class ResumesAtSavedPosition(TapTestTemplate):
        """Run, save the state, run again on unchanged data."""

        name = "resumes_at_saved_position"

        @override
        def test(self) -> None:
            """Run the tap a second time from the position of the first run.

            Raises:
                AssertionError: If the second run does not start there.

            """
            state = self.runner.state_messages[-1]["value"]
            again = TapTestRunner(
                self.runner.singer_class,
                config=self.runner.config,
                suite_config=self.runner.suite_config,
                state=state,
            )
            again.sync_all()
            for stream in self.tap.streams.values():
                key = stream.replication_key
                if key is None:
                    continue
                saved = state["bookmarks"][stream.name]["replication_key_value"]
                sent = {record.get(key) for record in again.records[stream.name]}
                ordered = stream.is_timestamp_replication_key or not isinstance(
                    saved, str
                )
                if saved not in sent or (ordered and not sent <= {saved, None}):
                    msg = f"{stream.name}: the second run did not start at {saved}"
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
        )


__all__: list[str] = ["FlextMeltanoSingerTesting"]
