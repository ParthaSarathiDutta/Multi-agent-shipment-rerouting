"""End-to-End Decision Quality (EEDQ) per roadmap weights."""

from __future__ import annotations

from dataclasses import dataclass


WEIGHTS = {
    "impact_f1": 0.25,
    "csrq": 0.25,
    "recommendation": 0.20,  # Faithfulness × Clarity
    "pipeline_integrity": 0.15,
    "execution_or_hold": 0.15,  # SWE if approved else PolicyHoldCredit
}


@dataclass
class EEDQResult:
    eedq: float
    components: dict[str, float]
    mode: str  # "approved" | "hold"


def compute_eedq(
    *,
    impact_f1: float,
    csrq: float,
    faithfulness_x_clarity: float,
    pipeline_integrity: float,
    swe: float | None = None,
    policy_hold_credit: float | None = None,
    approved: bool,
) -> EEDQResult:
    if approved:
        if swe is None:
            raise ValueError("swe required when approved=True")
        exec_or_hold = float(swe)
        mode = "approved"
    else:
        if policy_hold_credit is None:
            raise ValueError("policy_hold_credit required when approved=False")
        exec_or_hold = float(policy_hold_credit)
        mode = "hold"

    components = {
        "impact_f1": float(impact_f1),
        "csrq": float(csrq),
        "recommendation": float(faithfulness_x_clarity),
        "pipeline_integrity": float(pipeline_integrity),
        "execution_or_hold": exec_or_hold,
    }
    score = sum(WEIGHTS[k] * components[k] for k in WEIGHTS)
    return EEDQResult(eedq=score, components=components, mode=mode)
