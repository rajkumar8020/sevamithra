from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.scheme import EligibilityRule, Scheme

CriterionStatus = Literal["met", "unmet", "unknown"]
OverallEligibility = Literal[
    "Likely eligible",
    "More information needed",
    "Not eligible",
]


class CriterionResult(BaseModel):
    """Evaluation outcome for one deterministic eligibility rule."""

    field: str
    op: str
    expected: Any
    actual: Any = None
    label: str
    status: CriterionStatus


class EligibilityEvaluation(BaseModel):
    """Complete deterministic eligibility result for a scheme."""

    scheme_id: str
    overall_status: OverallEligibility
    criteria: list[CriterionResult] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)


def _is_number(value: Any) -> bool:
    """Return True for int/float excluding booleans."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _normalize_scalar(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip().lower()
    return value


def _values_equal(actual: Any, expected: Any) -> bool:
    if isinstance(actual, bool) or isinstance(expected, bool):
        return actual is expected
    if _is_number(actual) and _is_number(expected):
        return float(actual) == float(expected)
    return _normalize_scalar(actual) == _normalize_scalar(expected)


def evaluate_rule(rule: EligibilityRule, profile: dict[str, Any]) -> CriterionStatus:
    """Evaluate a single EligibilityRule deterministically against a citizen profile."""
    if rule.field not in profile:
        return "unknown"

    actual = profile[rule.field]
    if actual is None:
        return "unknown"
    if isinstance(actual, str) and not actual.strip():
        return "unknown"

    op = rule.op
    expected = rule.value

    if op == "equals":
        return "met" if _values_equal(actual, expected) else "unmet"

    if op == "not_equals":
        return "unmet" if _values_equal(actual, expected) else "met"

    if op == "in":
        if not isinstance(expected, list):
            return "unmet"
        matched = any(_values_equal(actual, item) for item in expected)
        return "met" if matched else "unmet"

    if op == "gte":
        if not _is_number(actual) or not _is_number(expected):
            return "unmet"
        return "met" if float(actual) >= float(expected) else "unmet"

    if op == "lte":
        if not _is_number(actual) or not _is_number(expected):
            return "unmet"
        return "met" if float(actual) <= float(expected) else "unmet"

    if op == "between":
        if (
            not _is_number(actual)
            or not isinstance(expected, list)
            or len(expected) != 2
            or not _is_number(expected[0])
            or not _is_number(expected[1])
        ):
            return "unmet"
        num = float(actual)
        return "met" if float(expected[0]) <= num <= float(expected[1]) else "unmet"

    if op == "is_true":
        if not isinstance(actual, bool):
            return "unmet"
        return "met" if actual is True else "unmet"

    return "unknown"


def evaluate_scheme_eligibility(
    scheme: Scheme,
    profile: dict[str, Any] | None = None,
) -> EligibilityEvaluation:
    """Evaluate all eligibility rules of a scheme and compute overall status."""
    safe_profile = profile or {}
    criteria: list[CriterionResult] = []
    missing_fields: list[str] = []

    for rule in scheme.eligibility:
        status = evaluate_rule(rule, safe_profile)
        actual_val = safe_profile.get(rule.field)
        if status == "unknown" and rule.field not in missing_fields:
            missing_fields.append(rule.field)

        criteria.append(
            CriterionResult(
                field=rule.field,
                op=rule.op,
                expected=rule.value,
                actual=actual_val,
                label=rule.label,
                status=status,
            )
        )

    statuses = {c.status for c in criteria}
    if "unmet" in statuses:
        overall: OverallEligibility = "Not eligible"
    elif "unknown" in statuses:
        overall = "More information needed"
    else:
        overall = "Likely eligible"

    return EligibilityEvaluation(
        scheme_id=scheme.id,
        overall_status=overall,
        criteria=criteria,
        missing_fields=missing_fields,
    )
