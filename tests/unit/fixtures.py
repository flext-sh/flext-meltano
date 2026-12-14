"""Shared pytest fixtures for flext-meltano tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra
import pytest
from flext_tests import FlextTestsDocker

import tests
from tests import c, t, u

if TYPE_CHECKING:
    from collections.abc import Generator

MELTANO_COMPONENT_CASES: tuple[t.Tests.ComponentCase, ...] = (
    ("tap", "tap-csv", "source_name"),
    ("target", "target-jsonl", "sink_name"),
    ("dbt", "analytics", "transformation_name"),
)

MELTANO_COMPONENT_IDS: Sequence[str] = ("tap", "target", "dbt")


@flext_infra.FlextInfraTestRunner.nodes.fixture(
    params=tuple(range(len(MELTANO_COMPONENT_CASES))),
    ids=MELTANO_COMPONENT_IDS,
)
def meltano_component_case(request: t.Tests.FixtureRequest) -> t.Tests.ComponentCase:
    """Canonical public Meltano component factories with expected selectors.

    Returns:
        The resulting ``MeltanoComponentCase``.

    """
    case_index: int = request.param
    tests.tm.that(case_index, is_=int)
    return MELTANO_COMPONENT_CASES[case_index]


@flext_infra.FlextInfraTestRunner.nodes.fixture(
    params=["version", c.ContextKey.SERVICE_NAME, "status", "handlers"],
    ids=["version", "service-name", "status", "handlers"],
)
def meltano_execute_field(request: t.Tests.FixtureRequest) -> str:
    """Return an expected field exposed by the public execute payload."""
    return str(request.param)


@flext_infra.FlextInfraTestRunner.nodes.fixture
def meltano_project_dir() -> Generator[Path]:
    """Temporary Meltano project directory for testing.

    Yields:
        Each ``Path``.

    """
    with tests.tf().temporary_directory() as temp_dir:
        project_dir = temp_dir / "test_meltano_project"
        project_dir.mkdir()
        yield project_dir


@flext_infra.FlextInfraTestRunner.nodes.fixture
def meltano_yml_config() -> t.JsonMapping:
    """Sample pipeline.yml configuration for testing.

    Returns:
        The resulting ``t.JsonMapping``.

    """
    return {
        "requires_meltano": c.Meltano.VERSION_MELTANO_REQUIREMENT,
        "default_environment": "test",
        "project_id": "test-project",
        "environments": [
            {
                "name": "test",
                "settings": {
                    "plugins": {
                        "extractors": [
                            {
                                "name": "tap-csv",
                                "variant": "meltanolabs",
                                "pip_url": "pipelinewise-tap-csv",
                            },
                        ],
                        "loaders": [
                            {
                                "name": "target-csv",
                                "variant": "meltanolabs",
                                "pip_url": "pipelinewise-target-csv",
                            },
                        ],
                    },
                },
            },
        ],
        "plugins": {
            "extractors": [
                {
                    "name": "tap-csv",
                    "variant": "meltanolabs",
                    "pip_url": "pipelinewise-tap-csv",
                    "settings": {
                        "files": [
                            {
                                "entity": "test_data",
                                "path": "test_data.csv",
                                "keys": ["id"],
                            },
                        ],
                    },
                },
            ],
            "loaders": [
                {
                    "name": "target-csv",
                    "variant": "meltanolabs",
                    "pip_url": "pipelinewise-target-csv",
                    "settings": {"destination_path": "output"},
                },
            ],
        },
    }


@flext_infra.FlextInfraTestRunner.nodes.fixture
def meltano_project(
    meltano_project_dir: Path,
    meltano_yml_config: t.JsonMapping,
) -> t.Tests.ProjectEnv:
    """Meltano project for testing.

    Returns:
        The resulting ``t.Tests.ProjectEnv``.

    """
    meltano_yml = meltano_project_dir / "pipeline.yml"
    u.Cli.yaml_dump(meltano_yml, meltano_yml_config)
    return {
        "name": "test-project",
        "directory": meltano_project_dir,
        "config_path": meltano_project_dir / "pipeline.yml",
        "description": "Test project for flext-meltano",
        "version": c.ParserBooleanToken.ONE,
        "settings": meltano_yml_config,
    }


@flext_infra.FlextInfraTestRunner.nodes.fixture
def singer_state() -> t.JsonMapping:
    """Sample Singer state for testing.

    Returns:
        The resulting ``t.JsonMapping``.

    """
    return {
        "type": "STATE",
        "value": {
            "bookmarks": {
                "test_entity": {
                    "replication_key": "created_at",
                    "replication_key_value": "2023-01-02T00:00:00Z",
                },
            },
        },
    }


@flext_infra.FlextInfraTestRunner.nodes.fixture
def docker_manager() -> FlextTestsDocker:
    """Docker manager fixture for Docker-based tests.

    Returns:
        The resulting ``FlextTestsDocker``.

    """
    return FlextTestsDocker.stack(
        c.Tests.COMPOSE_FILE,
        target=tests.m.Tests.ContainerConfig(
            container_name="flext-test-meltano",
            service=c.Tests.PRIMARY_SERVICE,
            host=c.Tests.HOST,
            port=c.Tests.MELTANO_PORT,
        ),
        repository_root=Path(__file__).resolve().parents[2],
    )


_DOCKER_MANAGER_KEY: t.Tests.StashKey[FlextTestsDocker] = pytest.StashKey()


@flext_infra.FlextInfraTestRunner.nodes.fixture(scope="session")
def _docker_stack_release(request: t.Tests.FixtureRequest) -> Generator[None]:
    """Tear the leased docker stack down once after the whole session."""
    yield
    manager = request.config.stash.get(_DOCKER_MANAGER_KEY, None)
    if manager is not None:
        _ = manager.down()


@flext_infra.FlextInfraTestRunner.nodes.fixture
def docker_services(
    docker_manager: FlextTestsDocker,
    _docker_stack_release: None,
    request: t.Tests.FixtureRequest,
) -> FlextTestsDocker:
    """Function-scoped Docker services fixture over the leased stack.

    Returns:
        The resulting ``FlextTestsDocker``.

    """
    result = docker_manager.execute()
    if result.failure:
        pytest.fail("Docker stack setup failed after readiness")
    request.config.stash[_DOCKER_MANAGER_KEY] = docker_manager
    return docker_manager


def require_docker_service(
    docker_services: FlextTestsDocker,
    port: int,
    service_name: str,
) -> str:
    """Return a ready Docker service endpoint or skip the test."""
    ready = docker_services.ready(port=port)
    if ready.failure or not ready.value:
        flext_infra.FlextInfraTestRunner.nodes.skip(
            f"{service_name} service not available"
        )
    return f"{c.Tests.HOST}:{port}"


@flext_infra.FlextInfraTestRunner.nodes.fixture
def postgres_service(docker_services: FlextTestsDocker) -> str:
    """PostgreSQL service fixture.

    Returns:
        The resulting ``str``.

    """
    return require_docker_service(
        docker_services,
        c.Tests.POSTGRES_PORT,
        "PostgreSQL",
    )


@flext_infra.FlextInfraTestRunner.nodes.fixture
def redis_service(docker_services: FlextTestsDocker) -> str:
    """Redis service fixture.

    Returns:
        The resulting ``str``.

    """
    return require_docker_service(docker_services, c.Tests.REDIS_PORT, "Redis")


@flext_infra.FlextInfraTestRunner.nodes.fixture
def meltano_service(docker_services: FlextTestsDocker) -> str:
    """Meltano service fixture.

    Returns:
        The resulting ``str``.

    """
    info = docker_services.fetch_container_info(c.Tests.PRIMARY_CONTAINER_NAME)
    if info.failure:
        flext_infra.FlextInfraTestRunner.nodes.skip(
            f"Meltano container unavailable: {info.error}"
        )
    host_port = info.value.ports.get(f"{c.Tests.MELTANO_PORT}/tcp")
    if host_port is None:
        flext_infra.FlextInfraTestRunner.nodes.skip(
            "Meltano service host port is not published"
        )
    ready = docker_services.wait_for_port_ready(c.Tests.HOST, int(host_port))
    if ready.failure or not ready.value:
        flext_infra.FlextInfraTestRunner.nodes.skip("Meltano service not available")
    return f"{c.Tests.HOST}:{host_port}"
