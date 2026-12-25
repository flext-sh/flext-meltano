"""Docker integration tests for FLEXT Meltano.

Behavioral integration tests that exercise the observable contract of the
Docker test stack (``FlextTestsDocker``) and the real PostgreSQL/Redis
services it brings up.
Assertions target public behavior only: fixture endpoints, the `r[T]` outcome
of stack operations (`execute`/`down`/`ready`), and real data round-trips
through each service. No stack internals are inspected.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from types import ModuleType

import psycopg2
import pytest
import redis
from flext_infra import FlextInfraTestRunner
from flext_tests import FlextTestsDocker

from tests import c, tm


class TestsFlextMeltanoDockerIntegration:
    """Behavioral Docker-based integration tests."""

    @staticmethod
    def _connect_postgres() -> psycopg2.extensions.connection:
        """Open a PostgreSQL connection to the test service.

        Returns:
            The resulting ``psycopg2.extensions.connection``.

        """
        psycopg2: ModuleType = FlextInfraTestRunner.nodes.importorskip("psycopg2")
        return psycopg2.connect(
            host=c.Tests.HOST,
            port=c.Tests.POSTGRES_PORT,
            database=c.Tests.POSTGRES_TEST_DATABASE,
            user=c.Tests.POSTGRES_TEST_USER,
            password=c.Tests.POSTGRES_TEST_VALUE,
            connect_timeout=5,
        )

    @staticmethod
    def _connect_redis() -> redis.Redis[bytes]:
        """Open a Redis client to the test service.

        Returns:
            The resulting ``redis.Redis[bytes]``.

        """
        redis: ModuleType = FlextInfraTestRunner.nodes.importorskip("redis")
        return redis.Redis(
            host=c.Tests.HOST,
            port=c.Tests.REDIS_PORT,
            db=0,
        )

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    def test_postgres_service_endpoint_is_published(
        postgres_service: str,
    ) -> None:
        """PostgreSQL fixture yields the published host:port endpoint."""
        tm.that(postgres_service, eq=f"{c.LOCALHOST}:{c.Tests.POSTGRES_PORT}")

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    def test_redis_service_endpoint_is_published(redis_service: str) -> None:
        """Redis fixture yields the published host:port endpoint."""
        tm.that(redis_service, eq=f"{c.LOCALHOST}:{c.Tests.REDIS_PORT}")

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    def test_meltano_service_endpoint_has_valid_port(
        meltano_service: str,
    ) -> None:
        """Meltano fixture yields an endpoint on the test host with a real port."""
        host, _, port = meltano_service.partition(":")
        tm.that(host, eq=c.Tests.HOST)
        tm.that(int(port), gt=0)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    def test_ready_probe_returns_boolean_result_for_each_service(
        docker_services: FlextTestsDocker,
    ) -> None:
        """`ready` yields an ``r[bool]`` per service port (observable contract)."""
        postgres_ready = docker_services.ready(port=c.Tests.POSTGRES_PORT)
        redis_ready = docker_services.ready(port=c.Tests.REDIS_PORT)
        if postgres_ready.failure or redis_ready.failure:
            FlextInfraTestRunner.nodes.skip("Docker readiness probe unavailable")
        tm.that(postgres_ready.value, is_=bool)
        tm.that(redis_ready.value, is_=bool)
        if not (postgres_ready.value and redis_ready.value):
            FlextInfraTestRunner.nodes.skip("Docker services not fully ready")

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    @FlextInfraTestRunner.nodes.mark.slow
    def test_manual_stack_lifecycle_starts_and_stops_successfully(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """`execute` then `down` each yield a successful ``r[T]`` outcome."""
        start_result = docker_manager.execute()
        tm.ok(start_result)
        should_assert_stop = True
        try:
            postgres_ready = docker_manager.ready(port=c.Tests.POSTGRES_PORT)
            if postgres_ready.failure or not postgres_ready.value:
                should_assert_stop = False
                FlextInfraTestRunner.nodes.skip("PostgreSQL service not available")
            tm.that(postgres_ready.value, is_=bool)
        finally:
            stop_result = docker_manager.down()
            if should_assert_stop:
                tm.ok(stop_result)

    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    @FlextInfraTestRunner.nodes.mark.usefixtures("postgres_service")
    def test_postgres_round_trips_inserted_row(self) -> None:
        """A row written to PostgreSQL is read back unchanged (real round-trip)."""
        conn: psycopg2.extensions.connection | None = None
        result = None
        try:
            conn = self._connect_postgres()
            with conn, conn.cursor() as cursor:
                cursor.execute(
                    "CREATE TABLE IF NOT EXISTS test_table ("
                    "id SERIAL PRIMARY KEY, name VARCHAR(100), "
                    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);"
                    "INSERT INTO test_table (name) VALUES (%s);"
                    "SELECT id, name FROM test_table WHERE name = %s",
                    ("test_record", "test_record"),
                )
                result = cursor.fetchone()
                cursor.execute("DROP TABLE test_table")
        finally:
            if conn is not None:
                conn.close()
        if result is None:
            pytest.fail("PostgreSQL round-trip returned no row")
        tm.that(result[1], eq="test_record")

    @FlextInfraTestRunner.nodes.mark.docker
    @FlextInfraTestRunner.nodes.mark.integration
    @FlextInfraTestRunner.nodes.mark.usefixtures("redis_service")
    def test_redis_round_trips_string_and_list_values(self) -> None:
        """Values written to Redis are read back unchanged (real round-trip)."""
        client: redis.Redis[bytes] | None = None
        try:
            client = self._connect_redis()
            client.set("test_key", "test_value")
            tm.that(client.get("test_key"), eq=b"test_value")
            client.lpush("test_list", "item1")
            client.lpush("test_list", "item2")
            tm.that(client.llen("test_list"), eq=2)
            client.delete("test_key")
            client.delete("test_list")
            tm.that(client.get("test_key"), none=True)
        finally:
            if client is not None:
                client.close()
