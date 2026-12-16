import hashlib
import re
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.models.admin import AdminUser

_bearer_scheme = HTTPBearer(auto_error=False)
_cached_hashes: dict[str, bytes] = {}


def _as_utc(dt: datetime) -> datetime:
    """Normalize naive SQLite datetimes to UTC."""
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


def hash_password(plain_password: str) -> str:
    """Return a bcrypt password hash string."""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


COMMON_PASSWORDS = frozenset(
    {
        "password123",
        "password1234",
        "admin12345",
        "admin123456",
        "1234567890",
        "qwerty1234",
        "welcome123",
        "changeme123",
        "sevamitra1",
        "sevamitra123",
    }
)


def validate_password_policy(
    password: str,
    username: str | None = None,
    email: str | None = None,
) -> None:
    """Enforce server-side password policy: length, letter, digit, not common/personal."""
    if len(password) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 10 characters long.",
        )
    if not re.search(r"[A-Za-z]", password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one letter.",
        )
    if not re.search(r"\d", password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one number.",
        )

    lowered = password.lower()
    if lowered in COMMON_PASSWORDS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Choose a less common password.",
        )
    if username and len(username.strip()) >= 3 and username.strip().lower() in lowered:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must not contain your username.",
        )
    if email and "@" in email:
        local_part = email.split("@", maxsplit=1)[0].strip().lower()
        if len(local_part) >= 3 and local_part in lowered:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must not contain your email name.",
            )


def generate_reset_token() -> tuple[str, str]:
    """Return (raw_token, sha256_hex_hash) for single-use password reset."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_reset_token(raw)


def hash_reset_token(raw_token: str) -> str:
    """Return SHA-256 hex digest of a raw reset token."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def find_admin_user_by_username(db: Session, username: str) -> AdminUser | None:
    """Case-insensitive trimmed lookup for an AdminUser by username."""
    cleaned = username.strip().lower()
    if not cleaned:
        return None
    return (
        db.execute(
            select(AdminUser).where(func.lower(func.trim(AdminUser.username)) == cleaned)
        )
        .scalars()
        .first()
    )


def verify_admin_credentials(
    username: str,
    password: str,
    settings: Settings,
    db: Session | None = None,
) -> bool:
    """Validate admin username/password against DB first, then .env fallback if DB has no admins."""
    if db is not None:
        has_any = db.execute(select(AdminUser.id).limit(1)).first() is not None
        if has_any:
            user = find_admin_user_by_username(db, username)
            if user is None:
                # Constant-ish work so unknown usernames don't short-circuit visibly.
                verify_password(password, hash_password("dummy-timing-guard"))
                return False
            return verify_password(password, user.password_hash)

    if username != settings.admin_username:
        return False

    if settings.admin_password_hash:
        return verify_password(password, settings.admin_password_hash)

    cache_key = settings.admin_password
    if cache_key not in _cached_hashes:
        _cached_hashes[cache_key] = hash_password(cache_key).encode("utf-8")
    return bcrypt.checkpw(password.encode("utf-8"), _cached_hashes[cache_key])


def create_admin_token(username: str, settings: Settings) -> str:
    """Create a signed JWT expiring after admin_token_expire_minutes."""
    now = datetime.now(UTC)
    payload = {
        "sub": username,
        "role": "admin",
        "iat": now,
        "issued_ts": now.timestamp(),
        "exp": now + timedelta(minutes=settings.admin_token_expire_minutes),
    }
    return jwt.encode(payload, settings.admin_jwt_secret, algorithm="HS256")


def require_admin(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> str:
    """FastAPI dependency enforcing a valid, non-expired, non-revoked admin Bearer JWT."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization token.",
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.admin_jwt_secret,
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin token has expired.",
        ) from exc
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin token.",
        ) from exc

    if payload.get("role") != "admin" or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions.",
        )

    username = str(payload["sub"])
    user = db.execute(select(AdminUser).where(AdminUser.username == username)).scalars().first()
    if user is not None and user.password_changed_at is not None:
        issued_ts = float(payload.get("issued_ts") or payload.get("iat") or 0)
        if issued_ts < _as_utc(user.password_changed_at).timestamp():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session revoked after password change.",
            )

    return username
