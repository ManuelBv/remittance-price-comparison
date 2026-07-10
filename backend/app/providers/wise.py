from __future__ import annotations

from decimal import Decimal
from typing import Any

import httpx

from app.countries import currency_for
from app.models import ProviderError, ProviderQuote
from app.providers.base import Provider

_QUOTES_URL = "https://api.wise.com/v3/quotes"


class WiseProvider(Provider):
    name = "Wise"

    async def get_quote(
        self, *, send_country: str, receive_country: str, send_amount: Decimal
    ) -> ProviderQuote:
        source_currency = currency_for(send_country)
        target_currency = currency_for(receive_country)

        body = {
            "sourceCurrency": source_currency,
            "targetCurrency": target_currency,
            "sourceAmount": float(send_amount),
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(_QUOTES_URL, json=body)
        except httpx.HTTPError as exc:
            raise ProviderError(self.name, f"network error: {exc}") from exc

        if response.status_code != 200:
            raise ProviderError(self.name, f"unexpected status {response.status_code}")

        data = response.json()
        best_option = _pick_best_option(data.get("paymentOptions", []))

        if best_option is None:
            raise ProviderError(self.name, "no enabled payment options in quote")

        return ProviderQuote(
            provider=self.name,
            send_amount=send_amount,
            receive_amount=Decimal(str(best_option["targetAmount"])),
            exchange_rate=Decimal(str(data["rate"])),
            fee=Decimal(str(best_option["fee"]["total"])),
            delivery_method=best_option["payOut"],
            delivery_time=best_option["formattedEstimatedDelivery"],
        )


def _pick_best_option(options: list[dict[str, Any]]) -> dict[str, Any] | None:
    enabled = [opt for opt in options if not opt.get("disabled", False)]
    if not enabled:
        return None
    return max(enabled, key=lambda opt: opt["targetAmount"])
