"""Example constants for flext-meltano.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_meltano import FlextMeltanoConstants

if TYPE_CHECKING:
    from typing import Final


class ExamplesFlextMeltanoConstants(FlextMeltanoConstants):
    """Examples constants facade extending flext-meltano constants."""

    class Meltano(FlextMeltanoConstants.Meltano):
        """Meltano domain constants for examples."""

        class Examples:
            """Examples-only constants."""

            SAMPLE_DBT: Final[str] = "analytics"
            SAMPLE_TAP: Final[str] = "tap-csv"
            SAMPLE_TARGET: Final[str] = "target-jsonl"


c = ExamplesFlextMeltanoConstants

__all__: list[str] = ["ExamplesFlextMeltanoConstants", "c"]
