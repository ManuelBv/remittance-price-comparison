import pytest

from app.countries import (
    RECEIVE_COUNTRIES,
    SEND_COUNTRIES,
    UnknownCountryError,
    currency_for,
)


def test_currency_for_known_country() -> None:
    assert currency_for("US") == "USD"
    assert currency_for("MX") == "MXN"


def test_currency_for_unknown_country_raises() -> None:
    with pytest.raises(UnknownCountryError):
        currency_for("ZZ")


def test_send_countries_are_subset_of_receive_countries() -> None:
    assert SEND_COUNTRIES.issubset(RECEIVE_COUNTRIES)


def test_mexico_and_india_are_receive_only() -> None:
    assert "MX" not in SEND_COUNTRIES
    assert "IN" not in SEND_COUNTRIES
    assert "MX" in RECEIVE_COUNTRIES
    assert "IN" in RECEIVE_COUNTRIES
