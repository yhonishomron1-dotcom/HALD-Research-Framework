"""HALD-02 record rules. The simulation must not import this module."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    CODED = "coded"
    NOT_EVIDENCED = "not_evidenced"
    NOT_APPLICABLE = "not_applicable"
    CONTESTED = "contested"


@dataclass(frozen=True)
class Assessment:
    case_id: str
    period: str
    construct: str
    indicator: str
    source_id: str
    location: str
    evidence: str        # what the source says
    interpretation: str  # what the researcher infers
    rationale: str
    alternative: str
    confidence: str      # low / medium / high
    coder: str
    version: str
    status: Status
    value: int | None = None  # ordinal 0-4, only when status is CODED

    def __post_init__(self):
        if (self.status is Status.CODED) != (self.value is not None):
            raise ValueError("a value is required if, and only if, status is CODED")
        if self.value is not None and (type(self.value) is not int or not 0 <= self.value <= 4):
            raise ValueError("value must be an integer from 0 to 4")
        if self.confidence not in ("low", "medium", "high"):
            raise ValueError("confidence must be low, medium or high")
        required = ("case_id", "period", "construct", "indicator", "source_id", "location",
                    "rationale", "coder", "version")
        missing = [n for n in required if not getattr(self, n).strip()]
        if missing:
            raise ValueError(f"blank required fields: {missing}")
