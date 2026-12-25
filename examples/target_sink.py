"""File-backed Singer drain sink for the flext-meltano target example - REAL usage.

The sink constructor matches ``p.Meltano.SinkFactory``, so a target service binds
the class itself as its ``sink_factory``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from pathlib import Path

from examples import t, u


class ExamplesFlextMeltanoTargetSink:
    """Drain sink appending the records of one stream to ``<directory>/<stream>``."""

    def __init__(
        self,
        *,
        stream_name: str,
        schema: t.JsonMapping,
        key_properties: t.StrSequence,
        target_config: t.JsonMapping,
    ) -> None:
        """Bind the sink to its stream and to the ``directory`` of the target."""
        self.schema = schema
        self.key_properties = key_properties
        self.path = Path(str(target_config["directory"])) / stream_name
        self.pending: MutableSequence[str] = []

    @staticmethod
    def start_drain() -> t.Meltano.MutableContainerValueMapping:
        """Open a drain cycle.

        Returns:
            The drain context passed to ``process_batch``.

        """
        return {}

    def process_batch(self, context: t.Meltano.MutableContainerValueMapping) -> None:
        """Append the pending records; a failed write raises."""
        _ = context
        with self.path.open("a", encoding="utf-8") as output:
            output.writelines(f"{line}\n" for line in self.pending)

    def mark_drained(self) -> None:
        """Forget the records already written."""
        self.pending.clear()

    def process_record(
        self,
        record: t.Meltano.MutableContainerValueMapping,
        context: t.Meltano.MutableContainerValueMapping,
    ) -> None:
        """Keep one record until the next drain."""
        _ = context
        self.pending.append(
            u.Cli.json_dumps(u.json_dict_adapter().validate_python(record)).unwrap()
        )


__all__: list[str] = ["ExamplesFlextMeltanoTargetSink"]
