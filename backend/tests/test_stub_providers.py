from decimal import Decimal

import pytest

from app.providers.remitly import RemitlyProvider
from app.providers.worldremit import WorldRemitProvider
from app.providers.xoom import XoomProvider

STUB_PROVIDER_CLASSES = [RemitlyProvider, WorldRemitProvider, XoomProvider]


@pytest.mark.parametrize("provider_cls", STUB_PROVIDER_CLASSES)
async def test_stub_provider_returns_a_quote_shaped_like_a_real_one(provider_cls: type) -> None:
    provider = provider_cls()

    quote = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("500")
    )

    assert quote.provider == provider.name
    assert quote.send_amount == Decimal("500")
    assert quote.receive_amount > 0
    assert quote.exchange_rate > 0
    assert quote.fee >= 0
    assert quote.delivery_method
    assert quote.delivery_time


@pytest.mark.parametrize("provider_cls", STUB_PROVIDER_CLASSES)
async def test_stub_provider_scales_receive_amount_with_send_amount(provider_cls: type) -> None:
    provider = provider_cls()

    small = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("100")
    )
    large = await provider.get_quote(
        send_country="US", receive_country="MX", send_amount=Decimal("1000")
    )

    assert large.receive_amount > small.receive_amount
