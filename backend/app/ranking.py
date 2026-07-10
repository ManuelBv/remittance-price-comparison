from __future__ import annotations

from decimal import Decimal

from app.models import ProviderQuote, RankedQuote


def rank_quotes(
    quotes: list[ProviderQuote],
    *,
    mid_market_rate: Decimal,
    send_amount: Decimal,
) -> list[RankedQuote]:
    benchmark_value = send_amount * mid_market_rate

    ranked = [
        RankedQuote(
            provider=quote.provider,
            receive_amount=quote.receive_amount,
            total_cost=benchmark_value - quote.receive_amount,
            exchange_rate=quote.exchange_rate,
            fee=quote.fee,
            delivery_method=quote.delivery_method,
            delivery_time=quote.delivery_time,
        )
        for quote in quotes
    ]

    return sorted(ranked, key=lambda r: (r.total_cost, r.provider))
