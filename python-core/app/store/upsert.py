"""Idempotent upserts and look-ahead-safe queries.

Upserts use dialect-native ``INSERT ... ON CONFLICT`` so re-ingesting the same
batch never duplicates rows (E1-002). Queries such as :func:`visible_prices`
only expose rows whose ``release_time`` is at or before the decision time, which
guards against look-ahead bias (E1-007/E1-008).
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from datetime import datetime
from typing import Any

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.store.models import Instrument, MacroSeries, News, Price

Row = dict[str, Any]


def _upsert(
    session: Session,
    model: type[Instrument | Price | MacroSeries | News],
    rows: Iterable[Row],
    conflict_columns: Sequence[str],
    update_columns: Sequence[str],
    *,
    do_nothing: bool = False,
) -> int:
    records = list(rows)
    if not records:
        return 0

    dialect = session.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert as dialect_insert
    elif dialect == "sqlite":
        from sqlalchemy.dialects.sqlite import insert as dialect_insert
    else:  # pragma: no cover - only PostgreSQL (prod) and SQLite (tests) are supported
        raise NotImplementedError(f"upsert not supported for dialect: {dialect}")

    statement = dialect_insert(model).values(records)
    if do_nothing:
        statement = statement.on_conflict_do_nothing(index_elements=list(conflict_columns))
    else:
        statement = statement.on_conflict_do_update(
            index_elements=list(conflict_columns),
            set_={column: statement.excluded[column] for column in update_columns},
        )
    result = session.execute(statement)
    rowcount = result.rowcount
    return rowcount if rowcount and rowcount > 0 else len(records)


def upsert_instruments(session: Session, rows: Iterable[Row]) -> int:
    """Upsert instruments keyed by (market, code)."""
    return _upsert(
        session,
        Instrument,
        rows,
        ["market", "code"],
        ["name", "type", "enabled"],
    )


def upsert_prices(session: Session, rows: Iterable[Row]) -> int:
    """Upsert OHLCV rows keyed by (instrument_id, trade_date)."""
    return _upsert(
        session,
        Price,
        rows,
        ["instrument_id", "trade_date"],
        [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "amount",
            "adj_factor",
            "as_of_date",
            "release_time",
            "source",
            "quality",
        ],
    )


def upsert_macro(session: Session, rows: Iterable[Row]) -> int:
    """Upsert macro observations keyed by (key, as_of_date)."""
    return _upsert(
        session,
        MacroSeries,
        rows,
        ["key", "as_of_date"],
        ["release_time", "value", "source", "quality"],
    )


def upsert_news(session: Session, rows: Iterable[Row]) -> int:
    """Insert news, ignoring duplicates by url (dedup)."""
    return _upsert(session, News, rows, ["url"], [], do_nothing=True)


def _visible(
    statement: Select[Any], release_column: Any, decision_time: datetime
) -> Select[Any]:
    return statement.where(
        release_column.is_not(None),
        release_column <= decision_time,
    )


def visible_prices(
    session: Session, instrument_id: int, decision_time: datetime
) -> list[Price]:
    """Prices whose release_time is at or before ``decision_time``."""
    statement = select(Price).where(Price.instrument_id == instrument_id)
    statement = _visible(statement, Price.release_time, decision_time).order_by(Price.trade_date)
    return list(session.scalars(statement))


def visible_macro(session: Session, key: str, decision_time: datetime) -> list[MacroSeries]:
    """Macro observations whose release_time is at or before ``decision_time``."""
    statement = select(MacroSeries).where(MacroSeries.key == key)
    statement = _visible(statement, MacroSeries.release_time, decision_time).order_by(
        MacroSeries.as_of_date
    )
    return list(session.scalars(statement))