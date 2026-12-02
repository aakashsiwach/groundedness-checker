"""Typed result models used by the checker."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: list[str]
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CheckResult:
    overall_verdict: str
    claims: list[ClaimVerdict]

    def to_dict(self) -> dict[str, Any]:
        return {
            "overall_verdict": self.overall_verdict,
            "claims": [claim.to_dict() for claim in self.claims],
        }
