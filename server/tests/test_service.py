import pytest

from app.services.supply_chain import SupplyChainService


class FakeRepository:
    async def dashboard(self, product_limit=50, product_offset=0, risk_limit=25):
        return (
            [{"id": "p1", "name": "Product", "category": "Test", "sku": "T-1", "supplier_count": 2, "risk_count": 1, "risk_level": "high"}],
            [{"id": "r1", "name": "Risk", "severity": "high", "region": "Global", "affected_products": 1, "description": "Test risk"}],
            {"products": 1, "suppliers": 2, "facilities": 1, "active_risks": 1},
        )


@pytest.mark.asyncio
async def test_dashboard_maps_repository_data():
    result = await SupplyChainService(FakeRepository()).dashboard()
    assert result.metrics[0].value == 1
    assert result.products[0].risk_level == "high"
    assert result.risks[0].affected_products == 1


@pytest.mark.asyncio
async def test_dashboard_is_cached():
    repository = FakeRepository()
    repository.calls = 0
    original = repository.dashboard

    async def counted_dashboard(product_limit=50, product_offset=0, risk_limit=25):
        repository.calls += 1
        return await original(product_limit, product_offset, risk_limit)

    repository.dashboard = counted_dashboard
    service = SupplyChainService(repository, dashboard_cache_seconds=30)
    await service.dashboard()
    await service.dashboard()
    assert repository.calls == 1
