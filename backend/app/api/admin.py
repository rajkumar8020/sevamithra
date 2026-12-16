import hmac
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import (
    create_admin_token,
    find_admin_user_by_username,
    generate_reset_token,
    hash_password,
    hash_reset_token,
    require_admin,
    validate_password_policy,
    verify_admin_credentials,
)
from app.core.config import Settings, get_settings
from app.core.rate_limit import (
    forgot_email_rate_limiter,
    forgot_ip_rate_limiter,
    login_rate_limiter,
    reset_rate_limiter,
    setup_rate_limiter,
)
from app.db.session import get_db
from app.models.admin import AdminUser, PasswordResetToken
from app.models.feedback import FeedbackRecord
from app.rag.chroma_store import SchemeVectorStore
from app.schemas.admin import (
    AccountEmailUpdateRequest,
    AccountInfoResponse,
    AdminLoginRequest,
    AdminSetupRequest,
    AdminTokenResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    MessageResponse,
    ResetPasswordRequest,
    SetupStatusResponse,
)
from app.schemas.feedback import (
    FeedbackResponse,
    FeedbackStatus,
    FeedbackUpdateRequest,
)
from app.schemas.permission import PermissionRecord
from app.schemas.scheme import Scheme
from app.services.mailer import mask_email, send_password_reset_email
from app.services.scheme_loader import (
    DEFAULT_PERMISSIONS_DIR,
    DEFAULT_SCHEMES_DIR,
    load_permissions,
    load_schemes,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _get_schemes_dir(settings: Settings) -> Path:
    return DEFAULT_SCHEMES_DIR


def _get_permissions_dir(settings: Settings) -> Path:
    return DEFAULT_PERMISSIONS_DIR


def _safe_json_path(directory: Path, slug_id: str) -> Path:
    if not slug_id or "/" in slug_id or "\\" in slug_id or ".." in slug_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid record identifier.",
        )
    return directory / f"{slug_id}.json"


def _as_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt


@router.get("/setup-status", response_model=SetupStatusResponse)
def admin_setup_status(
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> SetupStatusResponse:
    """Return whether initial admin account setup is required."""
    response.headers["Cache-Control"] = "no-store"
    has_admin = db.execute(select(AdminUser.id).limit(1)).first() is not None
    return SetupStatusResponse(needs_setup=not has_admin)


@router.post(
    "/setup",
    response_model=AdminTokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def admin_first_setup(
    payload: AdminSetupRequest,
    request: Request,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> AdminTokenResponse:
    """Create the very first admin account inside a single transaction."""
    response.headers["Cache-Control"] = "no-store"
    client_host = request.client.host if request.client else "unknown"
    setup_rate_limiter.check(f"setup:{client_host}", settings.rate_limit_setup)

    is_dev = settings.app_env.lower() == "development"
    expected_key = settings.admin_setup_key.strip()
    if not expected_key and not is_dev:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Setup is disabled. Ask the system owner.",
        )
    if expected_key and not hmac.compare_digest(payload.setup_key.strip(), expected_key):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid setup key.",
        )

    validate_password_policy(
        payload.password,
        username=payload.username,
        email=payload.email,
    )

    existing = db.execute(select(AdminUser.id).limit(1)).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An admin account already exists.",
        )

    normalized_email = _normalize_valid_email(
        payload.email,
        status_code=status.HTTP_400_BAD_REQUEST,
    )

    now = datetime.now(UTC)
    admin_user = AdminUser(
        username=payload.username.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
        password_changed_at=now,
        must_change_password=False,
    )
    try:
        db.add(admin_user)
        db.flush()
        # Verify atomically no concurrent setup inserted another admin first.
        admin_ids = db.execute(select(AdminUser.id).order_by(AdminUser.id)).scalars().all()
        if len(admin_ids) > 1 and admin_ids[0] != admin_user.id:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An admin account already exists.",
            )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An admin account already exists.",
        ) from exc

    token = create_admin_token(admin_user.username, settings)
    return AdminTokenResponse(
        access_token=token,
        expires_in_minutes=settings.admin_token_expire_minutes,
        username=admin_user.username,
    )


@router.post("/login", response_model=AdminTokenResponse)
def admin_login(
    payload: AdminLoginRequest,
    request: Request,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> AdminTokenResponse:
    """Authenticate admin credentials and return an expiring Bearer JWT."""
    response.headers["Cache-Control"] = "no-store"
    client_host = request.client.host if request.client else "unknown"
    login_rate_limiter.check(f"login:{client_host}", settings.rate_limit_login)

    if not verify_admin_credentials(payload.username, payload.password, settings, db=db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username or password is incorrect.",
        )

    matched_user = find_admin_user_by_username(db, payload.username)
    canonical_username = matched_user.username if matched_user else payload.username.strip()
    token = create_admin_token(canonical_username, settings)
    return AdminTokenResponse(
        access_token=token,
        expires_in_minutes=settings.admin_token_expire_minutes,
        username=canonical_username,
    )


def _normalize_valid_email(
    raw_email: str,
    status_code: int = status.HTTP_422_UNPROCESSABLE_CONTENT,
) -> str:
    """Trim, lower-case, and validate basic email format."""
    cleaned = raw_email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", cleaned):
        raise HTTPException(
            status_code=status_code,
            detail="Enter a valid email address.",
        )
    return cleaned


@router.post(
    "/password/forgot",
    response_model=ForgotPasswordResponse,
    response_model_exclude_none=True,
)
def admin_forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> ForgotPasswordResponse:
    """Request a password reset link with explicit or generic reveal based on env config."""
    response.headers["Cache-Control"] = "no-store"
    normalized_email = _normalize_valid_email(payload.email)
    client_host = request.client.host if request.client else "unknown"

    forgot_ip_rate_limiter.check(f"forgot-ip:{client_host}", settings.rate_limit_forgot_ip)
    forgot_email_rate_limiter.check(
        f"forgot-email:{normalized_email}", settings.rate_limit_forgot_email
    )

    user = (
        db.execute(
            select(AdminUser).where(
                func.lower(func.trim(AdminUser.email)) == normalized_email
            )
        )
        .scalars()
        .first()
    )

    if user is None:
        # Constant-ish work when email is not found.
        generate_reset_token()
        if settings.reset_reveal_email_match:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email not matched",
            )
        return ForgotPasswordResponse(
            message="If an account exists for that email, a reset link has been sent."
        )

    now = datetime.now(UTC)
    db.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.admin_id == user.id,
            PasswordResetToken.used_at.is_(None),
        )
        .values(used_at=now)
    )
    raw_token, token_hash = generate_reset_token()
    db.add(
        PasswordResetToken(
            admin_id=user.id,
            token_hash=token_hash,
            expires_at=now + timedelta(minutes=15),
            request_ip=client_host,
        )
    )
    db.commit()

    base_url = settings.frontend_url.rstrip("/")
    reset_url = f"{base_url}/admin/reset-password?token={raw_token}"
    try:
        delivery = send_password_reset_email(normalized_email, reset_url, settings)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not send the email. Please try again later.",
        ) from exc

    dev_delivery = (
        "console"
        if delivery == "console" and settings.app_env.lower() == "development"
        else None
    )

    if settings.reset_reveal_email_match:
        return ForgotPasswordResponse(
            message="A reset link has been sent to your email.",
            masked_email=mask_email(normalized_email),
            delivery=dev_delivery,
        )

    return ForgotPasswordResponse(
        message="If an account exists for that email, a reset link has been sent.",
        delivery=dev_delivery,
    )


@router.get("/account", response_model=AccountInfoResponse)
def admin_get_account(
    admin_username: Annotated[str, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> AccountInfoResponse:
    """Return the signed-in admin's username and masked/saved email."""
    user = (
        db.execute(select(AdminUser).where(AdminUser.username == admin_username))
        .scalars()
        .first()
    )
    return AccountInfoResponse(
        username=admin_username,
        email=user.email if user else None,
    )


@router.post("/account/email", response_model=AccountInfoResponse)
def admin_update_account_email(
    payload: AccountEmailUpdateRequest,
    response: Response,
    admin_username: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> AccountInfoResponse:
    """Update the signed-in admin's email after verifying their current password."""
    response.headers["Cache-Control"] = "no-store"
    normalized_email = _normalize_valid_email(payload.new_email)

    if not verify_admin_credentials(admin_username, payload.current_password, settings, db=db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect.",
        )

    other = (
        db.execute(
            select(AdminUser).where(
                func.lower(func.trim(AdminUser.email)) == normalized_email,
                AdminUser.username != admin_username,
            )
        )
        .scalars()
        .first()
    )
    if other is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="That email is already in use.",
        )

    user = (
        db.execute(select(AdminUser).where(AdminUser.username == admin_username))
        .scalars()
        .first()
    )
    if user is None:
        user = AdminUser(
            username=admin_username,
            email=normalized_email,
            password_hash=hash_password(payload.current_password),
            password_changed_at=datetime.now(UTC),
            must_change_password=False,
        )
        db.add(user)
    else:
        user.email = normalized_email
    db.commit()

    return AccountInfoResponse(username=admin_username, email=user.email)


@router.post("/password/reset", response_model=MessageResponse)
def admin_reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[Session, Depends(get_db)],
) -> MessageResponse:
    """Verify reset token, enforce password policy, update password, revoke sessions."""
    response.headers["Cache-Control"] = "no-store"
    client_host = request.client.host if request.client else "unknown"
    reset_rate_limiter.check(f"reset:{client_host}", settings.rate_limit_reset)

    token_hash = hash_reset_token(payload.token.strip())
    record = (
        db.execute(
            select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
        )
        .scalars()
        .first()
    )
    now = datetime.now(UTC)
    if (
        record is None
        or record.used_at is not None
        or _as_utc(record.expires_at) <= now
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset link is invalid or has expired.",
        )

    admin_user = (
        db.execute(select(AdminUser).where(AdminUser.id == record.admin_id))
        .scalars()
        .first()
    )
    if admin_user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset link is invalid or has expired.",
        )

    validate_password_policy(
        payload.new_password,
        username=admin_user.username,
        email=admin_user.email,
    )

    admin_user.password_hash = hash_password(payload.new_password)
    admin_user.password_changed_at = now
    admin_user.must_change_password = False
    record.used_at = now

    # Invalidate any other outstanding unused reset tokens for this admin.
    db.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.admin_id == admin_user.id,
            PasswordResetToken.used_at.is_(None),
        )
        .values(used_at=now)
    )
    db.commit()

    return MessageResponse(message="Your password has been updated. You can now sign in.")


@router.get("/schemes", response_model=list[Scheme])
def admin_list_schemes(
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> list[Scheme]:
    """List all validated schemes for admin editing."""
    return load_schemes(_get_schemes_dir(settings))


@router.post("/schemes", response_model=Scheme, status_code=status.HTTP_201_CREATED)
def admin_create_scheme(
    scheme: Scheme,
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> Scheme:
    """Create a new validated scheme JSON file and upsert it into Chroma."""
    target_dir = _get_schemes_dir(settings)
    target_dir.mkdir(parents=True, exist_ok=True)
    file_path = _safe_json_path(target_dir, scheme.id)
    if file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Scheme '{scheme.id}' already exists.",
        )

    file_path.write_text(scheme.model_dump_json(indent=2), encoding="utf-8")
    SchemeVectorStore(chroma_dir=settings.chroma_dir).upsert_schemes([scheme])
    return scheme


@router.put("/schemes/{scheme_id}", response_model=Scheme)
def admin_update_scheme(
    scheme_id: str,
    scheme: Scheme,
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> Scheme:
    """Update an existing scheme JSON file and refresh its Chroma vector."""
    if scheme.id != scheme_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Body scheme.id must match URL scheme_id.",
        )
    file_path = _safe_json_path(_get_schemes_dir(settings), scheme_id)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scheme '{scheme_id}' not found.",
        )

    file_path.write_text(scheme.model_dump_json(indent=2), encoding="utf-8")
    SchemeVectorStore(chroma_dir=settings.chroma_dir).upsert_schemes([scheme])
    return scheme


@router.delete("/schemes/{scheme_id}")
def admin_delete_scheme(
    scheme_id: str,
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str | bool]:
    """Delete a scheme JSON record."""
    file_path = _safe_json_path(_get_schemes_dir(settings), scheme_id)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scheme '{scheme_id}' not found.",
        )
    file_path.unlink()
    return {"id": scheme_id, "deleted": True}


@router.get("/permissions", response_model=list[PermissionRecord])
def admin_list_permissions(
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> list[PermissionRecord]:
    """List all validated permission/NOC records."""
    return load_permissions(_get_permissions_dir(settings))


@router.post(
    "/permissions",
    response_model=PermissionRecord,
    status_code=status.HTTP_201_CREATED,
)
def admin_create_permission(
    record: PermissionRecord,
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> PermissionRecord:
    """Create a new validated permission JSON record."""
    target_dir = _get_permissions_dir(settings)
    target_dir.mkdir(parents=True, exist_ok=True)
    file_path = _safe_json_path(target_dir, record.id)
    if file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Permission '{record.id}' already exists.",
        )
    file_path.write_text(record.model_dump_json(indent=2), encoding="utf-8")
    return record


@router.put("/permissions/{permission_id}", response_model=PermissionRecord)
def admin_update_permission(
    permission_id: str,
    record: PermissionRecord,
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> PermissionRecord:
    """Update an existing permission JSON record."""
    if record.id != permission_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Body permission.id must match URL permission_id.",
        )
    file_path = _safe_json_path(_get_permissions_dir(settings), permission_id)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission '{permission_id}' not found.",
        )
    file_path.write_text(record.model_dump_json(indent=2), encoding="utf-8")
    return record


@router.delete("/permissions/{permission_id}")
def admin_delete_permission(
    permission_id: str,
    _admin: Annotated[str, Depends(require_admin)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str | bool]:
    """Delete a permission JSON record."""
    file_path = _safe_json_path(_get_permissions_dir(settings), permission_id)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Permission '{permission_id}' not found.",
        )
    file_path.unlink()
    return {"id": permission_id, "deleted": True}


@router.get("/feedback", response_model=list[FeedbackResponse])
def admin_list_feedback(
    _admin: Annotated[str, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
    status_filter: Annotated[FeedbackStatus | None, Query(alias="status")] = None,
) -> list[FeedbackRecord]:
    """List citizen feedback and escalation items for admin triage."""
    stmt = select(FeedbackRecord).order_by(FeedbackRecord.id.desc())
    if status_filter is not None:
        stmt = stmt.where(FeedbackRecord.status == status_filter)
    return list(db.execute(stmt).scalars().all())


@router.patch("/feedback/{feedback_id}", response_model=FeedbackResponse)
def admin_update_feedback(
    feedback_id: int,
    payload: FeedbackUpdateRequest,
    _admin: Annotated[str, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> FeedbackRecord:
    """Update feedback status and optional admin resolution note."""
    stmt = select(FeedbackRecord).where(FeedbackRecord.id == feedback_id)
    record = db.execute(stmt).scalars().first()
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback item not found.",
        )
    record.status = payload.status
    if payload.admin_note is not None:
        record.admin_note = payload.admin_note.strip() or None
    db.commit()
    db.refresh(record)
    return record
