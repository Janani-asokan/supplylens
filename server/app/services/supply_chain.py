import asyncio
import time
from typing import Any

from app.models.schemas import (
    AlternativeSupplier,
    DashboardResponse,
    GraphEdge,
    GraphNode,
    GraphResponse,
    ImpactAnalysisResponse,
    ImpactedSupplier,
    ProductSummary,
    RiskSummary,
    SummaryMetric,
)


def _props(value: Any) -> dict:
    return dict(value) if value is not None else {}


class SupplyChainService:
    def __init__(self, repository, dashboard_cache_seconds: int = 30) -> None:
        self._repository = repository
        self._dashboard_cache_seconds = dashboard_cache_seconds
        self._dashboard_cache: dict[tuple[int, int, int], tuple[float, DashboardResponse]] = {}
        self._cache_lock = asyncio.Lock()

    async def dashboard(
        self, product_limit: int = 50, product_offset: int = 0, risk_limit: int = 25
    ) -> DashboardResponse:
        cache_key = (product_limit, product_offset, risk_limit)
        now = time.monotonic()
        cached = self._dashboard_cache.get(cache_key)
        if cached and cached[0] > now:
            return cached[1]
        async with self._cache_lock:
            now = time.monotonic()
            cached = self._dashboard_cache.get(cache_key)
            if cached and cached[0] > now:
                return cached[1]
            response = await self._load_dashboard(product_limit, product_offset, risk_limit)
            if self._dashboard_cache_seconds:
                self._dashboard_cache[cache_key] = (now + self._dashboard_cache_seconds, response)
                if len(self._dashboard_cache) > 100:
                    self._dashboard_cache = {cache_key: self._dashboard_cache[cache_key]}
            return response

    async def _load_dashboard(
        self, product_limit: int, product_offset: int, risk_limit: int
    ) -> DashboardResponse:
        products, risks, counts = await self._repository.dashboard(product_limit, product_offset, risk_limit)
        return DashboardResponse(
            metrics=[
                SummaryMetric(label="Products mapped", value=counts.get("products", 0), detail="Across the portfolio"),
                SummaryMetric(label="Supplier network", value=counts.get("suppliers", 0), detail="Tier 1 and upstream"),
                SummaryMetric(label="Facilities", value=counts.get("facilities", 0), detail="Production locations"),
                SummaryMetric(label="Priority risks", value=counts.get("active_risks", 0), detail="High or critical"),
            ],
            products=[ProductSummary(**row) for row in products],
            risks=[RiskSummary(**row) for row in risks],
        )

    async def product_impact(self, product_id: str) -> ImpactAnalysisResponse:
        row = await self._repository.product_impact(product_id)
        product = _props(row["p"])
        risk_values = [_props(risk) for risk in row.get("risks", []) if risk is not None]
        supplier_values: list[ImpactedSupplier] = []
        for entry in row.get("supplier_paths", []):
            supplier = _props(entry.get("supplier"))
            if not supplier:
                continue
            supplier_values.append(
                ImpactedSupplier(
                    id=supplier["id"], name=supplier["name"], country=supplier["country"],
                    tier=supplier.get("tier", 1), exposure_path=entry.get("path", []),
                    risk_level=supplier.get("risk_level", "low"),
                )
            )
        unique_suppliers = {supplier.id: supplier for supplier in supplier_values}
        risks = [RiskSummary(**risk, affected_products=1) for risk in risk_values]
        graph = self._build_graph(product, list(unique_suppliers.values()), row.get("materials", []), risks)
        severity_order = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        risk_level = max((risk.severity for risk in risks), key=lambda level: severity_order[level], default="low")
        return ImpactAnalysisResponse(
            product=ProductSummary(
                **product, supplier_count=len(unique_suppliers), risk_count=len(risks), risk_level=risk_level
            ),
            suppliers=list(unique_suppliers.values()), materials=row.get("materials", []), risks=risks, graph=graph,
        )

    async def alternatives(self, product_id: str, min_reliability: float, limit: int) -> list[AlternativeSupplier]:
        rows = await self._repository.alternatives(product_id, min_reliability, limit)
        return [AlternativeSupplier(**row) for row in rows]

    @staticmethod
    def _build_graph(product: dict, suppliers: list[ImpactedSupplier], materials: list[str], risks: list[RiskSummary]) -> GraphResponse:
        nodes = [GraphNode(id=product["id"], label=product["name"], type="product", meta=product["category"])]
        edges: list[GraphEdge] = []
        for supplier in suppliers:
            nodes.append(GraphNode(id=supplier.id, label=supplier.name, type="supplier", meta=supplier.country, risk_level=supplier.risk_level))
            edges.append(GraphEdge(source=supplier.id, target=product["id"], relationship="supplies"))
        for index, material in enumerate(materials):
            material_id = f"material-{index}"
            nodes.append(GraphNode(id=material_id, label=material, type="material", meta="Required material"))
            edges.append(GraphEdge(source=material_id, target=product["id"], relationship="required by"))
        for risk in risks:
            nodes.append(GraphNode(id=risk.id, label=risk.name, type="risk", meta=risk.region, risk_level=risk.severity))
            edges.append(GraphEdge(source=risk.id, target=product["id"], relationship="exposes"))
        return GraphResponse(nodes=nodes, edges=edges)
