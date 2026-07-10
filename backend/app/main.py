from __future__ import annotations

from decimal import Decimal
from typing import Annotated, Protocol

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator

from app.compare_service import CompareFailedError, run_comparison
from app.countries import RECEIVE_COUNTRIES, SEND_COUNTRIES, currency_for
from app.fx import FxLookupError, get_mid_market_rate
from app.models import RankedQuote
from app.providers.base import Provider
from app.providers.remitly import RemitlyProvider
from app.providers.wise import WiseProvider
from app.providers.worldremit import WorldRemitProvider
from app.providers.xoom import XoomProvider

app = FastAPI(title="Remittance Price Comparison API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ALL_PROVIDERS: list[Provider] = [
    WiseProvider(),
    RemitlyProvider(),
    WorldRemitProvider(),
    XoomProvider(),
]


class CompareRequestBody(BaseModel):
    send_country: str = Field(min_length=2, max_length=2)
    receive_country: str = Field(min_length=2, max_length=2)
    send_amount: Decimal

    @field_validator("send_country")
    @classmethod
    def _validate_send_country(cls, value: str) -> str:
        if value not in SEND_COUNTRIES:
            raise ValueError(f"{value} is not a supported send country")
        return value

    @field_validator("receive_country")
    @classmethod
    def _validate_receive_country(cls, value: str) -> str:
        if value not in RECEIVE_COUNTRIES:
            raise ValueError(f"{value} is not a supported receive country")
        return value

    @field_validator("send_amount")
    @classmethod
    def _validate_send_amount(cls, value: Decimal) -> Decimal:
        if value <= 0:
            raise ValueError("send_amount must be positive")
        return value

    @model_validator(mode="after")
    def _validate_different_countries(self) -> CompareRequestBody:
        if self.send_country == self.receive_country:
            raise ValueError("send_country and receive_country must differ")
        return self


class RankedQuoteResponse(BaseModel):
    provider: str
    receive_amount: Decimal
    total_cost: Decimal
    exchange_rate: Decimal
    fee: Decimal
    delivery_method: str
    delivery_time: str

    @classmethod
    def from_domain(cls, quote: RankedQuote) -> RankedQuoteResponse:
        return cls(
            provider=quote.provider,
            receive_amount=quote.receive_amount,
            total_cost=quote.total_cost,
            exchange_rate=quote.exchange_rate,
            fee=quote.fee,
            delivery_method=quote.delivery_method,
            delivery_time=quote.delivery_time,
        )


class CompareResponseBody(BaseModel):
    quotes: list[RankedQuoteResponse]


class ComparisonRunner(Protocol):
    async def __call__(
        self,
        *,
        providers: list[Provider],
        send_country: str,
        receive_country: str,
        send_amount: Decimal,
        mid_market_rate: Decimal,
    ) -> list[RankedQuote]: ...


def get_comparison_runner() -> ComparisonRunner:
    return run_comparison


@app.post("/compare", response_model=None)
async def compare(
    body: CompareRequestBody,
    runner: Annotated[ComparisonRunner, Depends(get_comparison_runner)],
) -> CompareResponseBody | JSONResponse:
    try:
        mid_market_rate = await get_mid_market_rate(
            base_currency=currency_for(body.send_country),
            quote_currency=currency_for(body.receive_country),
        )
    except FxLookupError as exc:
        return JSONResponse(status_code=502, content={"error": str(exc)})

    try:
        ranked = await runner(
            providers=ALL_PROVIDERS,
            send_country=body.send_country,
            receive_country=body.receive_country,
            send_amount=body.send_amount,
            mid_market_rate=mid_market_rate,
        )
    except CompareFailedError as exc:
        return JSONResponse(status_code=502, content={"error": str(exc)})

    return CompareResponseBody(quotes=[RankedQuoteResponse.from_domain(q) for q in ranked])
