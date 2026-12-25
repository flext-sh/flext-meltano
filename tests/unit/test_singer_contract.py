"""The example target runs the contract of every FLEXT Singer target.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

from flext_tests import FlextTestsSingerTargetContract

from examples import ExamplesFlextMeltanoTargetService
from tests import u

if TYPE_CHECKING:
    from pathlib import Path

    from tests import t


class TestsFlextMeltanoSingerContract(FlextTestsSingerTargetContract):
    """The example target stores one file per stream."""

    @staticmethod
    @override
    def main(args: t.StrSequence) -> int:
        return ExamplesFlextMeltanoTargetService().cli_main(args)

    @staticmethod
    @override
    def arguments(directory: Path) -> t.StrSequence:
        config = directory / "config.json"
        config.write_text(
            u.Cli.json_dumps({"directory": str(directory)}).unwrap(), "utf-8"
        )
        return ["--config", str(config)]

    @staticmethod
    @override
    def stored(directory: Path) -> int:
        return len((directory / "contract").read_text("utf-8").splitlines())
