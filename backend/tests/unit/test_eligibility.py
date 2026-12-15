from datetime import date

import pytest

from app.schemas.scheme import EligibilityRule, Scheme
from app.services.eligibility import evaluate_rule, evaluate_scheme_eligibility


def _make_scheme(rules: list[EligibilityRule]) -> Scheme:
    return Scheme(
        id="sample-test-scheme",
        name="SAMPLE Test Scheme",
        is_sample=True,
        level="state",
        category="agriculture",
        benefit="Sample benefit",
        eligibility=rules,
        documents=["Identity proof"],
        steps=["Apply at local office"],
        source_url="https://example.gov.in/sample-test-scheme",
        last_verified=date(2026, 12, 1),
    )


def test_equals_and_not_equals_operators() -> None:
    """equals and not_equals are case-insensitive for strings and avoid bool==int bugs."""
    eq_rule = EligibilityRule(field="occupation", op="equals", value="farmer", label="Farmer")
    assert evaluate_rule(eq_rule, {"occupation": "Farmer "}) == "met"
    assert evaluate_rule(eq_rule, {"occupation": "student"}) == "unmet"
    assert evaluate_rule(eq_rule, {}) == "unknown"

    neq_rule = EligibilityRule(
        field="income_band",
        op="not_equals",
        value="above_8l",
        label="Not above 8L",
    )
    assert evaluate_rule(neq_rule, {"income_band": "below_1l"}) == "met"
    assert evaluate_rule(neq_rule, {"income_band": "ABOVE_8L"}) == "unmet"
    assert evaluate_rule(neq_rule, {"income_band": None}) == "unknown"


def test_in_operator() -> None:
    """in operator matches membership case-insensitively and returns unknown when missing."""
    rule = EligibilityRule(
        field="income_band",
        op="in",
        value=["below_1l", "1l_to_2_5l"],
        label="Low income",
    )
    assert evaluate_rule(rule, {"income_band": "below_1l"}) == "met"
    assert evaluate_rule(rule, {"income_band": "1L_TO_2_5L"}) == "met"
    assert evaluate_rule(rule, {"income_band": "above_8l"}) == "unmet"
    assert evaluate_rule(rule, {"income_band": ""}) == "unknown"


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (17, "unmet"),
        (18, "met"),
        (19, "met"),
        (None, "unknown"),
    ],
)
def test_gte_boundary_values(age: int | None, expected: str) -> None:
    """gte must be inclusive on the lower boundary and handle missing/None."""
    rule = EligibilityRule(field="age", op="gte", value=18, label="18 or older")
    profile = {} if age is None else {"age": age}
    assert evaluate_rule(rule, profile) == expected


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (27, "met"),
        (28, "met"),
        (29, "unmet"),
        (None, "unknown"),
    ],
)
def test_lte_boundary_values(age: int | None, expected: str) -> None:
    """lte must be inclusive on the upper boundary and handle missing/None."""
    rule = EligibilityRule(field="age", op="lte", value=28, label="28 or younger")
    profile = {} if age is None else {"age": age}
    assert evaluate_rule(rule, profile) == expected


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (14, "unmet"),
        (15, "met"),
        (22, "met"),
        (30, "met"),
        (31, "unmet"),
        (None, "unknown"),
    ],
)
def test_between_boundary_values(age: int | None, expected: str) -> None:
    """between must be inclusive on both endpoints and reject out-of-range values."""
    rule = EligibilityRule(field="age", op="between", value=[15, 30], label="Age 15-30")
    profile = {} if age is None else {"age": age}
    assert evaluate_rule(rule, profile) == expected


def test_is_true_operator_and_bool_safety() -> None:
    """is_true requires boolean True; booleans must not pass numeric rules."""
    bool_rule = EligibilityRule(
        field="crop_damaged",
        op="is_true",
        value=True,
        label="Crop damaged",
    )
    assert evaluate_rule(bool_rule, {"crop_damaged": True}) == "met"
    assert evaluate_rule(bool_rule, {"crop_damaged": False}) == "unmet"
    assert evaluate_rule(bool_rule, {"crop_damaged": "yes"}) == "unmet"
    assert evaluate_rule(bool_rule, {}) == "unknown"

    age_rule = EligibilityRule(field="age", op="gte", value=1, label="Age >= 1")
    assert evaluate_rule(age_rule, {"age": True}) == "unmet"


def test_overall_scheme_eligibility_aggregation() -> None:
    """Any unmet -> Not eligible; else any unknown -> More information needed; else Likely."""
    scheme = _make_scheme(
        [
            EligibilityRule(field="occupation", op="equals", value="farmer", label="Farmer"),
            EligibilityRule(field="age", op="gte", value=18, label="18+"),
            EligibilityRule(field="state", op="equals", value="Telangana", label="Telangana"),
        ]
    )

    likely = evaluate_scheme_eligibility(
        scheme,
        {"occupation": "farmer", "age": 18, "state": "Telangana"},
    )
    assert likely.overall_status == "Likely eligible"
    assert likely.missing_fields == []

    needs_info = evaluate_scheme_eligibility(
        scheme,
        {"occupation": "farmer", "age": 18},
    )
    assert needs_info.overall_status == "More information needed"
    assert needs_info.missing_fields == ["state"]

    not_eligible_even_with_missing = evaluate_scheme_eligibility(
        scheme,
        {"occupation": "student"},
    )
    assert not_eligible_even_with_missing.overall_status == "Not eligible"
    assert "age" in not_eligible_even_with_missing.missing_fields
