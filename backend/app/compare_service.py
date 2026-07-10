from __future__ import annotations

import asyncio
from decimal import Decimal

from app.models import ProviderError, RankedQuote
from app.providers.base import Provider
from app.ranking import rank_quotes


class CompareFailedError(Exception):
    def __init__(self, failures: list[ProviderError]) -> None:
        self.failures = failures
        provider_names = ", ".join(f.provider for f in failures)
        super().__init__(f"one or more providers failed: {provider_names}")


async def run_comparison(
    *,
    providers: list[Provider],
    send_country: str,
    receive_country: str,
    send_amount: Decimal,
    mid_market_rate: Decimal,
) -> list[RankedQuote]:
    results = await asyncio.gather(
        *(
            provider.get_quote(
                send_country=send_country,
                receive_country=receive_country,
                send_amount=send_amount,
            )
            for provider in providers
        ),
        return_exceptions=True,
    )

    failures = [r for r in results if isinstance(r, ProviderError)]
    if failures:
        raise CompareFailedError(failures)

    other_errors = [r for r in results if isinstance(r, BaseException)]
    if other_errors:
        raise other_errors[0]

    quotes = [r for r in results if not isinstance(r, BaseException)]

    return rank_quotes(quotes, mid_market_rate=mid_market_rate, send_amount=send_amount)
