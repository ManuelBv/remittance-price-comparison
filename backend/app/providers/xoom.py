from __future__ import annotations

from decimal import Decimal

from app.providers._stub_base import StubProvider


class XoomProvider(StubProvider):
    """STUB — see StubProvider docstring. Real Xoom quote endpoint not yet found."""

    name = "Xoom"
    fx_margin_pct = Decimal("0.018")
    flat_fee = Decimal("4.99")
    delivery_method = "cash_pickup"
    delivery_time = "within hours"
