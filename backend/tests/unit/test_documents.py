from app.services.documents import build_document_checklist, format_checklist_text
from app.services.scheme_loader import load_scheme_map


def test_build_document_checklist_deduplicates_across_schemes() -> None:
    """Shared documents across multiple schemes are de-duplicated with scheme citations."""
    schemes_map = load_scheme_map()
    farmer_schemes = [
        schemes_map["sample-farmer-crop-loss-relief"],
        schemes_map["sample-farmer-input-support"],
    ]

    checklist = build_document_checklist(
        farmer_schemes,
        profile={"district": "Warangal", "crop_damaged": True},
    )

    doc_names = [item.document for item in checklist.items]
    assert len(doc_names) == len(set(doc_names))
    assert checklist.total_documents == 4
    assert checklist.scheme_count == 2

    identity = next(item for item in checklist.items if item.document == "Identity proof")
    assert len(identity.scheme_ids) == 2

    crop_doc = next(
        item for item in checklist.items if "crop damage" in item.document.lower()
    )
    assert crop_doc.note is not None

    text = format_checklist_text(checklist)
    assert "SevaMitra AI" in text
    assert "Identity proof" in text
