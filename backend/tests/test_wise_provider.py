from decimal import Decimal

import httpx
import pytest
import respx

from app.models import ProviderError
from app.providers.wise import WiseProvider

QUOTES_URL = "https://api.wise.com/v3/quotes"


def _wise_response(
    *,
    rate: float = 17.1436,
    best_target_amount: float = 8560.23,
    best_fee: float = 8.99,
    best_delivery: str = "in 1 day",
    payout: str = "BANK_TRANSFER",
) -> dict:
    return {
        "sourceAmount": 500.0,
        "sourceCurrency": "USD",
        "targetCurrency": "MXN",
        "rate": rate,
        "paymentOptions": [
            {
                "sourceAmount": 500.0,
                "targetAmount": best_target_amount,
                "payIn": "BANK_TRANSFER",
                "payOut": payout,
                "formattedEstimatedDelivery": best_delivery,
                "disabled": False,
                "fee": {"total": best_fee},
            },
            {
                "sourceAmount": 500.0,
                "targetAmount": best_target_amount - 200,
                "payIn": "CREDIT",
                "payOut": payout,
                "formattedEstimatedDelivery": "in 30 minutes",
                "disabled": False,
                "fee": {"total": best_fee + 25},
            },
        ],
    }


@respx.mock
async def test_returns_quote_using_best_non_disabled_payment_option() -> None:
    respx.post(QUOTES_URL).mock(return_value=httpx.Response(200, json=_wise_response()))
    provider = WiseProvider()

    quote = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("500")
    )

    assert quote.provider == "Wise"
    assert quote.receive_amount == Decimal("8560.23")
    assert quote.fee == Decimal("8.99")
    assert quote.exchange_rate == Decimal("17.1436")
    assert quote.delivery_method == "BANK_TRANSFER"
    assert quote.delivery_time == "in 1 day"


@respx.mock
async def test_picks_highest_target_amount_among_enabled_options() -> None:
    response = _wise_response()
    response["paymentOptions"][0]["targetAmount"] = 8000.0
    response["paymentOptions"][1]["targetAmount"] = 8600.0
    response["paymentOptions"][1]["disabled"] = False
    respx.post(QUOTES_URL).mock(return_value=httpx.Response(200, json=response))
    provider = WiseProvider()

    quote = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("500")
    )

    assert quote.receive_amount == Decimal("8600.0")


@respx.mock
async def test_skips_disabled_payment_options() -> None:
    response = _wise_response()
    response["paymentOptions"][0]["disabled"] = True
    response["paymentOptions"][0]["targetAmount"] = 9999.0
    respx.post(QUOTES_URL).mock(return_value=httpx.Response(200, json=response))
    provider = WiseProvider()

    quote = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("500")
    )

    assert quote.receive_amount != Decimal("9999.0")


@respx.mock
async def test_raises_provider_error_when_no_enabled_payment_options() -> None:
    response = _wise_response()
    for option in response["paymentOptions"]:
        option["disabled"] = True
    respx.post(QUOTES_URL).mock(return_value=httpx.Response(200, json=response))
    provider = WiseProvider()

    with pytest.raises(ProviderError):
        await provider.get_quote(
            send_country="US", receive_country="MX", send_amount=Decimal("500")
        )


@respx.mock
async def test_raises_provider_error_on_non_200_response() -> None:
    respx.post(QUOTES_URL).mock(return_value=httpx.Response(400, json={"error": "bad request"}))
    provider = WiseProvider()

    with pytest.raises(ProviderError):
        await provider.get_quote(
            send_country="US", receive_country="MX", send_amount=Decimal("500")
        )


@respx.mock
async def test_raises_provider_error_on_network_failure() -> None:
    respx.post(QUOTES_URL).mock(side_effect=httpx.ConnectError("boom"))
    provider = WiseProvider()

    with pytest.raises(ProviderError):
        await provider.get_quote(
            send_country="US", receive_country="MX", send_amount=Decimal("500")
        )
