"""Recommendation Agent — Faithfulness × Clarity via Gemini judge."""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field

from agents.case_state import CaseState
from config import get_settings
from services.gemini_client import get_gemini_client


class JudgeRubric(BaseModel):
    faithfulness: float = Field(ge=0.0, le=1.0)
    clarity: float = Field(ge=0.0, le=1.0)
    rationale: str = ""


@dataclass
class RecommendationScores:
    faithfulness: float
    clarity: float
    faithfulness_x_clarity: float
    rationale: str
    judge_model: str


def _facts_block(state: CaseState) -> str:
    lines = [
        f"case_id: {state.case_id}",
        f"title: {state.title}",
        f"narrative: {state.narrative}",
        "events:",
    ]
    for e in state.events:
        lines.append(
            f"- [{e.source.value}] {e.event_id}: {e.summary} "
            f"(severity={e.severity}, port={e.affected_port}, region={e.affected_region}, "
            f"carrier={e.affected_carrier})"
        )
    lines.append("affected_shipments:")
    for s in state.shipments:
        lines.append(
            f"- {s.shipment_id} {s.origin}->{s.destination} "
            f"commodity={s.commodity.value} carrier={s.current_carrier} route={s.current_route}"
        )
    lines.append("options:")
    for o in state.all_options():
        lines.append(
            f"- {o.option_id} shipment={o.shipment_id} carrier={o.carrier} "
            f"route={o.route} eta_h={o.eta_hours} reroute_usd={o.reroute_cost_usd} "
            f"delay_usd={o.delay_cost_usd} notes={o.constraint_notes}"
        )
    return "\n".join(lines)


def score_recommendation(state: CaseState) -> RecommendationScores:
    if state.package is None:
        raise ValueError("Recommendation package required")
    settings = get_settings()
    model = settings.gemini_judge_model
    pkg = state.package
    prompt = f"""Score this coordinator recommendation package.

FACTS (only these are allowed — invented carriers/costs/ETAs are unfaithful):
{_facts_block(state)}

PACKAGE:
headline: {pkg.headline}
what_happened: {pkg.what_happened}
what_is_at_risk: {pkg.what_is_at_risk}
recommended_action: {pkg.recommended_action}
alternatives_summary: {pkg.alternatives_summary}
cost_snapshot: {pkg.cost_snapshot}
constraints_applied: {pkg.constraints_applied}
top_option_id: {pkg.top_option_id}
affected_shipment_ids: {pkg.affected_shipment_ids}

Score:
- faithfulness: 0-1 (1 = every claim grounded in FACTS; punish invented numbers/carriers)
- clarity: 0-1 (1 = readable by a non-technical ops coordinator)
- rationale: one short sentence without quotation marks
"""
    client = get_gemini_client()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={
            "system_instruction": (
                "You are an evaluation judge for logistics recommendations. "
                "Be strict on faithfulness."
            ),
            "response_mime_type": "application/json",
            "response_schema": JudgeRubric,
        },
    )
    parsed = getattr(response, "parsed", None)
    if isinstance(parsed, JudgeRubric):
        rubric = parsed
    else:
        text = getattr(response, "text", None) or "{}"
        rubric = JudgeRubric.model_validate_json(text)
    product = rubric.faithfulness * rubric.clarity
    return RecommendationScores(
        faithfulness=rubric.faithfulness,
        clarity=rubric.clarity,
        faithfulness_x_clarity=product,
        rationale=rubric.rationale,
        judge_model=model,
    )
