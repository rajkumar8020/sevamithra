from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl, model_validator

EligibilityOperator = Literal[
    "equals",
    "not_equals",
    "in",
    "gte",
    "lte",
    "between",
    "is_true",
]

SchemeLevel = Literal["state", "central"]
SchemeCategory = Literal[
    "agriculture",
    "education",
    "employment",
    "women",
    "health",
    "housing",
    "finance",
    "senior_citizens",
]


class EligibilityRule(BaseModel):
    """Single deterministic eligibility rule evaluated against a citizen profile."""

    field: str = Field(..., min_length=1)
    op: EligibilityOperator
    value: Any = True
    label: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def validate_operator_value(self) -> "EligibilityRule":
        """Ensure rule values match the declared operator."""
        if self.op == "between":
            is_two_numbers = isinstance(self.value, list) and len(self.value) == 2
            if not is_two_numbers or not all(
                isinstance(v, (int, float)) and not isinstance(v, bool)
                for v in self.value
            ):
                raise ValueError("'between' operator requires a 2-number [min, max] list.")
            if self.value[0] > self.value[1]:
                raise ValueError("'between' range minimum cannot exceed maximum.")
        elif self.op == "in":
            if not isinstance(self.value, list) or len(self.value) == 0:
                raise ValueError("'in' operator requires a non-empty list of values.")
        elif self.op in ("gte", "lte"):
            if not isinstance(self.value, (int, float)) or isinstance(self.value, bool):
                raise ValueError(f"'{self.op}' operator requires a numeric value.")
        return self


class Scheme(BaseModel):
    """Validated government welfare scheme record (or SAMPLE test record)."""

    id: str = Field(..., min_length=1, pattern=r"^[a-z0-9-]+$")
    name: str = Field(..., min_length=1)
    name_te: str | None = None
    name_hi: str | None = None
    is_sample: bool = True
    level: SchemeLevel
    category: SchemeCategory
    department: str | None = None
    objective: str | None = None
    benefit: str = Field(..., min_length=1)
    eligibility: list[EligibilityRule] = Field(default_factory=list)
    documents: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    deadlines: str | None = None
    helpline: str | None = None
    source_url: HttpUrl
    last_verified: date
