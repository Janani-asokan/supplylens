import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from neo4j import AsyncDriver, AsyncGraphDatabase
from neo4j.exceptions import Neo4jError, ServiceUnavailable

from app.core.config import Settings
from app.core.errors import DatabaseUnavailableError

logger = logging.getLogger(__name__)


class GraphDatabase:
    def __init__(self, settings: Settings) -> None:
        self._database = settings.neo4j_database
        self._driver: AsyncDriver = AsyncGraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_username, settings.neo4j_password),
            connection_timeout=10,
            max_connection_pool_size=50,
            connection_acquisition_timeout=15,
            max_transaction_retry_time=10,
        )

    @asynccontextmanager
    async def session(self) -> AsyncIterator:
        async with self._driver.session(database=self._database) as session:
            yield session

    async def verify(self) -> None:
        try:
            await self._driver.verify_connectivity()
        except (ServiceUnavailable, Neo4jError, OSError) as exc:
            logger.warning("Graph database connectivity check failed: %s", type(exc).__name__)
            raise DatabaseUnavailableError("The graph database is currently unavailable.") from exc

    async def close(self) -> None:
        await self._driver.close()

