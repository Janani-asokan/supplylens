import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.routes import router
from app.core.config import get_settings
from app.core.errors import DatabaseUnavailableError, ResourceNotFoundError
from app.core.logging import configure_logging
from app.core.middleware import ProductionSecurityMiddleware, RateLimitMiddleware
from app.db.driver import GraphDatabase
from app.db.repository import SupplyChainRepository
from app.services.supply_chain import SupplyChainService

configure_logging()
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    graph_db = GraphDatabase(settings)
    app.state.graph_db = graph_db
    repository = SupplyChainRepository(graph_db, settings.query_timeout_seconds)
    app.state.supply_chain_service = SupplyChainService(repository, settings.dashboard_cache_seconds)
    yield
    await graph_db.close()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Graph-powered supply chain resilience API.",
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type", "X-Request-ID"],
)
app.add_middleware(RateLimitMiddleware, settings=settings)
app.add_middleware(ProductionSecurityMiddleware, settings=settings)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts)
app.include_router(router, prefix=settings.api_prefix)


@app.exception_handler(DatabaseUnavailableError)
async def database_unavailable(_: Request, exc: DatabaseUnavailableError) -> JSONResponse:
    logger.error("Database request failed", exc_info=exc)
    return JSONResponse(status_code=503, content={"code": "database_unavailable", "message": str(exc)})


@app.exception_handler(ResourceNotFoundError)
async def resource_not_found(_: Request, exc: ResourceNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"code": "not_found", "message": str(exc)})


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {"service": settings.app_name, "status": "running"}


static_dir = Path(__file__).resolve().parents[1] / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")
