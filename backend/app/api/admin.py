from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import (
    create_admin_token,
    require_admin,
    verify_admin_credentials,
)
from app.core.config import Settings, get_settings
from app.core.rate_limit import login_rate_limiter
from app.db.session import get_db
from app.models.feedback import FeedbackRecord
from app.rag.chroma_store import SchemeVectorStore
from app.schemas.admin import AdminLoginRequest, AdminTokenResponse
from app.schemas.feedback import (
    FeedbackResponse,
    FeedbackStatus,
    FeedbackUpdateRequest,
)
from app.schemas.permission import PermissionRecord
from app.schemas.scheme import Scheme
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


@router.post("/login", response_model=AdminTokenResponse)
def admin_login(
    payload: AdminLoginRequest,
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> AdminTokenResponse:
    """Authenticate admin credentials and return an expiring Bearer JWT."""
    client_host = request.client.host if request.client else "unknown"
    login_rate_limiter.check(f"login:{client_host}", settings.rate_limit_login)

    if not verify_admin_credentials(payload.username, payload.password, settings):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials.",
        )

    token = create_admin_token(payload.username, settings)
    return AdminTokenResponse(
        access_token=token,
        expires_in_minutes=settings.admin_token_expire_minutes,
    )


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
