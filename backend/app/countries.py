from __future__ import annotations

CURRENCY_BY_COUNTRY: dict[str, str] = {
    "US": "USD",
    "UK": "GBP",
    "CA": "CAD",
    "RO": "RON",
    "MX": "MXN",
    "IN": "INR",
}

SEND_COUNTRIES: frozenset[str] = frozenset({"US", "UK", "CA", "RO"})
RECEIVE_COUNTRIES: frozenset[str] = frozenset({"US", "UK", "CA", "RO", "MX", "IN"})


class UnknownCountryError(Exception):
    def __init__(self, country: str) -> None:
        self.country = country
        super().__init__(f"unknown country code: {country}")


def currency_for(country: str) -> str:
    try:
        return CURRENCY_BY_COUNTRY[country]
    except KeyError as exc:
        raise UnknownCountryError(country) from exc
