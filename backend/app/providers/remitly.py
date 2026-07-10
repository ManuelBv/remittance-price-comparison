from __future__ import annotations

from decimal import Decimal

from app.providers._stub_base import StubProvider


class RemitlyProvider(StubProvider):
    """STUB — see StubProvider docstring. Real Remitly quote endpoint not yet found."""

    name = "Remitly"
    fx_margin_pct = Decimal("0.015")
    flat_fee = Decimal("3.99")
    delivery_method = "bank_deposit"
    delivery_time = "within minutes"
