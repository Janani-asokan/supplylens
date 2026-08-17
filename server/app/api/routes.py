from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response

from app.models.schemas import AlternativeSupplier, DashboardResponse, HealthResponse, ImpactAnalysisResponse, NetworkResponse, ScenarioResponse, ScenarioSupplier
from app.services.supply_chain import SupplyChainService

router = APIRouter()


def get_service(request: Request) -> SupplyChainService:
    return request.app.state.supply_chain_service


Service = Annotated[SupplyChainService, Depends(get_service)]


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health(request: Request, response: Response) -> HealthResponse:
    try:
        await request.app.state.graph_db.verify()
        return HealthResponse(status="ok", database="connected")
    except Exception:
        response.status_code = 503
        return HealthResponse(status="degraded", database="unavailable")


@router.get("/dashboard", response_model=DashboardResponse, tags=["supply-chain"])
async def dashboard(
    service: Service,
    product_limit: Annotated[int, Query(ge=1, le=100)] = 50,
    product_offset: Annotated[int, Query(ge=0, le=100_000)] = 0,
    risk_limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> DashboardResponse:
    return await service.dashboard(product_limit, product_offset, risk_limit)


@router.get("/products/{product_id}/impact", response_model=ImpactAnalysisResponse, tags=["supply-chain"])
async def product_impact(product_id: str, service: Service) -> ImpactAnalysisResponse:
    return await service.product_impact(product_id)


@router.get("/products/{product_id}/alternatives", response_model=list[AlternativeSupplier], tags=["supply-chain"])
async def alternatives(
    product_id: str,
    service: Service,
    min_reliability: Annotated[float, Query(ge=0, le=100)] = 75,
    limit: Annotated[int, Query(ge=1, le=25)] = 10,
) -> list[AlternativeSupplier]:
    return await service.alternatives(product_id, min_reliability, limit)


@router.get("/network", response_model=NetworkResponse, tags=["supply-chain"])
async def network(service: Service, limit: Annotated[int, Query(ge=1, le=500)] = 250) -> NetworkResponse:
    return await service.network(limit)


@router.get("/scenarios/suppliers", response_model=list[ScenarioSupplier], tags=["scenarios"])
async def scenario_suppliers(service: Service) -> list[ScenarioSupplier]:
    return await service.scenario_suppliers()


@router.get("/scenarios/supplier-disruption", response_model=ScenarioResponse, tags=["scenarios"])
async def supplier_disruption(
    service: Service,
    supplier_id: Annotated[str, Query(min_length=1, max_length=100)],
    min_reliability: Annotated[float, Query(ge=0, le=100)] = 80,
) -> ScenarioResponse:
    return await service.supplier_disruption(supplier_id, min_reliability)
