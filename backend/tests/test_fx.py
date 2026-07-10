from decimal import Decimal

import httpx
import pytest
import respx

from app.fx import FxLookupError, get_mid_market_rate

BASE_URL = "https://open.er-api.com/v6/latest"


@respx.mock
async def test_returns_mid_market_rate_for_currency_pair() -> None:
    respx.get(f"{BASE_URL}/USD").mock(
        return_value=httpx.Response(
            200,
            json={"result": "success", "rates": {"MXN": 18.7321, "EUR": 0.92}},
        )
    )

    rate = await get_mid_market_rate(base_currency="USD", quote_currency="MXN")

    assert rate == Decimal("18.7321")


@respx.mock
async def test_raises_when_quote_currency_not_in_response() -> None:
    respx.get(f"{BASE_URL}/USD").mock(
        return_value=httpx.Response(200, json={"result": "success", "rates": {"EUR": 0.92}})
    )

    with pytest.raises(FxLookupError):
        await get_mid_market_rate(base_currency="USD", quote_currency="MXN")


@respx.mock
async def test_raises_on_non_200_response() -> None:
    respx.get(f"{BASE_URL}/USD").mock(return_value=httpx.Response(503))

    with pytest.raises(FxLookupError):
        await get_mid_market_rate(base_currency="USD", quote_currency="MXN")


@respx.mock
async def test_raises_on_network_error() -> None:
    respx.get(f"{BASE_URL}/USD").mock(side_effect=httpx.ConnectError("boom"))

    with pytest.raises(FxLookupError):
        await get_mid_market_rate(base_currency="USD", quote_currency="MXN")
