from decimal import Decimal

import pytest

from app.models import ProviderError, ProviderQuote
from app.providers.base import Provider


class _FakeProvider(Provider):
    name = "Fake"

    async def get_quote(
        self, *, send_country: str, receive_country: str, send_amount: Decimal
    ) -> ProviderQuote:
        return ProviderQuote(
            provider=self.name,
            send_amount=send_amount,
            receive_amount=send_amount * Decimal("2"),
            exchange_rate=Decimal("2"),
            fee=Decimal("0"),
            delivery_method="bank_deposit",
            delivery_time="1 day",
        )


async def test_provider_subclass_returns_a_quote() -> None:
    provider = _FakeProvider()

    quote = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("100")
    )

    assert quote.provider == "Fake"
    assert quote.receive_amount == Decimal("200")


def test_provider_base_cannot_be_instantiated_directly() -> None:
    with pytest.raises(TypeError):
        Provider()  # type: ignore[abstract]


def test_provider_error_carries_provider_name() -> None:
    error = ProviderError("Fake", "timed out")

    assert error.provider == "Fake"
    assert "Fake" in str(error)
