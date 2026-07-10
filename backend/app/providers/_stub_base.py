from __future__ import annotations

from decimal import Decimal

from app.countries import currency_for
from app.fx import get_mid_market_rate
from app.models import ProviderQuote
from app.providers.base import Provider


class StubProvider(Provider):
    """
    NOT a real integration. Returns deterministic, plausible-looking quotes
    derived from the live mid-market rate plus a fixed synthetic margin/fee.

    Real endpoint recon for this provider was blocked: its pricing calculator
    is a JS-rendered SPA and no browser-automation tool was available in the
    session that built this. Replace with a real HTTP integration (see
    WiseProvider for the pattern) once the actual quote endpoint is known.
    """

    fx_margin_pct: Decimal
    flat_fee: Decimal
    delivery_method: str
    delivery_time: str

    async def get_quote(
        self, *, send_country: str, receive_country: str, send_amount: Decimal
    ) -> ProviderQuote:
        source_currency = currency_for(send_country)
        target_currency = currency_for(receive_country)

        mid_market_rate = await get_mid_market_rate(
            base_currency=source_currency, quote_currency=target_currency
        )

        effective_rate = mid_market_rate * (Decimal("1") - self.fx_margin_pct)
        receive_amount = (send_amount - self.flat_fee) * effective_rate

        return ProviderQuote(
            provider=self.name,
            send_amount=send_amount,
            receive_amount=receive_amount,
            exchange_rate=effective_rate,
            fee=self.flat_fee,
            delivery_method=self.delivery_method,
            delivery_time=self.delivery_time,
        )
