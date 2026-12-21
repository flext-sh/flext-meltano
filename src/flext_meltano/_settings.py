"""FLEXT Meltano settings — namespaced under ``settings.Meltano``.

Strict, dependency-free leaf: stdlib + pydantic + pydantic-settings + the public
``FlextSettings`` base. Universal fields come via MRO; all project fields live in
the ``Meltano`` namespace group with simple scalar types (env-settable).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Annotated, ClassVar

from flext_cli import c
from flext_core import FlextSettings, m
from pydantic_settings import SettingsConfigDict


class FlextMeltanoSettings(FlextSettings):
    """Runtime settings for Meltano orchestration.

    Fields under ``settings.Meltano.*``.
    """

    ENVIRONMENT_ALIASES: ClassVar[MappingProxyType[str, str]] = MappingProxyType({
        "dev": c.Environment.DEVELOPMENT.value,
        "test": c.Environment.TESTING.value,
        "prod": c.Environment.PRODUCTION.value,
    })
    """Short environment aliases accepted by the ``environment`` setting."""

    SETTINGS_ENVIRONMENTS: ClassVar[tuple[str, ...]] = (
        c.Environment.DEVELOPMENT.value,
        c.Environment.TESTING.value,
        c.Environment.PRODUCTION.value,
    )
    """Environment names the ``environment`` setting accepts."""

    # Why: pydantic_settings is owned by flext-core; route SettingsConfigDict
    # through the m facade instead of importing the third-party package
    # directly (ENFORCE-070).
    model_config = SettingsConfigDict(
        env_prefix="FLEXT_MELTANO_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    class _Meltano(m.BaseModel):
        """Namespaced Meltano orchestration settings."""

        project_root: Annotated[
            str,
            m.Field(
                validation_alias="MELTANO_PROJECT_ROOT",
                description="Root directory of the Meltano project",
            ),
        ] = ""
        config_dir: Annotated[
            str,
            m.Field(description="Meltano configuration directory"),
        ] = ".meltano"
        logs_dir: Annotated[
            str,
            m.Field(description="Meltano logs directory"),
        ] = "logs"
        environment: Annotated[
            str,
            m.Field(
                validation_alias="MELTANO_ENVIRONMENT",
                description="Active Meltano runtime environment",
            ),
        ] = "development"
        log_level: Annotated[
            str,
            m.Field(description="Meltano runtime log level"),
        ] = "INFO"
        meltano_version: Annotated[
            str,
            m.Field(description="Required Meltano version"),
        ] = "3.9.1"
        singer_sdk_version: Annotated[
            str,
            m.Field(description="Required Singer SDK version"),
        ] = "0.48.0"
        pipelines_dir: Annotated[
            str,
            m.Field(
                # mro-wkii.17 (codex): validate the default so direct singleton
                # access always exposes the canonical resolved pipeline root.
                validate_default=True,
                validation_alias="FLEXT_MELTANO_PIPELINES_DIR",
                description="Root directory for pipeline configurations",
            ),
        ] = ""

        @m.field_validator("pipelines_dir", mode="before")
        @classmethod
        def _coerce_pipelines_dir(cls, value: str | None) -> str:
            text = value.strip() if value is not None else ""
            if text:
                return str(Path(text).expanduser().resolve())
            return str((Path.cwd() / ".flext-meltano" / "pipelines").resolve())

        @m.field_validator("project_root", mode="before")
        @classmethod
        def _coerce_project_root(cls, value: str | None) -> str:
            return str(Path(value).resolve()) if value else ""

        @m.field_validator("config_dir", "logs_dir", mode="before")
        @classmethod
        def _coerce_path(cls, value: str | None) -> str:
            return value or ""

        @m.field_validator("environment")
        @classmethod
        def _validate_environment(cls, value: str) -> str:
            normalized = value.strip().lower()
            aliased = FlextMeltanoSettings.ENVIRONMENT_ALIASES.get(normalized)
            if aliased is not None:
                return aliased
            if normalized in FlextMeltanoSettings.SETTINGS_ENVIRONMENTS:
                return normalized
            allowed = ", ".join(FlextMeltanoSettings.SETTINGS_ENVIRONMENTS)
            msg = f"Environment must be one of: {allowed}"
            raise ValueError(msg)

    if TYPE_CHECKING:
        # The assigned per-field defaults above make the namespace constructible
        # for the checkers; runtime keeps the pydantic-recommended factory.
        Meltano: _Meltano = m.Field(
            default=_Meltano(),
            description="Namespaced Meltano settings.",
        )
    else:
        Meltano: _Meltano = m.Field(
            default_factory=_Meltano,
            description="Namespaced Meltano settings.",
        )


settings: FlextMeltanoSettings
"""The process-wide validated settings singleton; resolved on first read."""


def __getattr__(name: str) -> FlextMeltanoSettings:
    """Resolve the settings singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "settings":
        return FlextMeltanoSettings.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextMeltanoSettings", "settings"]
