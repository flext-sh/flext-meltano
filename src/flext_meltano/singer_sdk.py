"""Native Singer classes for taps, streams, targets and sinks.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from abc import ABC

import singer_sdk.singerlib as singer_sdk_singerlib
import singer_sdk.typing as singer_sdk_typing
from singer_sdk import Sink
from singer_sdk.helpers.types import Context, Record
from singer_sdk.streams import Stream
from singer_sdk.tap_base import Tap
from singer_sdk.target_base import Target


class FlextMeltanoSingerSdk:
    """Load native Singer types only for consumers of the SDK."""

    class SingerTapBase(Tap):
        """Typed re-export: real nested class so mypy accepts it as a base."""

    class SingerSinkBase(Sink, ABC):
        """Typed re-export base: real nested class so mypy accepts it as a base."""

    class SingerStreamBase(Stream, ABC):
        """Typed re-export base: real nested class so mypy accepts it as a base."""

    class SingerTargetBase(Target):
        """Typed re-export: real nested class so mypy accepts it as a base."""

    type SingerContext = Context
    type SingerRecord = Record

    SingerSchema = singer_sdk_singerlib.Schema

    SingerArrayType = singer_sdk_typing.ArrayType
    SingerBooleanType = singer_sdk_typing.BooleanType
    SingerDateTimeType = singer_sdk_typing.DateTimeType
    SingerIntegerType = singer_sdk_typing.IntegerType
    SingerNumberType = singer_sdk_typing.NumberType
    SingerObjectType = singer_sdk_typing.ObjectType
    SingerPropertiesList = singer_sdk_typing.PropertiesList
    SingerProperty = singer_sdk_typing.Property
    SingerStringType = singer_sdk_typing.StringType


__all__: list[str] = ["FlextMeltanoSingerSdk"]
