from decimal import Decimal

from app.models import ProviderQuote
from app.ranking import rank_quotes


def _quote(provider: str, receive_amount: str, rate: str, fee: str) -> ProviderQuote:
    return ProviderQuote(
        provider=provider,
        send_amount=Decimal("500"),
        receive_amount=Decimal(receive_amount),
        exchange_rate=Decimal(rate),
        fee=Decimal(fee),
        delivery_method="bank_deposit",
        delivery_time="1-2 days",
    )


def test_ranks_by_lowest_total_cost_to_recipient() -> None:
    mid_market_rate = Decimal("20.0")
    send_amount = Decimal("500")
    quotes = [
        # cheap fee, bad rate -> hides a large fx margin
        _quote("HiddenMarkup", receive_amount="9000", rate="18.5", fee="0"),
        # transparent fee, near mid-market rate -> lowest true cost
        _quote("Transparent", receive_amount="9600", rate="19.8", fee="10"),
        # worst of both
        _quote("Expensive", receive_amount="8500", rate="17.5", fee="15"),
    ]

    ranked = rank_quotes(quotes, mid_market_rate=mid_market_rate, send_amount=send_amount)

    assert [r.provider for r in ranked] == ["Transparent", "HiddenMarkup", "Expensive"]


def test_total_cost_equals_send_value_at_mid_market_minus_received_value() -> None:
    mid_market_rate = Decimal("20.0")
    send_amount = Decimal("500")
    quote = _quote("Acme", receive_amount="9000", rate="18.5", fee="0")

    ranked = rank_quotes([quote], mid_market_rate=mid_market_rate, send_amount=send_amount)

    # benchmark value = 500 * 20.0 = 10000; received = 9000 -> total cost = 1000
    assert ranked[0].total_cost == Decimal("1000")


def test_empty_quote_list_returns_empty_ranking() -> None:
    assert rank_quotes([], mid_market_rate=Decimal("20.0"), send_amount=Decimal("500")) == []


def test_ties_broken_by_provider_name_for_stable_output() -> None:
    mid_market_rate = Decimal("20.0")
    send_amount = Decimal("500")
    quotes = [
        _quote("Zebra", receive_amount="9500", rate="19.0", fee="0"),
        _quote("Alpha", receive_amount="9500", rate="19.0", fee="0"),
    ]

    ranked = rank_quotes(quotes, mid_market_rate=mid_market_rate, send_amount=send_amount)

    assert [r.provider for r in ranked] == ["Alpha", "Zebra"]
