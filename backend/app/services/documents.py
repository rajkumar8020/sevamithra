from typing import Any

from pydantic import BaseModel, Field

from app.schemas.scheme import Scheme


class ChecklistItem(BaseModel):
    """Single de-duplicated document item required across one or more schemes."""

    document: str
    required_by: list[str] = Field(default_factory=list)
    scheme_ids: list[str] = Field(default_factory=list)
    note: str | None = None


class DocumentChecklist(BaseModel):
    """Personalised, de-duplicated document checklist."""

    items: list[ChecklistItem] = Field(default_factory=list)
    total_documents: int = 0
    scheme_count: int = 0


def build_document_checklist(
    schemes: list[Scheme],
    profile: dict[str, Any] | None = None,
) -> DocumentChecklist:
    """Build a personalised, de-duplicated document checklist for the given schemes."""
    safe_profile = profile or {}
    by_key: dict[str, ChecklistItem] = {}

    for scheme in schemes:
        for raw_doc in scheme.documents:
            cleaned = raw_doc.strip()
            if not cleaned:
                continue
            key = cleaned.lower()
            if key not in by_key:
                note = None
                lowered = cleaned.lower()
                if "land" in lowered and safe_profile.get("district"):
                    note = f"Keep local record updated for {safe_profile['district']} district."
                elif "income" in lowered and safe_profile.get("income_band"):
                    note = f"Matches declared income band ({safe_profile['income_band']})."
                elif "crop damage" in lowered and safe_profile.get("crop_damaged") is True:
                    note = "Recommended immediately due to reported crop damage."

                by_key[key] = ChecklistItem(
                    document=cleaned,
                    required_by=[scheme.name],
                    scheme_ids=[scheme.id],
                    note=note,
                )
            else:
                item = by_key[key]
                if scheme.name not in item.required_by:
                    item.required_by.append(scheme.name)
                if scheme.id not in item.scheme_ids:
                    item.scheme_ids.append(scheme.id)

    items = list(by_key.values())
    return DocumentChecklist(
        items=items,
        total_documents=len(items),
        scheme_count=len(schemes),
    )


def format_checklist_text(checklist: DocumentChecklist) -> str:
    """Render a plain-text downloadable checklist summary (no sensitive IDs stored)."""
    lines = [
        "SevaMitra AI - Personalised Document Checklist (Advisory Only)",
        f"Total unique documents: {checklist.total_documents}",
        "",
    ]
    for idx, item in enumerate(checklist.items, start=1):
        lines.append(f"{idx}. [ ] {item.document}")
        lines.append(f"    Required for: {', '.join(item.required_by)}")
        if item.note:
            lines.append(f"    Note: {item.note}")
    return "\n".join(lines)
