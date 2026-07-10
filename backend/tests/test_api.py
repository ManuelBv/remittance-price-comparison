from decimal import Decimal

import httpx
import pytest

from app.compare_service import CompareFailedError
from app.main import app, get_comparison_runner
from app.models import ProviderError, RankedQuote


async def _fake_runner_success(**kwargs: object) -> list[RankedQuote]:
    return [
        RankedQuote(
            provider="Wise",
            receive_amount=Decimal("9600"),
            total_cost=Decimal("400"),
            exchange_rate=Decimal("19.8"),
            fee=Decimal("10"),
            delivery_method="bank_deposit",
            delivery_time="1 day",
        ),
        RankedQuote(
            provider="Remitly",
            receive_amount=Decimal("9500"),
            total_cost=Decimal("500"),
            exchange_rate=Decimal("19.6"),
            fee=Decimal("5"),
            delivery_method="bank_deposit",
            delivery_time="minutes",
        ),
    ]


async def _fake_runner_failure(**kwargs: object) -> list[RankedQuote]:
    raise CompareFailedError([ProviderError("Xoom", "timeout")])


@pytest.fixture
def client_factory():
    def _make(runner):
        app.dependency_overrides[get_comparison_runner] = lambda: runner
        transport = httpx.ASGITransport(app=app)
        return httpx.AsyncClient(transport=transport, base_url="http://test")

    yield _make
    app.dependency_overrides.clear()


async def test_compare_returns_ranked_results(client_factory) -> None:
    async with client_factory(_fake_runner_success) as client:
        response = await client.post(
            "/compare",
            json={
                "send_country": "US",
                "receive_country": "MX",
                "send_amount": "500",
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert [q["provider"] for q in body["quotes"]] == ["Wise", "Remitly"]


async def test_compare_returns_502_when_any_provider_fails(client_factory) -> None:
    async with client_factory(_fake_runner_failure) as client:
        response = await client.post(
            "/compare",
            json={
                "send_country": "US",
                "receive_country": "MX",
                "send_amount": "500",
            },
        )

    assert response.status_code == 502
    assert "error" in response.json()


async def test_compare_rejects_unknown_send_country(client_factory) -> None:
    async with client_factory(_fake_runner_success) as client:
        response = await client.post(
            "/compare",
            json={
                "send_country": "ZZ",
                "receive_country": "MX",
                "send_amount": "500",
            },
        )

    assert response.status_code == 422


async def test_compare_rejects_receive_only_country_as_sender(client_factory) -> None:
    async with client_factory(_fake_runner_success) as client:
        response = await client.post(
            "/compare",
            json={
                "send_country": "MX",
                "receive_country": "US",
                "send_amount": "500",
            },
        )

    assert response.status_code == 422


async def test_compare_rejects_non_positive_amount(client_factory) -> None:
    async with client_factory(_fake_runner_success) as client:
        response = await client.post(
            "/compare",
            json={
                "send_country": "US",
                "receive_country": "MX",
                "send_amount": "0",
            },
        )

    assert response.status_code == 422


async def test_compare_rejects_same_country_corridor(client_factory) -> None:
    async with client_factory(_fake_runner_success) as client:
        response = await client.post(
            "/compare",
            json={
                "send_country": "US",
                "receive_country": "US",
                "send_amount": "500",
            },
        )

    assert response.status_code == 422
