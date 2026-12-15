from typing import Any

from pydantic import BaseModel, Field

from app.schemas.permission import PermissionRecord
from app.schemas.scheme import Scheme
from app.services.eligibility import evaluate_rule
from app.services.scheme_loader import load_permissions


class ApplicablePermission(BaseModel):
    """Permission/NOC record matched to the citizen's schemes and profile."""

    id: str
    name: str
    is_sample: bool
    level: str
    category: str
    issuing_authority: str
    status: str
    documents: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    source_url: str
    last_verified: str


def find_applicable_permissions(
    schemes: list[Scheme],
    profile: dict[str, Any] | None = None,
    permissions: list[PermissionRecord] | None = None,
) -> list[ApplicablePermission]:
    """Match local/state permissions deterministically against profile and categories."""
    safe_profile = profile or {}
    all_permissions = permissions if permissions is not None else load_permissions()
    scheme_categories = {scheme.category for scheme in schemes}

    matched: list[ApplicablePermission] = []
    for perm in all_permissions:
        if scheme_categories and perm.category not in scheme_categories:
            continue

        statuses = [evaluate_rule(rule, safe_profile) for rule in perm.applies_when]
        if "unmet" in statuses:
            continue

        perm_status = (
            "Likely required"
            if statuses and all(s == "met" for s in statuses)
            else "Check applicability"
        )
        matched.append(
            ApplicablePermission(
                id=perm.id,
                name=perm.name,
                is_sample=perm.is_sample,
                level=perm.level,
                category=perm.category,
                issuing_authority=perm.issuing_authority,
                status=perm_status,
                documents=perm.documents,
                steps=perm.steps,
                source_url=str(perm.source_url),
                last_verified=perm.last_verified.isoformat(),
            )
        )

    return matched
