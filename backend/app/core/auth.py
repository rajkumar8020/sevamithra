from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import Settings, get_settings

_bearer_scheme = HTTPBearer(auto_error=False)
_cached_hashes: dict[str, bytes] = {}


def hash_password(plain_password: str) -> str:
    """Return a bcrypt password hash string."""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def verify_admin_credentials(
    username: str,
    password: str,
    settings: Settings,
) -> bool:
    """Validate admin username and password against bcrypt hash."""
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
        "exp": now + timedelta(minutes=settings.admin_token_expire_minutes),
    }
    return jwt.encode(payload, settings.admin_jwt_secret, algorithm="HS256")


def require_admin(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> str:
    """FastAPI dependency enforcing a valid, non-expired admin Bearer JWT."""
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
    return str(payload["sub"])
