from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class ComparisonQuery(Base):
    """
    P2 history table. Schema exists from P0 so the stack is ready for the
    next phase, but nothing writes to this table yet — see PLAN.md.
    """

    __tablename__ = "comparison_queries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    send_country: Mapped[str] = mapped_column(String(2), nullable=False)
    receive_country: Mapped[str] = mapped_column(String(2), nullable=False)
    send_amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
