from __future__ import annotations

from decimal import Decimal

from app.providers._stub_base import StubProvider


class WorldRemitProvider(StubProvider):
    """STUB — see StubProvider docstring. Real WorldRemit quote endpoint not yet found."""

    name = "WorldRemit"
    fx_margin_pct = Decimal("0.021")
    flat_fee = Decimal("2.99")
    delivery_method = "bank_deposit"
    delivery_time = "1-2 days"
