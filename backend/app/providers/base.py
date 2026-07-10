from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal

from app.models import ProviderQuote


class Provider(ABC):
    name: str

    @abstractmethod
    async def get_quote(
        self, *, send_country: str, receive_country: str, send_amount: Decimal
    ) -> ProviderQuote:
        """Fetch a live quote. Raises ProviderError on failure or unsupported corridor."""
