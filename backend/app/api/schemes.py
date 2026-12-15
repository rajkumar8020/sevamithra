from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.scheme import Scheme, SchemeCategory
from app.services.scheme_loader import load_scheme_map, load_schemes

router = APIRouter(prefix="/api/schemes", tags=["schemes"])


@router.get("", response_model=list[Scheme])
def list_schemes(
    category: Annotated[SchemeCategory | None, Query()] = None,
) -> list[Scheme]:
    """Return all validated scheme records, optionally filtered by category."""
    schemes = load_schemes()
    if category is not None:
        return [scheme for scheme in schemes if scheme.category == category]
    return schemes


@router.get("/{scheme_id}", response_model=Scheme)
def get_scheme(scheme_id: str) -> Scheme:
    """Return a single validated scheme record by ID."""
    scheme = load_scheme_map().get(scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scheme '{scheme_id}' not found.",
        )
    return scheme
