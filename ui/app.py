"""Coordinator decision workspace — non-technical HITL UI over the multi-agent backend."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.case_state import CaseState
from agents.orchestrator import DEFAULT_CASE_ID, execute_approved, reject_case, run_until_recommendation
from config import get_settings
from mocks import mock_sap_tm
from mocks.demo_reset import reset_demo_fixtures
from mocks.scenario import load_canned_scenario
from schemas.models import ApprovalDecision, DecisionAction, RerouteOption
from ui.helpers import (
    COMMODITY_PLAIN,
    SOURCE_PLAIN,
    alerts_disagree,
    carrier_name,
    comparison_rows,
    lane,
    langfuse_optional_link,
    max_severity,
    money,
    net_savings,
    option_choice_label,
    plain_before_after,
    preview_change,
    severity_words,
    shipment_card_lines,
    snapshot_shipment,
)

PAGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&family=Figtree:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Figtree', sans-serif; }

/* Hide Streamlit chrome (Deploy, menu bar, top spacer) */
header[data-testid="stHeader"],
div[data-testid="stToolbar"],
div[data-testid="stDecoration"],
div[data-testid="stStatusWidget"],
#MainMenu,
.stDeployButton,
button[kind="header"],
[data-testid="stBaseButton-header"],
[data-testid="stBaseButton-headerNoPadding"] {
  display: none !important;
  visibility: hidden !important;
  height: 0 !important;
  min-height: 0 !important;
  max-height: 0 !important;
  padding: 0 !important;
  margin: 0 !important;
  opacity: 0 !important;
  pointer-events: none !important;
}
section.main > div.block-container {
  padding-top: 0.75rem !important;
  padding-bottom: 2rem !important;
}
.stApp > header { display: none !important; }
.stApp {
  background:
    radial-gradient(900px 480px at 0% 0%, #c5d8e2 0%, transparent 55%),
    linear-gradient(180deg, #d9e4ea 0%, #e8eef1 45%, #e2e8eb 100%);
}
h1 {
  font-family: 'Source Serif 4', Georgia, serif !important;
  font-weight: 700 !important;
  color: #102028 !important;
  letter-spacing: -0.02em;
  line-height: 1.15 !important;
  font-size: 2.05rem !important;
}
h2 {
  font-family: 'Source Serif 4', Georgia, serif !important;
  color: #163038 !important;
  font-weight: 650 !important;
  margin-top: 1.75rem !important;
}
h3 { color: #1c3038 !important; font-weight: 650 !important; }
.block-container { padding-top: 0.75rem; max-width: 980px; }
.ops-bar {
  display: flex; justify-content: space-between; align-items: center;
  gap: 1rem; flex-wrap: wrap;
  background: #14343f; color: #eef5f7;
  border-radius: 8px; padding: 0.7rem 1rem; margin: 0 0 1rem 0;
}
.ops-bar strong { font-size: 1.02rem; letter-spacing: 0.01em; }
.ops-chip {
  background: #2a5561; color: #dce9ed; border-radius: 4px;
  padding: 0.2rem 0.55rem; font-size: 0.78rem; font-weight: 600;
}
.hero-kicker {
  text-transform: uppercase; letter-spacing: 0.12em; font-size: 0.72rem;
  font-weight: 700; color: #3a5a64; margin-bottom: 0.3rem;
}
.lead { font-size: 1.08rem; color: #2a3d45; line-height: 1.45; margin: 0.4rem 0 1rem; }
.card {
  background: rgba(255,255,255,0.82); border: 1px solid #b7c7ce;
  border-radius: 8px; padding: 1rem 1.15rem; margin-bottom: 0.75rem;
}
.card-accent { border-left: 4px solid #1f5a68; }
.card-warn { border-left: 4px solid #b7791f; background: #fff9ef; }
.card-decision {
  border: 1px solid #1f5a68; background: rgba(255,255,255,0.92);
  box-shadow: 0 10px 28px rgba(20,52,63,0.08);
}
.step-row { display: flex; gap: 0.35rem; flex-wrap: wrap; margin: 0.6rem 0 1.1rem; }
.step {
  background: #f7fafb; border: 1px solid #aebfc6; border-radius: 4px;
  padding: 0.32rem 0.7rem; font-size: 0.8rem; color: #3a4f57; font-weight: 600;
}
.step-on { background: #1f4f5c; color: #f4f8f9; border-color: #1f4f5c; }
.step-done { background: #d5e6db; color: #1d4a2c; border-color: #abc9b6; }
.pill {
  display: inline-block; padding: 0.3rem 0.7rem; border-radius: 4px;
  font-weight: 700; font-size: 0.85rem; margin: 0.35rem 0 0.6rem;
}
.pill-idle { background: #d9e0e4; color: #334047; }
.pill-ready { background: #f3e2b0; color: #5a4308; }
.pill-ok { background: #cfe8d5; color: #1c4a2a; }
.pill-no { background: #f0d4cf; color: #6a2d24; }
.muted { color: #5a6d75; font-size: 0.9rem; }
div[data-testid="stMetric"] {
  background: rgba(255,255,255,0.82); border: 1px solid #b7c7ce;
  border-radius: 8px; padding: 0.65rem 0.85rem;
}
div[data-testid="stMetricLabel"] { color: #4a616a !important; }
div[data-testid="stMetricValue"] { color: #14343f !important; font-weight: 700 !important; }
.stButton > button {
  border-radius: 6px !important; font-weight: 650 !important;
  border: 1px solid #1f4f5c !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
  background: #1f4f5c !important; color: #f4f8f9 !important;
}
</style>
"""


def _init_state() -> None:
    defaults = {
        "case_state": None,
        "selected_option_id": None,
        "before_snapshot": None,
        "after_snapshot": None,
        "decided": False,
        "phase": "idle",
        "last_error": None,
        "last_error_detail": None,
        "coordinator_name": "Alex Rivera",
        "decision_notes": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _ops_bar(subtitle: str = "") -> None:
    extra = f'<span class="ops-chip">{subtitle}</span>' if subtitle else ""
    st.markdown(
        f'<div class="ops-bar"><strong>Disruption Coordinator</strong>{extra}</div>',
        unsafe_allow_html=True,
    )


def _step_html(phase: str) -> str:
    # idle=1, ready=3 (decision), decided=4
    steps = [
        "1. Review alert",
        "2. Check recommendation",
        "3. Approve or hold",
        "4. Confirm result",
    ]
    if phase == "idle":
        idx = 0
    elif phase == "ready":
        idx = 2
    else:
        idx = 3
    bits = []
    for i, label in enumerate(steps):
        cls = "step"
        if phase == "decided":
            cls += " step-done" if i < 3 else " step-on"
        elif i < idx:
            cls += " step-done"
        elif i == idx:
            cls += " step-on"
        bits.append(f'<span class="{cls}">{label}</span>')
    return '<div class="step-row">' + "".join(bits) + "</div>"


def _status_pill(phase: str, state: CaseState | None) -> str:
    if phase == "idle":
        cls, label = "pill-idle", "Waiting for you to prepare a recommendation"
    elif phase == "ready":
        cls, label = "pill-ready", "Ready for your decision — nothing changed yet"
    elif state and state.approval and state.approval.action == DecisionAction.APPROVE:
        cls, label = "pill-ok", "Approved — one shipment record updated"
    elif state and state.approval and state.approval.action == DecisionAction.REJECT:
        cls, label = "pill-no", "Held — no shipment records were changed"
    else:
        cls, label = "pill-idle", phase
    return f'<span class="pill {cls}">{label}</span>'


def _friendly_error(prefix: str, exc: Exception) -> None:
    st.session_state.last_error = (
        f"{prefix} Nothing was changed in shipment records. "
        "Contact the project team if this keeps happening."
    )
    st.session_state.last_error_detail = str(exc)


def _run_analysis() -> None:
    settings = get_settings()
    if not settings.gemini_api_key.strip():
        st.session_state.last_error = (
            "We couldn’t prepare the recommendation yet. "
            "Ask the project team to finish setup — nothing was changed."
        )
        st.session_state.last_error_detail = "GEMINI_API_KEY missing"
        return
    try:
        with st.spinner(
            "Gathering weather, port, and carrier alerts… finding affected shipments… "
            "ranking safe reroutes… writing a plain-language recommendation…"
        ):
            state = run_until_recommendation(DEFAULT_CASE_ID)
        st.session_state.case_state = state
        st.session_state.selected_option_id = (
            state.package.top_option_id if state.package else None
        )
        st.session_state.before_snapshot = None
        st.session_state.after_snapshot = None
        st.session_state.decided = False
        st.session_state.phase = "ready"
        st.session_state.last_error = None
        st.session_state.last_error_detail = None
        st.session_state.decision_notes = ""
    except Exception as exc:  # noqa: BLE001
        _friendly_error("We couldn’t build the recommendation package.", exc)


def _selected_option(state: CaseState) -> RerouteOption | None:
    option_id = st.session_state.get("option_radio") or st.session_state.selected_option_id
    if not option_id:
        return None
    return next((o for o in state.all_options() if o.option_id == option_id), None)


def _approve() -> None:
    state: CaseState = st.session_state.case_state
    option = _selected_option(state) if state else None
    if not state or not state.package or option is None:
        st.session_state.last_error = "Choose a reroute option before approving."
        return
    st.session_state.selected_option_id = option.option_id
    before = mock_sap_tm.get_shipment(option.shipment_id)
    st.session_state.before_snapshot = snapshot_shipment(before) if before else None
    notes = (st.session_state.get("decision_notes") or "").strip() or "Approved in coordinator workspace"
    approval = ApprovalDecision(
        case_id=state.case_id,
        action=DecisionAction.APPROVE,
        selected_option_id=option.option_id,
        decided_by=st.session_state.coordinator_name or "coordinator",
        notes=notes,
    )
    try:
        updated = execute_approved(state, approval)
        st.session_state.case_state = updated
        after = mock_sap_tm.get_shipment(option.shipment_id)
        st.session_state.after_snapshot = snapshot_shipment(after) if after else None
        st.session_state.decided = True
        st.session_state.phase = "decided"
        st.session_state.last_error = None
        st.session_state.last_error_detail = None
    except Exception as exc:  # noqa: BLE001
        _friendly_error("We couldn’t apply the update.", exc)


def _reject() -> None:
    state: CaseState = st.session_state.case_state
    if not state:
        return
    notes = (st.session_state.get("decision_notes") or "").strip() or (
        "Held in coordinator workspace — no changes"
    )
    try:
        updated = reject_case(
            state,
            decided_by=st.session_state.coordinator_name or "coordinator",
            notes=notes,
        )
        st.session_state.case_state = updated
        st.session_state.before_snapshot = None
        st.session_state.after_snapshot = None
        st.session_state.decided = True
        st.session_state.phase = "decided"
        st.session_state.last_error = None
        st.session_state.last_error_detail = None
    except Exception as exc:  # noqa: BLE001
        _friendly_error("We couldn’t record the hold.", exc)


def _start_over() -> None:
    reset_demo_fixtures()
    st.session_state.case_state = None
    st.session_state.selected_option_id = None
    st.session_state.before_snapshot = None
    st.session_state.after_snapshot = None
    st.session_state.decided = False
    st.session_state.phase = "idle"
    st.session_state.last_error = None
    st.session_state.last_error_detail = None
    st.session_state.decision_notes = ""
    st.session_state._flash = (
        "Walkthrough reset. Sample shipment records restored to the starting scenario."
    )


def _render_decision_zone(state: CaseState, option: RerouteOption | None, *, disabled: bool) -> None:
    package = state.package
    assert package is not None
    remaining = [s for s in state.shipments if option is None or s.shipment_id != option.shipment_id]

    st.markdown("## Your decision")
    st.markdown('<div class="card card-decision">', unsafe_allow_html=True)

    st.text_input(
        "Your name (saved on the approval record)",
        key="coordinator_name",
        disabled=disabled,
    )
    st.text_area(
        "Optional note (why you approve or hold)",
        key="decision_notes",
        disabled=disabled,
        height=70,
        placeholder="Example: Accepting suggested oversized reroute; will review hazmat separately.",
    )

    if option:
        ship = next((s for s in state.shipments if s.shipment_id == option.shipment_id), None)
        if ship:
            st.markdown(preview_change(ship, option))
        if option.option_id != package.top_option_id:
            top = next(o for o in package.options if o.option_id == package.top_option_id)
            delta = net_savings(option) - net_savings(top)
            st.warning(
                "You are overriding the system’s top suggestion. "
                f"Estimated savings difference vs top pick: {money(delta)}."
            )
        st.info(
            f"**This approval updates one load only.** "
            f"{len(remaining)} other load(s) stay unchanged until someone acts on them: "
            + ", ".join(
                f"{COMMODITY_PLAIN.get(s.commodity, s.commodity.value)} ({lane(s.origin, s.destination)})"
                for s in remaining
            )
        )
    else:
        st.warning("Select a reroute option above before approving.")

    st.markdown(
        "**Approve** updates the selected shipment’s carrier/route and records a carrier notification.  \n"
        "**Hold** leaves every shipment exactly as it is."
    )
    a1, a2 = st.columns(2)
    with a1:
        if st.button(
            "Approve this reroute",
            type="primary",
            use_container_width=True,
            disabled=disabled or option is None,
            key="approve_btn_main",
        ):
            _approve()
            st.rerun()
    with a2:
        if st.button(
            "Hold — change nothing",
            use_container_width=True,
            disabled=disabled,
            key="hold_btn_main",
        ):
            _reject()
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def _render_landing(scenario) -> None:
    _ops_bar("Live demo case")
    st.markdown('<div class="hero-kicker">Active disruption</div>', unsafe_allow_html=True)
    st.title(scenario.title)
    st.markdown(
        f'<div class="card card-accent">{scenario.narrative}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="lead">This workspace prepares a ready-to-act reroute package. '
        "You stay in control: nothing updates shipment or carrier records until you approve.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(_step_html("idle"), unsafe_allow_html=True)
    if st.button("Prepare recommendation", type="primary", use_container_width=True):
        _run_analysis()
        st.rerun()
    st.caption("Takes about half a minute. Alerts, shipments, and options are gathered for you.")


def _render_package(state: CaseState) -> None:
    package = state.package
    assert package is not None
    sev = max_severity(state.events)
    disabled = bool(st.session_state.decided)

    _ops_bar("Decision package")
    st.markdown('<div class="hero-kicker">Your decision package</div>', unsafe_allow_html=True)
    st.title(package.headline)
    st.markdown(_status_pill(st.session_state.phase, state), unsafe_allow_html=True)
    st.markdown(_step_html("decided" if disabled else "ready"), unsafe_allow_html=True)

    if alerts_disagree(state.events):
        st.markdown(
            '<div class="card card-warn"><strong>Alert levels don’t fully agree.</strong> '
            "Weather, port, and carrier signals differ in severity — read the details below "
            "before you decide how confident to be.</div>",
            unsafe_allow_html=True,
        )

    m1, m2, m3 = st.columns(3)
    m1.metric("Severity", severity_words(sev))
    m2.metric("Loads at risk", len(state.shipments))
    top = next((o for o in package.options if o.option_id == package.top_option_id), None)
    m3.metric(
        "Est. savings (top suggestion)",
        money(net_savings(top) if top else 0),
    )
    st.caption("Estimated savings = delay risk avoided minus reroute cost for the top suggestion.")

    st.markdown(
        f'<div class="card"><strong>Important:</strong> Approving updates '
        f"<em>one</em> shipment. The other loads listed below stay as they are "
        f"until you act on them in a later pass (this demo walkthrough focuses on one clear action).</div>",
        unsafe_allow_html=True,
    )

    st.markdown("## What happened")
    st.write(package.what_happened)
    with st.expander("See the alerts that triggered this", expanded=True):
        for event in state.events:
            src = SOURCE_PLAIN.get(event.source, event.source.value)
            st.markdown(
                f"**{src}** — {event.summary}  \n"
                f'<span class="muted">Severity {severity_words(event.severity)}</span>',
                unsafe_allow_html=True,
            )

    st.markdown("## What is at risk")
    st.write(package.what_is_at_risk)
    for s in state.shipments:
        st.markdown(
            f'<div class="card">{shipment_card_lines(s)}</div>',
            unsafe_allow_html=True,
        )

    st.markdown("## Recommended action")
    st.write(package.recommended_action)
    st.markdown(f"**Cost picture:** {package.cost_snapshot}")
    st.markdown(f"**Rules checked:** {package.constraints_applied}")
    st.markdown(f"**Other options considered:** {package.alternatives_summary}")

    st.markdown("## Compare options")
    st.caption("All options below already passed approved-carrier rules.")
    rows = comparison_rows(state.all_options(), state.shipments, package.top_option_id)
    st.dataframe(rows, use_container_width=True, hide_index=True)

    st.markdown("## Choose a reroute")
    selectable = package.options
    by_ship = {s.shipment_id: s for s in state.shipments}
    labels = {
        o.option_id: option_choice_label(
            o, by_ship.get(o.shipment_id), recommended=(o.option_id == package.top_option_id)
        )
        for o in selectable
    }
    current = st.session_state.selected_option_id or package.top_option_id
    if current not in labels and selectable:
        current = package.top_option_id

    choice = st.radio(
        "Which option should we apply?",
        options=list(labels.keys()),
        format_func=lambda oid: labels[oid],
        index=list(labels.keys()).index(current) if current in labels else 0,
        disabled=disabled,
        key="option_radio",
    )
    if not disabled:
        st.session_state.selected_option_id = choice

    option = _selected_option(state)
    if option and not disabled:
        why = option.constraint_notes or "Approved-carrier rules passed for this commodity."
        st.markdown(
            f'<div class="card card-accent"><strong>Why this option is allowed</strong><br/>{why}</div>',
            unsafe_allow_html=True,
        )

    if not disabled:
        _render_decision_zone(state, option, disabled=disabled)


def _render_result(state: CaseState) -> None:
    receipt = state.receipt
    assert receipt is not None
    st.markdown("## Result")
    if state.approval and state.approval.action == DecisionAction.REJECT:
        st.success("Held. No shipment records and no carrier notifications were changed.")
        st.markdown(
            f'<div class="card">All <strong>{len(state.shipments)}</strong> at-risk loads '
            "remain on their current plans.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.success("Approved and applied to one shipment.")
        b = st.session_state.before_snapshot
        a = st.session_state.after_snapshot
        if b and a:
            st.markdown(
                f'<div class="card card-accent">{plain_before_after(b, a)}</div>',
                unsafe_allow_html=True,
            )
        updated_id = (receipt.sap_shipment_ids_updated or [None])[0]
        still = [s for s in state.shipments if s.shipment_id != updated_id]
        if still:
            st.markdown("**Still at risk (not changed in this approval)**")
            for s in still:
                st.markdown(
                    f"- {COMMODITY_PLAIN.get(s.commodity, s.commodity.value)} · "
                    f"{lane(s.origin, s.destination)} (`{s.shipment_id}`)"
                )
        st.markdown(
            f'<div class="card">'
            f"<strong>Confirmation checklist</strong><br/>"
            f"• Decided by: {state.approval.decided_by if state.approval else '—'}<br/>"
            f"• Note: {(state.approval.notes if state.approval else '') or '—'}<br/>"
            f"• Shipment updated: {', '.join(receipt.sap_shipment_ids_updated) or 'none'}<br/>"
            f"• Carrier notified: "
            f"{'Yes — notification recorded' if receipt.project44_notifications else 'No'}<br/>"
            f"• Confirmation id: {receipt.receipt_id}"
            f"</div>",
            unsafe_allow_html=True,
        )

    if st.button("Reset walkthrough (restores sample shipments)", use_container_width=True):
        _start_over()
        st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="Disruption Coordinator",
        page_icon="◈",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    _init_state()

    scenario = load_canned_scenario()
    state: CaseState | None = st.session_state.case_state

    with st.sidebar:
        st.markdown("### Session")
        if st.button("Reset walkthrough", use_container_width=True):
            _start_over()
            st.rerun()
        st.caption("Restores sample shipments to the starting scenario.")
        st.markdown("---")
        with st.expander("Technical details (optional)"):
            host, link = langfuse_optional_link()
            st.caption(
                "For engineers during a live demo: open the run log to see "
                "each preparation step behind this screen."
            )
            st.markdown(link)
            st.caption(f"Host: {host}")
            if st.session_state.get("last_error_detail"):
                st.code(st.session_state.last_error_detail)

    if st.session_state.get("_flash"):
        st.success(st.session_state.pop("_flash"))
    if st.session_state.last_error:
        st.error(st.session_state.last_error)

    if state is None:
        _render_landing(scenario)
        return

    _render_package(state)
    if st.session_state.phase == "decided" and state.receipt:
        _render_result(state)


if __name__ == "__main__":
    main()
