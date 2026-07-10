from decimal import Decimal

import pytest

from app.compare_service import CompareFailedError, run_comparison
from app.models import ProviderError, ProviderQuote
from app.providers.base import Provider


class _OkProvider(Provider):
    def __init__(self, name: str, receive_amount: str, rate: str, fee: str) -> None:
        self.name = name
        self._receive_amount = Decimal(receive_amount)
        self._rate = Decimal(rate)
        self._fee = Decimal(fee)

    async def get_quote(
        self, *, send_country: str, receive_country: str, send_amount: Decimal
    ) -> ProviderQuote:
        return ProviderQuote(
            provider=self.name,
            send_amount=send_amount,
            receive_amount=self._receive_amount,
            exchange_rate=self._rate,
            fee=self._fee,
            delivery_method="bank_deposit",
            delivery_time="1 day",
        )


class _FailingProvider(Provider):
    name = "Broken"

    async def get_quote(
        self, *, send_country: str, receive_country: str, send_amount: Decimal
    ) -> ProviderQuote:
        raise ProviderError(self.name, "corridor not supported")


async def test_returns_ranked_quotes_when_all_providers_succeed() -> None:
    providers = [
        _OkProvider("A", receive_amount="9000", rate="18.0", fee="0"),
        _OkProvider("B", receive_amount="9500", rate="19.0", fee="0"),
    ]

    result = await run_comparison(
        providers=providers,
        send_country="US",
        receive_country="MX",
        send_amount=Decimal("500"),
        mid_market_rate=Decimal("20.0"),
    )

    assert [r.provider for r in result] == ["B", "A"]


async def test_raises_when_any_provider_fails_strict_all_or_nothing() -> None:
    providers = [
        _OkProvider("A", receive_amount="9000", rate="18.0", fee="0"),
        _FailingProvider(),
    ]

    with pytest.raises(CompareFailedError):
        await run_comparison(
            providers=providers,
            send_country="US",
            receive_country="MX",
            send_amount=Decimal("500"),
            mid_market_rate=Decimal("20.0"),
        )


async def test_raises_when_all_providers_fail() -> None:
    providers = [_FailingProvider()]

    with pytest.raises(CompareFailedError):
        await run_comparison(
            providers=providers,
            send_country="US",
            receive_country="MX",
            send_amount=Decimal("500"),
            mid_market_rate=Decimal("20.0"),
        )
