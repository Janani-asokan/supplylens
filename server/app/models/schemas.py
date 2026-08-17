from typing import Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "medium", "high", "critical"]


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["connected", "unavailable"]


class SummaryMetric(BaseModel):
    label: str
    value: int
    detail: str


class ProductSummary(BaseModel):
    id: str
    name: str
    category: str
    sku: str
    supplier_count: int = 0
    risk_count: int = 0
    risk_level: RiskLevel = "low"


class RiskSummary(BaseModel):
    id: str
    name: str
    severity: RiskLevel
    region: str
    affected_products: int
    description: str


class DashboardResponse(BaseModel):
    metrics: list[SummaryMetric]
    products: list[ProductSummary]
    risks: list[RiskSummary]


class GraphNode(BaseModel):
    id: str
    label: str
    type: Literal["product", "supplier", "facility", "material", "risk"]
    meta: str = ""
    risk_level: RiskLevel | None = None


class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class ImpactedSupplier(BaseModel):
    id: str
    name: str
    country: str
    tier: int
    exposure_path: list[str]
    risk_level: RiskLevel


class ImpactAnalysisResponse(BaseModel):
    product: ProductSummary
    suppliers: list[ImpactedSupplier]
    materials: list[str]
    risks: list[RiskSummary]
    graph: GraphResponse


class AlternativeSupplier(BaseModel):
    id: str
    name: str
    country: str
    material: str
    reliability_score: float = Field(ge=0, le=100)
    lead_time_days: int
    current_products: int


class NetworkResponse(BaseModel):
    graph: GraphResponse
    node_counts: dict[str, int]


class ScenarioSupplier(BaseModel):
    id: str
    name: str
    country: str
    tier: int


class ScenarioProduct(BaseModel):
    id: str
    name: str
    sku: str
    dependency: str
    alternative_count: int


class ScenarioResponse(BaseModel):
    supplier: ScenarioSupplier
    affected_products: list[ScenarioProduct]
    total_affected: int
    coverage_percent: float = Field(ge=0, le=100)
    severity: RiskLevel
