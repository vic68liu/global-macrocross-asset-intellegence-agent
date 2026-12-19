"""SQLAlchemy ORM models for the shared store.

The authoritative DDL lives in ``schema/migration/V001__init.sql`` (Flyway).
These models mirror that contract for the Python writer; keep them in sync.
Dual timestamps (``as_of_date`` + ``release_time``) support look-ahead safety.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _bigint() -> BigInteger:
    """BIGINT on PostgreSQL; INTEGER on SQLite (so tests can autoincrement)."""
    return BigInteger().with_variant(Integer, "sqlite")


class Base(DeclarativeBase):
    pass


class Instrument(Base):
    __tablename__ = "instruments"
    __table_args__ = (UniqueConstraint("market", "code", name="uq_instruments_market_code"),)

    id: Mapped[int] = mapped_column(_bigint(), primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    market: Mapped[str] = mapped_column(Text, nullable=False, default="CN")
    instrument_type: Mapped[str] = mapped_column("type", Text, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Price(Base):
    __tablename__ = "prices"

    instrument_id: Mapped[int] = mapped_column(
        _bigint(),
        ForeignKey("instruments.id", ondelete="CASCADE"),
        primary_key=True,
    )
    trade_date: Mapped[date] = mapped_column(Date, primary_key=True)
    open: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    high: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    low: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    close: Mapped[Decimal | None] = mapped_column(Numeric(20, 6))
    volume: Mapped[Decimal | None] = mapped_column(Numeric(24, 4))
    amount: Mapped[Decimal | None] = mapped_column(Numeric(24, 4))
    adj_factor: Mapped[Decimal] = mapped_column(
        Numeric(20, 8), nullable=False, default=Decimal(1)
    )
    as_of_date: Mapped[date] = mapped_column(Date, nullable=False)
    release_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source: Mapped[str | None] = mapped_column(Text)
    quality: Mapped[str] = mapped_column(Text, nullable=False, default="ok")


class MacroSeries(Base):
    __tablename__ = "macro_series"

    key: Mapped[str] = mapped_column(Text, primary_key=True)
    as_of_date: Mapped[date] = mapped_column(Date, primary_key=True)
    release_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    value: Mapped[Decimal | None] = mapped_column(Numeric(24, 8))
    source: Mapped[str | None] = mapped_column(Text)
    quality: Mapped[str] = mapped_column(Text, nullable=False, default="ok")


class News(Base):
    __tablename__ = "news"

    id: Mapped[int] = mapped_column(_bigint(), primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    lang: Mapped[str] = mapped_column(Text, nullable=False, default="zh")
    source: Mapped[str | None] = mapped_column(Text)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    summary: Mapped[str | None] = mapped_column(Text)
    sentiment: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    event_type: Mapped[str | None] = mapped_column(Text)
    impact: Mapped[str | None] = mapped_column(Text)
    credibility: Mapped[str | None] = mapped_column(Text)
    expected: Mapped[Decimal | None] = mapped_column(Numeric(24, 8))
    actual: Mapped[Decimal | None] = mapped_column(Numeric(24, 8))
    surprise: Mapped[Decimal | None] = mapped_column(Numeric(24, 8))
    as_of_date: Mapped[date | None] = mapped_column(Date)
    release_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Signal(Base):
    __tablename__ = "signals"

    instrument_id: Mapped[int] = mapped_column(
        _bigint(),
        ForeignKey("instruments.id", ondelete="CASCADE"),
        primary_key=True,
    )
    as_of_date: Mapped[date] = mapped_column(Date, primary_key=True)
    horizon: Mapped[str] = mapped_column(Text, primary_key=True)
    regime: Mapped[str | None] = mapped_column(Text)
    score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    label: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    risk_level: Mapped[str | None] = mapped_column(Text)
    invalidation: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class FactorConfig(Base):
    __tablename__ = "factor_config"

    name: Mapped[str] = mapped_column(Text, primary_key=True)
    weight: Mapped[Decimal] = mapped_column(
        Numeric(6, 3), nullable=False, default=Decimal(0)
    )
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    params: Mapped[dict[str, Any]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"), nullable=False, default=dict
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )