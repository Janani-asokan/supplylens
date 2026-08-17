from neo4j import Query
from neo4j.exceptions import Neo4jError, ServiceUnavailable

from app.core.errors import DatabaseUnavailableError, ResourceNotFoundError
from app.db import queries


class SupplyChainRepository:
    def __init__(self, graph_db, query_timeout_seconds: float = 15.0) -> None:
        self._db = graph_db
        self._query_timeout_seconds = query_timeout_seconds

    async def _execute(self, query: str, parameters: dict | None = None) -> list[dict]:
        try:
            async with self._db.session() as session:
                result = await session.run(Query(query, timeout=self._query_timeout_seconds), parameters or {})
                return [record.data() async for record in result]
        except (ServiceUnavailable, Neo4jError, OSError) as exc:
            raise DatabaseUnavailableError("The graph database is currently unavailable.") from exc

    async def dashboard(
        self, product_limit: int = 50, product_offset: int = 0, risk_limit: int = 25
    ) -> tuple[list[dict], list[dict], dict]:
        products = await self._execute(
            queries.DASHBOARD_PRODUCTS,
            {"product_limit": product_limit, "product_offset": product_offset},
        )
        risks = await self._execute(queries.DASHBOARD_RISKS, {"risk_limit": risk_limit})
        counts = await self._execute(queries.DASHBOARD_COUNTS)
        return products, risks, counts[0] if counts else {}

    async def product_impact(self, product_id: str) -> dict:
        rows = await self._execute(queries.PRODUCT_IMPACT, {"product_id": product_id})
        if not rows:
            raise ResourceNotFoundError(f"Product '{product_id}' was not found.")
        return rows[0]

    async def alternatives(self, product_id: str, min_reliability: float, limit: int) -> list[dict]:
        return await self._execute(
            queries.ALTERNATIVE_SUPPLIERS,
            {"product_id": product_id, "min_reliability": min_reliability, "limit": limit},
        )

    async def network(self, limit: int) -> list[dict]:
        return await self._execute(queries.NETWORK_OVERVIEW, {"limit": limit})

    async def scenario_suppliers(self) -> list[dict]:
        return await self._execute(queries.SCENARIO_SUPPLIERS)

    async def supplier_disruption(self, supplier_id: str, min_reliability: float) -> list[dict]:
        return await self._execute(
            queries.SUPPLIER_DISRUPTION,
            {"supplier_id": supplier_id, "min_reliability": min_reliability},
        )
