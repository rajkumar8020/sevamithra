from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """SQLAlchemy 2.0 declarative base class."""


def _make_engine(database_url: str):
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    return create_engine(database_url, connect_args=connect_args)


_engines: dict[str, object] = {}


def get_engine(database_url: str | None = None):
    """Return a cached SQLAlchemy engine for the configured database URL."""
    url = database_url or get_settings().database_url
    if url not in _engines:
        _engines[url] = _make_engine(url)
    return _engines[url]


def init_db(database_url: str | None = None) -> None:
    """Create database tables if they do not yet exist."""
    from app.models import feedback, plan, profile  # noqa: F401

    engine = get_engine(database_url)
    Base.metadata.create_all(bind=engine)


def get_session_factory(database_url: str | None = None) -> sessionmaker[Session]:
    """Return a sessionmaker bound to the configured engine."""
    engine = get_engine(database_url)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a scoped SQLAlchemy Session."""
    init_db()
    session_local = get_session_factory()
    db = session_local()
    try:
        yield db
    finally:
        db.close()
