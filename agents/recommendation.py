"""Recommendation Agent — Gemini plain-language package + Pydantic guardrails."""

from __future__ import annotations

from pydantic import BaseModel, Field

from schemas.models import RecommendationPackage, RerouteOption
from services.gemini_client import get_gemini_client
from services.langfuse_client import observe
from config import get_settings

from agents.case_state import CaseState


class RecommendationProse(BaseModel):
    headline: str
    what_happened: str
    what_is_at_risk: str
    recommended_action: str
    alternatives_summary: str
    cost_snapshot: str
    constraints_applied: str


def _facts_blob(state: CaseState) -> str:
    lines = [
        f"case_id: {state.case_id}",
        f"title: {state.title}",
        f"narrative: {state.narrative}",
        "events:",
    ]
    for e in state.events:
        lines.append(f"- [{e.source.value}] {e.event_id}: {e.summary} (severity={e.severity})")
    lines.append("affected_shipments:")
    for s in state.shipments:
        lines.append(
            f"- {s.shipment_id} {s.origin}->{s.destination} commodity={s.commodity.value} "
            f"carrier={s.current_carrier} route={s.current_route}"
        )
    lines.append("ranked_options (use only these ids/carriers/costs):")
    for opt in state.all_options():
        lines.append(
            f"- {opt.option_id} shipment={opt.shipment_id} carrier={opt.carrier} "
            f"route={opt.route} reroute_cost_usd={opt.reroute_cost_usd} "
            f"delay_cost_usd={opt.delay_cost_usd} rank_score={opt.rank_score} eta_hours={opt.eta_hours}"
        )
    return "\n".join(lines)


def _template_prose(state: CaseState, top: RerouteOption) -> RecommendationProse:
    alts = [
        o
        for o in state.options_by_shipment.get(top.shipment_id, [])
        if o.option_id != top.option_id
    ]
    alt_txt = "; ".join(f"{a.option_id} ({a.carrier}, ${a.reroute_cost_usd:,.0f})" for a in alts) or "None"
    commodities = sorted({s.commodity.value for s in state.shipments})
    return RecommendationProse(
        headline=state.title or "Disruption reroute recommendation",
        what_happened=state.narrative,
        what_is_at_risk=(
            f"{len(state.shipments)} shipments at risk including "
            + ", ".join(state.shipment_ids)
            + f" (commodities: {', '.join(commodities)})."
        ),
        recommended_action=(
            f"Approve {top.option_id}: move {top.shipment_id} onto {top.carrier} "
            f"via {top.route}. Reroute cost ${top.reroute_cost_usd:,.0f} vs expected delay "
            f"cost ${top.delay_cost_usd:,.0f}."
        ),
        alternatives_summary=alt_txt,
        cost_snapshot=(
            f"Top option saves about ${top.rank_score:,.0f} versus doing nothing "
            f"(delay {top.expected_delay_hours_if_noop:.0f}h)."
        ),
        constraints_applied=(
            "Only carriers on the approved list for each commodity were ranked; "
            "unapproved carriers were excluded."
        ),
    )


def _gemini_prose(state: CaseState, top: RerouteOption) -> RecommendationProse:
    settings = get_settings()
    client = get_gemini_client()
    system = (
        "You write plain-language disruption recommendations for freight coordinators. "
        "Use ONLY provided facts. Do not invent carriers, costs, ETAs, or shipment IDs."
    )
    prompt = (
        "Fill the recommendation fields from these facts.\n\n"
        f"{_facts_blob(state)}\n\n"
        f"Top option to recommend: {top.option_id} ({top.carrier})."
    )
    response = client.models.generate_content(
        model=settings.gemini_llm_model,
        contents=prompt,
        config={
            "system_instruction": system,
            "response_mime_type": "application/json",
            "response_schema": RecommendationProse,
        },
    )
    parsed = getattr(response, "parsed", None)
    if isinstance(parsed, RecommendationProse):
        return parsed
    text = getattr(response, "text", None) or ""
    return RecommendationProse.model_validate_json(text)


def build_package(state: CaseState) -> CaseState:
    with observe(
        "recommendation_agent",
        as_type="generation",
        metadata={"case_id": state.case_id},
    ) as gen:
        all_opts = state.all_options()
        if not all_opts:
            raise RuntimeError("No options available to recommend")
        top = max(all_opts, key=lambda o: o.rank_score)
        package_options: list[RerouteOption] = []
        for sid in state.shipment_ids:
            package_options.extend(state.options_by_shipment.get(sid, [])[:1])
        if top.option_id not in {o.option_id for o in package_options}:
            package_options.insert(0, top)

        try:
            prose = _gemini_prose(state, top)
            gen.update(output=prose.model_dump(), model=get_settings().gemini_llm_model)
        except Exception as exc:  # noqa: BLE001
            # Still require a Gemini attempt; fall back only if structured parse fails.
            prose = _template_prose(state, top)
            prose.headline = f"{prose.headline} (template after Gemini parse issue)"
            gen.update(
                output={"fallback": True, "error": str(exc)[:200], **prose.model_dump()},
                model=get_settings().gemini_llm_model,
            )

        if top.carrier not in prose.recommended_action and top.option_id not in prose.recommended_action:
            prose.recommended_action = (
                f"Approve {top.option_id}: move {top.shipment_id} to {top.carrier} "
                f"via {top.route} (reroute ${top.reroute_cost_usd:,.0f} vs delay "
                f"${top.delay_cost_usd:,.0f}). {prose.recommended_action}"
            )

        state.package = RecommendationPackage(
            case_id=state.case_id,
            headline=prose.headline,
            what_happened=prose.what_happened,
            what_is_at_risk=prose.what_is_at_risk,
            recommended_action=prose.recommended_action,
            alternatives_summary=prose.alternatives_summary,
            cost_snapshot=prose.cost_snapshot,
            constraints_applied=prose.constraints_applied,
            affected_shipment_ids=state.shipment_ids,
            options=package_options,
            top_option_id=top.option_id,
        )
        return state
