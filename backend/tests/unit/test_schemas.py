from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.permission import PermissionRecord
from app.schemas.scheme import EligibilityRule, Scheme
from app.services.scheme_loader import load_schemes


def test_load_hundred_schemes() -> None:
    """All 100 schemes in data/schemes/ must validate across all 8 categories."""
    schemes = load_schemes()
    assert len(schemes) == 100

    categories = {scheme.category for scheme in schemes}
    assert categories == {
        "agriculture",
        "education",
        "employment",
        "women",
        "health",
        "housing",
        "finance",
        "senior_citizens",
    }

    for scheme in schemes:
        assert scheme.is_sample is False
        assert not scheme.name.startswith("SAMPLE ")
        assert str(scheme.source_url).startswith("https://")
        assert len(scheme.documents) >= 1
        assert len(scheme.steps) >= 1


def test_eligibility_rule_operator_validation() -> None:
    """Operator-specific validation should catch invalid bounds or empty lists."""
    rule = EligibilityRule(field="age", op="between", value=[18, 60], label="Age 18-60")
    assert rule.value == [18, 60]

    with pytest.raises(ValidationError):
        EligibilityRule(field="age", op="between", value=[60, 18], label="Bad range")

    with pytest.raises(ValidationError):
        EligibilityRule(field="income_band", op="in", value=[], label="Empty list")

    with pytest.raises(ValidationError):
        EligibilityRule(field="age", op="gte", value="eighteen", label="Non-numeric")


def test_permission_schema_validation(tmp_path: Path) -> None:
    """PermissionRecord schema validates sample local permission records."""
    record = PermissionRecord(
        id="sample-crop-inspection-note",
        name="SAMPLE Crop Inspection Note",
        is_sample=True,
        level="local",
        category="agriculture",
        issuing_authority="Mandal Agriculture Office",
        applies_when=[
            EligibilityRule(
                field="crop_damaged",
                op="is_true",
                value=True,
                label="Crop damage reported",
            )
        ],
        documents=["Land ownership record"],
        steps=["Request field inspection at Mandal office"],
        source_url="https://example.gov.in/sample-crop-inspection-note",
        last_verified="2026-12-01",
    )
    assert record.level == "local"
    assert isinstance(record, PermissionRecord)


def test_scheme_rejects_invalid_id() -> None:
    """Scheme ID must be lowercase slug format."""
    with pytest.raises(ValidationError):
        Scheme(
            id="Invalid Space ID",
            name="SAMPLE Bad ID",
            is_sample=True,
            level="state",
            category="agriculture",
            benefit="Sample",
            source_url="https://example.gov.in/bad",
            last_verified="2026-12-01",
        )
