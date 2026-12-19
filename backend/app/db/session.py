from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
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


def _ensure_admin_columns(engine) -> None:
    """Safely add email and password_changed_at columns if an older table exists."""
    inspector = inspect(engine)
    if "admin_users" not in inspector.get_table_names():
        return
    cols = {col["name"] for col in inspector.get_columns("admin_users")}
    with engine.begin() as conn:
        if "email" not in cols:
            conn.execute(text("ALTER TABLE admin_users ADD COLUMN email VARCHAR(255)"))
        if "password_changed_at" not in cols:
            conn.execute(text("ALTER TABLE admin_users ADD COLUMN password_changed_at DATETIME"))
        conn.execute(
            text(
                "UPDATE admin_users SET email = LOWER(TRIM(email)) "
                "WHERE email IS NOT NULL AND email != LOWER(TRIM(email))"
            )
        )


def _ensure_profile_columns(engine) -> None:
    """Safely add mobile_number column if an older citizen_profiles table exists."""
    inspector = inspect(engine)
    if "citizen_profiles" not in inspector.get_table_names():
        return
    cols = {col["name"] for col in inspector.get_columns("citizen_profiles")}
    if "mobile_number" not in cols:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE citizen_profiles ADD COLUMN mobile_number VARCHAR(20)"))


def init_db(database_url: str | None = None) -> None:
    """Create database tables if they do not yet exist."""
    from app.models import admin, feedback, plan, profile  # noqa: F401

    engine = get_engine(database_url)
    Base.metadata.create_all(bind=engine)
    _ensure_admin_columns(engine)
    _ensure_profile_columns(engine)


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
