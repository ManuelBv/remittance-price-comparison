from __future__ import annotations

from decimal import Decimal

import httpx

_BASE_URL = "https://open.er-api.com/v6/latest"


class FxLookupError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)


async def get_mid_market_rate(*, base_currency: str, quote_currency: str) -> Decimal:
    url = f"{_BASE_URL}/{base_currency}"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)
    except httpx.HTTPError as exc:
        raise FxLookupError(f"network error fetching rate for {base_currency}: {exc}") from exc

    if response.status_code != 200:
        raise FxLookupError(
            f"fx provider returned status {response.status_code} for {base_currency}"
        )

    body = response.json()
    rates = body.get("rates", {})

    if quote_currency not in rates:
        raise FxLookupError(f"no rate for {quote_currency} in response for base {base_currency}")

    return Decimal(str(rates[quote_currency]))
