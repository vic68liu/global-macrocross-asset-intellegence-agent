"""Engine/session helpers for the shared PostgreSQL store."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

DEFAULT_DATABASE_URL = "postgresql+psycopg://macro:macro_dev_pw@localhost:5432/macro"


def normalize_url(database_url: str) -> str:
    """Use the psycopg (v3) driver for plain ``postgresql://`` URLs."""
    if database_url.startswith("postgresql://"):
        return "postgresql+psycopg://" + database_url[len("postgresql://") :]
    return database_url


def make_engine(
    database_url: str = DEFAULT_DATABASE_URL,
    *,
    echo: bool = False,
    connect_args: dict[str, Any] | None = None,
) -> Engine:
    return create_engine(
        normalize_url(database_url),
        echo=echo,
        future=True,
        connect_args=connect_args or {},
    )


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)