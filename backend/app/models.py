from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class CompareRequest:
    send_country: str
    receive_country: str
    send_amount: Decimal
    send_currency: str
    receive_currency: str


@dataclass(frozen=True, slots=True)
class ProviderQuote:
    provider: str
    send_amount: Decimal
    receive_amount: Decimal
    exchange_rate: Decimal
    fee: Decimal
    delivery_method: str
    delivery_time: str


@dataclass(frozen=True, slots=True)
class RankedQuote:
    provider: str
    receive_amount: Decimal
    total_cost: Decimal
    exchange_rate: Decimal
    fee: Decimal
    delivery_method: str
    delivery_time: str


class ProviderError(Exception):
    def __init__(self, provider: str, message: str) -> None:
        self.provider = provider
        super().__init__(f"{provider}: {message}")
