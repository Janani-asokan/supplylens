from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.middleware import ProductionSecurityMiddleware, RateLimitMiddleware


def production_settings() -> Settings:
    return Settings(
        _env_file=None,
        app_env="production",
        neo4j_uri="bolt+s://example.databases.cognodb.cloud",
        neo4j_password="database-secret",
        cors_origins="https://supply.example",
        allowed_hosts="testserver",
        basic_auth_username="reviewer",
        basic_auth_password="strong-reviewer-secret",
        basic_auth_enabled=True,
    )


def test_production_auth_and_security_headers():
    app = FastAPI()
    app.add_middleware(ProductionSecurityMiddleware, settings=production_settings())

    @app.get("/private")
    async def private():
        return {"ok": True}

    client = TestClient(app)
    assert client.get("/private").status_code == 401
    response = client.get("/private", auth=("reviewer", "strong-reviewer-secret"))
    assert response.status_code == 200
    assert response.headers["strict-transport-security"].startswith("max-age=")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["content-security-policy"].startswith("default-src 'self'")


def test_rate_limit_returns_retry_after():
    settings = Settings(_env_file=None, rate_limit_requests=10, rate_limit_window_seconds=60)
    app = FastAPI()
    app.add_middleware(RateLimitMiddleware, settings=settings)

    @app.get("/api/v1/data")
    async def data():
        return {"ok": True}

    client = TestClient(app)
    for _ in range(10):
        assert client.get("/api/v1/data").status_code == 200
    response = client.get("/api/v1/data")
    assert response.status_code == 429
    assert int(response.headers["retry-after"]) >= 1
