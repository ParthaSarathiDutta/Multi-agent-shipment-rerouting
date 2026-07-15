"""Coordinator decision workspace — non-technical HITL UI over the multi-agent backend."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents import impact, options, recommendation
from agents.case_state import CaseState
from agents.orchestrator import DEFAULT_CASE_ID, execute_approved, reject_case
from config import get_settings
from mocks import mock_sap_tm
from mocks.demo_reset import reset_demo_fixtures
from mocks.scenario import load_canned_scenario
from schemas.models import ApprovalDecision, DecisionAction, RerouteOption
from services.langfuse_client import flush, observe
from ui.helpers import (
    COMMODITY_PLAIN,
    SOURCE_PLAIN,
    alerts_disagree,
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
html { scroll-behavior: smooth; }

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
section.main > div.block-container,
div[data-testid="stMainBlockContainer"],
.stMainBlockContainer {
  padding-top: 0.75rem !important;
  padding-bottom: 2rem !important;
  padding-left: 1.25rem !important;
  padding-right: 1.25rem !important;
  max-width: 100% !important;
  width: 100% !important;
}
.stApp > header { display: none !important; }
.stApp {
  --dc-teal: #0f6b7a;
  --dc-teal-deep: #0a4a56;
  --dc-cyan: #2ab3c7;
  --dc-coral: #e0684a;
  --dc-amber: #e8a317;
  --dc-mint: #2a9b6c;
  --dc-sky: #3a8fd4;
  background:
    radial-gradient(780px 420px at var(--bg-x, 8%) var(--bg-y, 0%), rgba(42, 179, 199, 0.38) 0%, transparent 58%),
    radial-gradient(640px 380px at 92% 8%, rgba(224, 104, 74, 0.22) 0%, transparent 55%),
    radial-gradient(520px 340px at 70% 88%, rgba(42, 155, 108, 0.18) 0%, transparent 50%),
    radial-gradient(480px 300px at 12% 78%, rgba(58, 143, 212, 0.16) 0%, transparent 48%),
    linear-gradient(165deg, #d4f0f4 0%, #eaf4f1 38%, #f3efe6 72%, #e8f2f6 100%);
  background-attachment: fixed;
  transition: background 0.4s ease;
}
h1 {
  font-family: 'Source Serif 4', Georgia, serif !important;
  font-weight: 700 !important;
  color: #0a3a44 !important;
  letter-spacing: -0.02em;
  line-height: 1.15 !important;
  font-size: 2.05rem !important;
}
h2 {
  font-family: 'Source Serif 4', Georgia, serif !important;
  color: #0d4550 !important;
  font-weight: 650 !important;
  margin-top: 1.75rem !important;
  padding-left: 0.7rem !important;
  border-left: 4px solid var(--dc-cyan);
}
h3 { color: #154854 !important; font-weight: 650 !important; }
.block-container {
  padding-top: 0.75rem;
  max-width: 100% !important;
  width: 100% !important;
}

@keyframes fade-up {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}
@keyframes soft-pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(42, 179, 199, 0.45); }
  50% { box-shadow: 0 0 0 7px rgba(42, 179, 199, 0); }
}
@keyframes decision-glow {
  0%, 100% { box-shadow: 0 8px 24px rgba(15, 107, 122, 0.12); border-color: #7ec8d4; }
  50% { box-shadow: 0 14px 34px rgba(224, 104, 74, 0.18); border-color: #e8a070; }
}
@keyframes agent-spin {
  to { transform: rotate(360deg); }
}
@keyframes agent-pop {
  0% { transform: scale(0.82); opacity: 0.4; }
  55% { transform: scale(1.08); }
  100% { transform: scale(1); opacity: 1; }
}
@keyframes connector-flow {
  0% { background-position: 0% 50%; }
  100% { background-position: 200% 50%; }
}
@keyframes celebrate-burst {
  0% { transform: scale(0.6); opacity: 0; }
  45% { transform: scale(1.05); opacity: 1; }
  100% { transform: scale(1); opacity: 1; }
}
@keyframes confetti-fall {
  0% { transform: translateY(-12px) rotate(0deg); opacity: 1; }
  100% { transform: translateY(28px) rotate(180deg); opacity: 0; }
}
@keyframes result-slide {
  from { opacity: 0; transform: translateY(24px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.agent-pipeline {
  display: flex; align-items: stretch; gap: 0.35rem;
  margin: 1rem 0 1.25rem; padding: 1.1rem 1rem;
  background: linear-gradient(135deg, rgba(255,255,255,0.95), rgba(232,250,252,0.9));
  border: 1px solid #8fd4e0; border-radius: 14px;
  box-shadow: 0 14px 36px rgba(15, 107, 122, 0.12);
  animation: fade-up 0.55s ease both;
}
.agent-pipeline.agent-pipeline-complete {
  border-color: #6fd4a0;
  background: linear-gradient(135deg, #f0fff6 0%, #ffffff 55%);
}
.agent-step {
  flex: 1; min-width: 0; text-align: center; position: relative;
  padding: 0.55rem 0.35rem 0.45rem; border-radius: 10px;
  transition: background 0.35s ease, transform 0.35s ease;
}
.agent-step.agent-pending { opacity: 0.55; }
.agent-step.agent-active {
  background: linear-gradient(180deg, #e8f9fc 0%, #ffffff 100%);
  animation: agent-pop 0.45s ease both;
}
.agent-step.agent-done {
  background: linear-gradient(180deg, #e8f8ef 0%, #ffffff 100%);
  animation: agent-pop 0.4s ease both;
}
.agent-icon-wrap {
  width: 52px; height: 52px; margin: 0 auto 0.45rem; position: relative;
}
.agent-icon {
  width: 52px; height: 52px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.35rem; font-weight: 700; color: #fff;
  background: linear-gradient(135deg, #0f6b7a, #2ab3c7);
  box-shadow: 0 6px 16px rgba(15, 107, 122, 0.25);
  position: relative; z-index: 2;
}
.agent-step.agent-done .agent-icon {
  background: linear-gradient(135deg, #2a9b6c, #5fd49a);
}
.agent-step.agent-pending .agent-icon {
  background: linear-gradient(135deg, #9eb8c0, #c5d8de);
  box-shadow: none;
}
.agent-ring {
  position: absolute; inset: -5px; border-radius: 50%;
  border: 3px solid transparent;
  border-top-color: #2ab3c7;
  border-right-color: #e0684a;
  animation: agent-spin 0.85s linear infinite;
  z-index: 1;
}
.agent-step.agent-done .agent-ring,
.agent-step.agent-pending .agent-ring { display: none; }
.agent-label {
  font-weight: 700; font-size: 0.82rem; color: #0d4550; line-height: 1.2;
}
.agent-sub {
  font-size: 0.72rem; color: #4d6a74; margin-top: 0.2rem; line-height: 1.25;
}
.agent-connector {
  flex: 0 0 28px; align-self: center; height: 4px; border-radius: 4px;
  background: #cfe8ee; position: relative; overflow: hidden;
}
.agent-connector::after {
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(90deg, #2ab3c7, #2a9b6c, #e8a317);
  background-size: 200% 100%;
  width: 0%; transition: width 0.65s ease;
}
.agent-connector.filled::after { width: 100%; }
.agent-connector.flowing::after {
  width: 100%;
  animation: connector-flow 1.1s linear infinite;
}
.agent-complete-banner {
  text-align: center; padding: 0.85rem 1rem; margin: 0.5rem 0 1rem;
  border-radius: 12px;
  background: linear-gradient(135deg, #d8f5e4, #eefcf4);
  border: 1px solid #7ad4a4;
  animation: celebrate-burst 0.65s ease both;
}
.agent-complete-banner strong { color: #0f5132; font-size: 1.02rem; }
.celebrate-row {
  display: flex; justify-content: center; gap: 0.45rem; margin-top: 0.45rem;
}
.celebrate-dot {
  width: 8px; height: 8px; border-radius: 50%;
  animation: confetti-fall 1.2s ease-in-out infinite;
}
.celebrate-dot:nth-child(1) { background: #e0684a; animation-delay: 0s; }
.celebrate-dot:nth-child(2) { background: #2ab3c7; animation-delay: 0.15s; }
.celebrate-dot:nth-child(3) { background: #e8a317; animation-delay: 0.3s; }
.celebrate-dot:nth-child(4) { background: #2a9b6c; animation-delay: 0.45s; }
.celebrate-dot:nth-child(5) { background: #3a8fd4; animation-delay: 0.6s; }
.result-reveal {
  animation: result-slide 0.7s ease both;
}
@media (max-width: 720px) {
  .agent-pipeline { flex-direction: column; align-items: stretch; }
  .agent-connector {
    flex: 0 0 16px; width: 4px; height: 16px; margin: 0 auto;
  }
  .agent-connector::after { width: 100% !important; height: 0%; }
  .agent-connector.filled::after,
  .agent-connector.flowing::after { height: 100% !important; }
}

.ops-bar {
  display: flex; justify-content: space-between; align-items: center;
  gap: 1rem; flex-wrap: wrap;
  background: linear-gradient(110deg, #0a4a56 0%, #0f6b7a 48%, #1a8a7a 100%);
  color: #eef5f7;
  border-radius: 10px; padding: 0.75rem 1.05rem; margin: 0 0 1rem 0;
  animation: fade-up 0.55s ease both;
  box-shadow: 0 10px 28px rgba(10, 74, 86, 0.28);
  border: 1px solid rgba(42, 179, 199, 0.35);
}
.ops-bar strong { font-size: 1.02rem; letter-spacing: 0.01em; }
.ops-chip {
  background: linear-gradient(135deg, #2ab3c7, #3a8fd4);
  color: #f4fcfe; border-radius: 5px;
  padding: 0.22rem 0.6rem; font-size: 0.78rem; font-weight: 700;
  box-shadow: 0 2px 8px rgba(42, 179, 199, 0.35);
}
.hero-kicker {
  text-transform: uppercase; letter-spacing: 0.12em; font-size: 0.72rem;
  font-weight: 700; color: var(--dc-coral); margin-bottom: 0.3rem;
  animation: fade-in 0.6s ease 0.08s both;
}
.lead {
  font-size: 1.08rem; color: #2a4550; line-height: 1.45; margin: 0.4rem 0 1rem;
  animation: fade-up 0.55s ease 0.12s both;
}
.card {
  background: rgba(255,255,255,0.88); border: 1px solid #9ec9d2;
  border-radius: 10px; padding: 1rem 1.15rem; margin-bottom: 0.75rem;
}
.card-accent { border-left: 4px solid var(--dc-teal); }
.card-warn { border-left: 4px solid var(--dc-amber); background: #fff8e8; }
.card-decision {
  border: 1px solid var(--dc-teal); background: rgba(255,255,255,0.94);
  box-shadow: 0 10px 28px rgba(15, 107, 122, 0.1);
}
.step-row { display: flex; gap: 0.4rem; flex-wrap: wrap; margin: 0.6rem 0 1.1rem; }
.step {
  background: #ffffff; border: 1px solid #b5d5dc; border-radius: 6px;
  padding: 0.34rem 0.72rem; font-size: 0.8rem; color: #355560; font-weight: 600;
  transition: transform 0.25s ease, background 0.25s ease, color 0.25s ease, border-color 0.25s ease;
  animation: fade-up 0.45s ease both;
}
.step:nth-child(1) { animation-delay: 0.05s; border-bottom: 3px solid var(--dc-sky); }
.step:nth-child(2) { animation-delay: 0.12s; border-bottom: 3px solid var(--dc-amber); }
.step:nth-child(3) { animation-delay: 0.19s; border-bottom: 3px solid var(--dc-coral); }
.step:nth-child(4) { animation-delay: 0.26s; border-bottom: 3px solid var(--dc-mint); }
.step-on {
  background: linear-gradient(135deg, #0f6b7a, #1a8a7a);
  color: #f4f8f9; border-color: transparent;
  animation: fade-up 0.45s ease both, soft-pulse 2.4s ease-in-out 0.6s infinite;
}
.step-done {
  background: #d8f3e4; color: #176042; border-color: #8fd4b0;
}
.pill {
  display: inline-block; padding: 0.32rem 0.75rem; border-radius: 6px;
  font-weight: 700; font-size: 0.85rem; margin: 0.35rem 0 0.6rem;
  animation: fade-up 0.5s ease 0.1s both;
}
.pill-idle { background: #d5e8ee; color: #1f4f5c; }
.pill-ready { background: linear-gradient(135deg, #ffe09a, #ffd166); color: #6a4200; }
.pill-ok { background: linear-gradient(135deg, #b8efcf, #7ad4a4); color: #0f5132; }
.pill-no { background: linear-gradient(135deg, #ffc9b8, #f5a089); color: #7a2418; }
.muted { color: #4d6a74; font-size: 0.9rem; }

.section-anchor { scroll-margin-top: 1.25rem; height: 0; }
.jump-row {
  display: flex; gap: 0.75rem; align-items: center; flex-wrap: wrap;
  margin: 0.35rem 0 1rem;
  animation: fade-up 0.5s ease 0.18s both;
}
.jump-link {
  display: inline-flex; align-items: center; gap: 0.35rem;
  background: linear-gradient(135deg, #e0684a, #e8a317);
  color: #fffaf5 !important; text-decoration: none !important;
  border-radius: 8px; padding: 0.55rem 0.95rem; font-weight: 700; font-size: 0.92rem;
  box-shadow: 0 6px 18px rgba(224, 104, 74, 0.32);
  transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
}
.jump-link:hover {
  transform: translateY(-2px);
  filter: brightness(1.05);
  box-shadow: 0 10px 24px rgba(224, 104, 74, 0.4);
}
.jump-hint { color: #4d6a74; font-size: 0.88rem; }

/* Scroll-triggered reveals (toggled by injected JS; invisible only when JS is live) */
html[data-dc-motion-ready] .scroll-reveal:not(.is-visible) {
  opacity: 0;
  transform: translateY(18px);
}
.scroll-reveal {
  transition: opacity 0.55s ease, transform 0.55s ease;
}
.scroll-reveal.is-visible {
  opacity: 1;
  transform: translateY(0);
}
.scroll-reveal-delay-1 { transition-delay: 0.06s; }
.scroll-reveal-delay-2 { transition-delay: 0.12s; }
.scroll-reveal-delay-3 { transition-delay: 0.18s; }

div[data-testid="stMetric"] {
  background: rgba(255,255,255,0.9); border: 1px solid #a8cfd8;
  border-radius: 12px; padding: 0.7rem 0.9rem;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
  animation: fade-up 0.55s ease both;
  border-top: 3px solid var(--dc-teal);
}
div[data-testid="stHorizontalBlock"] > div:nth-child(1) div[data-testid="stMetric"] {
  animation-delay: 0.05s;
  border-top-color: var(--dc-coral);
  background: linear-gradient(180deg, #fff3ee 0%, rgba(255,255,255,0.92) 55%);
}
div[data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stMetric"] {
  animation-delay: 0.12s;
  border-top-color: var(--dc-sky);
  background: linear-gradient(180deg, #eef6fc 0%, rgba(255,255,255,0.92) 55%);
}
div[data-testid="stHorizontalBlock"] > div:nth-child(3) div[data-testid="stMetric"] {
  animation-delay: 0.19s;
  border-top-color: var(--dc-mint);
  background: linear-gradient(180deg, #eaf8f0 0%, rgba(255,255,255,0.92) 55%);
}
div[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 26px rgba(15, 107, 122, 0.14);
}
div[data-testid="stMetricLabel"] { color: #3f6570 !important; }
div[data-testid="stMetricValue"] { color: #0a3a44 !important; font-weight: 700 !important; }

div[data-testid="stVerticalBlockBorderWrapper"] {
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
  border-color: #9ec9d2 !important;
  background: rgba(255,255,255,0.86);
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 28px rgba(15, 107, 122, 0.12);
  border-color: #2ab3c7 !important;
}

#decision-zone-mark + div div[data-testid="stVerticalBlockBorderWrapper"],
.decision-focus div[data-testid="stVerticalBlockBorderWrapper"] {
  animation: decision-glow 2.8s ease-in-out infinite;
  border-width: 2px !important;
  background: linear-gradient(180deg, #eefafb 0%, #ffffff 40%);
}

.stButton > button {
  border-radius: 8px !important; font-weight: 650 !important;
  border: 1px solid #0f6b7a !important;
  background: #ffffff !important;
  color: #0f6b7a !important;
  transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease !important;
}
.stButton > button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 18px rgba(15, 107, 122, 0.2) !important;
  background: #e8f7f9 !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
  background: linear-gradient(135deg, #0f6b7a, #2ab3c7) !important;
  color: #f4fbfd !important;
  border: none !important;
  box-shadow: 0 6px 16px rgba(15, 107, 122, 0.28) !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="baseButton-primary"]:hover {
  filter: brightness(1.06);
  box-shadow: 0 10px 22px rgba(42, 179, 199, 0.35) !important;
}
div[data-testid="stAlert"] {
  animation: fade-up 0.5s ease both;
  border-radius: 10px !important;
}
div[data-testid="stAlert"][kind="info"],
div[data-baseweb="notification"]:has([data-testid="stMarkdownContainer"]) {
  border-left: 4px solid var(--dc-sky) !important;
}
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0a4a56 0%, #125f6c 55%, #1a7a6e 100%) !important;
}
[data-testid="stSidebar"] * { color: #e8f4f6 !important; }
[data-testid="stSidebar"] .stButton > button {
  background: rgba(255,255,255,0.12) !important;
  color: #f4fcfe !important;
  border: 1px solid rgba(42, 179, 199, 0.55) !important;
}

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
  }
  .scroll-reveal { opacity: 1 !important; transform: none !important; }
}
</style>
"""

MOTION_JS = """
<script>
(function () {
  const doc = window.parent.document;
  if (!doc || doc.documentElement.dataset.dcMotionBound === "1") return;
  doc.documentElement.dataset.dcMotionBound = "1";

  const reduce = window.parent.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const app = doc.querySelector(".stApp");
  doc.documentElement.dataset.dcMotionReady = "1";

  function markReveals() {
    const root = doc.querySelector('[data-testid="stAppViewContainer"]') || doc;
    // Below-fold content only — hero metrics already use entrance keyframes.
    const candidates = root.querySelectorAll(
      'h2, div[data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stDataFrame"], ' +
      'div[data-testid="stExpander"], div[data-testid="stRadio"]'
    );
    candidates.forEach(function (el, i) {
      if (el.dataset.revealBound === "1") return;
      el.dataset.revealBound = "1";
      el.classList.add("scroll-reveal");
      el.classList.add("scroll-reveal-delay-" + String((i % 3) + 1));
    });
  }

  function observe() {
    if (reduce) {
      doc.querySelectorAll(".scroll-reveal").forEach(function (el) {
        el.classList.add("is-visible");
      });
      return;
    }
    const rootEl = scrollRoot();
    const ioRoot = rootEl === window.parent ? null : rootEl;
    const vh = (ioRoot && ioRoot.clientHeight) || window.parent.innerHeight || 800;
    const io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { root: ioRoot, rootMargin: "0px 0px -6% 0px", threshold: 0.08 }
    );
    doc.querySelectorAll(".scroll-reveal:not(.is-visible)").forEach(function (el) {
      const top = el.getBoundingClientRect().top;
      if (top < vh * 0.92) {
        el.classList.add("is-visible");
      } else {
        io.observe(el);
      }
    });
  }

  function scrollRoot() {
    return (
      doc.querySelector("section.main") ||
      doc.querySelector('[data-testid="stAppViewContainer"]') ||
      window.parent
    );
  }

  function onScroll() {
    if (!app || reduce) return;
    const root = scrollRoot();
    const y =
      (root && root.scrollTop) ||
      window.parent.scrollY ||
      doc.documentElement.scrollTop ||
      0;
    const x = Math.min(28, y * 0.04);
    const yy = Math.min(18, y * 0.03);
    app.style.setProperty("--bg-x", x + "%");
    app.style.setProperty("--bg-y", yy + "%");
  }

  function wireJumpLinks() {
    doc.querySelectorAll('a[href="#decision-zone"]').forEach(function (a) {
      if (a.dataset.jumpBound === "1") return;
      a.dataset.jumpBound = "1";
      a.addEventListener("click", function (e) {
        e.preventDefault();
        const target =
          doc.getElementById("decision-zone") ||
          doc.getElementById("decision-zone-mark");
        if (!target) return;
        target.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
      });
    });
  }

  function refresh() {
    markReveals();
    observe();
    wireJumpLinks();
    markResultReveal();
  }

  function markResultReveal() {
    const heading = doc.getElementById("result-heading");
    if (!heading || heading.dataset.resultBound === "1") return;
    heading.dataset.resultBound = "1";
    let block = heading.closest('[data-testid="stMarkdownContainer"]');
    if (!block) return;
    let el = block.parentElement;
    let count = 0;
    while (el && count < 14) {
      el = el.nextElementSibling;
      if (!el) break;
      if (el.querySelector && el.querySelector("#result-heading")) break;
      el.style.animation = "result-slide 0.65s ease both";
      el.style.animationDelay = String(count * 0.07) + "s";
      count += 1;
    }
  }

  refresh();
  window.parent.addEventListener("scroll", onScroll, { passive: true });
  const root = scrollRoot();
  if (root && root.addEventListener) {
    root.addEventListener("scroll", onScroll, { passive: true });
  }
  onScroll();

  const main = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.body;
  const mo = new MutationObserver(function () {
    window.clearTimeout(window.__dcMotionTimer);
    window.__dcMotionTimer = window.setTimeout(refresh, 80);
  });
  mo.observe(main, { childList: true, subtree: true });
})();
</script>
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


def _inject_motion() -> None:
    """Scroll reveals + soft parallax via parent-document JS (Streamlit iframe bridge)."""
    import streamlit.components.v1 as components

    components.html(MOTION_JS, height=0, width=0)


AGENT_STEPS = [
    ("Impact", "📡", "Reading alerts & finding affected loads"),
    ("Options", "🧭", "Ranking safe reroutes"),
    ("Recommendation", "📋", "Writing your decision package"),
]


def _agent_step_class(index: int, active: int, *, complete: bool = False) -> str:
    if complete:
        return "agent-done"
    if active < 0:
        return "agent-pending"
    if index < active:
        return "agent-done"
    if index == active:
        return "agent-active"
    return "agent-pending"


def _agent_connector_class(index: int, active: int, *, complete: bool = False) -> str:
    if active < 0:
        return "agent-connector"
    if complete or index < active:
        return "agent-connector filled"
    if index == active:
        return "agent-connector flowing"
    return "agent-connector"


def _agent_pipeline_html(active: int, *, complete: bool = False) -> str:
    parts: list[str] = []
    cls = "agent-pipeline agent-pipeline-complete" if complete else "agent-pipeline"
    parts.append(f'<div class="{cls}">')
    for i, (label, icon, sub) in enumerate(AGENT_STEPS):
        step_cls = _agent_step_class(i, active, complete=complete)
        ring = '<div class="agent-ring"></div>' if step_cls == "agent-active" else ""
        display_icon = "✓" if step_cls == "agent-done" else icon
        parts.append(
            f'<div class="agent-step {step_cls}">'
            f'<div class="agent-icon-wrap">{ring}'
            f'<div class="agent-icon">{display_icon}</div></div>'
            f'<div class="agent-label">{label} Agent</div>'
            f'<div class="agent-sub">{sub}</div></div>'
        )
        if i < len(AGENT_STEPS) - 1:
            parts.append(
                f'<div class="{_agent_connector_class(i, active, complete=complete)}"></div>'
            )
    parts.append("</div>")
    if complete:
        parts.append(
            '<div class="agent-complete-banner">'
            "<strong>✓ Decision package ready</strong>"
            '<div class="celebrate-row">'
            + "".join('<span class="celebrate-dot"></span>' for _ in range(5))
            + "</div></div>"
        )
    return "".join(parts)


def _celebrate_ready_html() -> str:
    return (
        '<div class="agent-complete-banner">'
        "<strong>✓ Recommendation ready for your review</strong>"
        '<div class="celebrate-row">'
        + "".join('<span class="celebrate-dot"></span>' for _ in range(5))
        + "</div></div>"
    )


def _jump_to_decision() -> None:
    st.markdown(
        '<div class="jump-row">'
        '<a class="jump-link" href="#decision-zone">↓ Jump to your decision</a>'
        '<span class="jump-hint">Skip the detail and go straight to Approve / Hold</span>'
        "</div>",
        unsafe_allow_html=True,
    )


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
        idx = 1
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
        pipeline_slot = st.empty()
        with observe("orchestrator_recommend", metadata={"case_id": DEFAULT_CASE_ID}):
            state = CaseState(case_id=DEFAULT_CASE_ID)

            pipeline_slot.markdown(_agent_pipeline_html(0), unsafe_allow_html=True)
            state = impact.find_affected_shipments(state)

            pipeline_slot.markdown(_agent_pipeline_html(1), unsafe_allow_html=True)
            state = options.rank_options(state)

            pipeline_slot.markdown(_agent_pipeline_html(2), unsafe_allow_html=True)
            state = recommendation.build_package(state)
            flush()

        pipeline_slot.markdown(_agent_pipeline_html(3, complete=True), unsafe_allow_html=True)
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
        st.session_state._package_ready = True
        st.session_state._toast = "Recommendation package is ready for your review."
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
        st.session_state._toast = "Approved — one shipment record updated."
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
        st.session_state._toast = "Held — no shipment records were changed."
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

    st.markdown(
        '<div id="decision-zone" class="section-anchor"></div>'
        '<div id="decision-zone-mark" class="section-anchor"></div>',
        unsafe_allow_html=True,
    )
    st.markdown("## Your decision")
    with st.container(border=True):
        st.text_input(
            "Your name (saved on the approval record)",
            key="coordinator_name",
            disabled=disabled,
            placeholder="e.g. Alex Rivera",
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


def _render_landing(scenario) -> None:
    _ops_bar("Live demo case")
    st.markdown('<div class="hero-kicker">Active disruption</div>', unsafe_allow_html=True)
    st.title(scenario.title)
    with st.container(border=True):
        st.markdown(scenario.narrative)
    st.markdown(
        '<p class="lead">This workspace prepares a ready-to-act reroute package. '
        "You stay in control: nothing updates shipment or carrier records until you approve.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(_step_html("idle"), unsafe_allow_html=True)
    st.markdown(_agent_pipeline_html(-1), unsafe_allow_html=True)
    st.caption("Three agents work in sequence — Impact, Options, then Recommendation.")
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

    if st.session_state.pop("_package_ready", False):
        st.markdown(_celebrate_ready_html(), unsafe_allow_html=True)
        st.success(
            "Review the summary below, pick a reroute if needed, "
            "then jump to **Your decision** to approve or hold."
        )

    if disabled:
        st.info(
            "Your decision is recorded. Review **Result** below, or use **Reset walkthrough** "
            "in the sidebar to run the scenario again."
        )

    if alerts_disagree(state.events):
        st.warning(
            "Alert levels don’t fully agree. Weather, port, and carrier signals differ in "
            "severity — read the alert details before you decide how confident to be."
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

    if not disabled:
        _jump_to_decision()

    st.info(
        "Approving updates **one** shipment only. The other loads listed below stay as they are "
        "until you act on them in a later pass (this demo focuses on one clear action)."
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
        with st.container(border=True):
            st.markdown(shipment_card_lines(s), unsafe_allow_html=True)

    st.markdown("## Recommended action")
    st.write(package.recommended_action)
    st.markdown(f"**Cost picture:** {package.cost_snapshot}")
    st.markdown(f"**Rules checked:** {package.constraints_applied}")
    st.markdown(f"**Other options considered:** {package.alternatives_summary}")

    st.markdown("## Compare options")
    st.caption("All options below already passed approved-carrier rules.")
    rows = comparison_rows(state.all_options(), state.shipments, package.top_option_id)
    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Suggested": st.column_config.TextColumn(
                "System pick",
                help="The option the system ranked highest for this load.",
            ),
            "Load": st.column_config.TextColumn("Shipment"),
            "New carrier": st.column_config.TextColumn("Carrier if rerouted"),
            "New route": st.column_config.TextColumn("Route if rerouted"),
            "ETA (h)": st.column_config.NumberColumn("ETA (hours)", format="%.0f"),
            "Reroute cost": st.column_config.TextColumn("Reroute cost"),
            "Delay if we wait": st.column_config.TextColumn("Cost if we wait"),
            "Est. savings": st.column_config.TextColumn(
                "Est. savings",
                help="Delay risk avoided minus reroute cost.",
            ),
            "Why safe": st.column_config.TextColumn(
                "Rules check",
                help="Why this carrier/route is allowed for the commodity.",
            ),
        },
    )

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
        with st.container(border=True):
            st.markdown(f"**Why this option is allowed**  \n{why}")

    if not disabled:
        _render_decision_zone(state, option, disabled=disabled)


def _render_result(state: CaseState) -> None:
    receipt = state.receipt
    assert receipt is not None
    st.markdown(
        '<h2 class="result-reveal" id="result-heading">Result</h2>',
        unsafe_allow_html=True,
    )
    if state.approval and state.approval.action == DecisionAction.REJECT:
        st.success("Held. No shipment records and no carrier notifications were changed.")
        with st.container(border=True):
            st.markdown(
                f"All **{len(state.shipments)}** at-risk loads remain on their current plans."
            )
    else:
        st.success("Approved and applied to one shipment.")
        b = st.session_state.before_snapshot
        a = st.session_state.after_snapshot
        if b and a:
            with st.container(border=True):
                st.markdown(plain_before_after(b, a))
        updated_id = (receipt.sap_shipment_ids_updated or [None])[0]
        still = [s for s in state.shipments if s.shipment_id != updated_id]
        if still:
            st.markdown("**Still at risk (not changed in this approval)**")
            for s in still:
                st.markdown(
                    f"- {COMMODITY_PLAIN.get(s.commodity, s.commodity.value)} · "
                    f"{lane(s.origin, s.destination)}"
                )
        with st.container(border=True):
            st.markdown("**Confirmation checklist**")
            st.markdown(
                f"- **Decided by:** {state.approval.decided_by if state.approval else '—'}  \n"
                f"- **Note:** {(state.approval.notes if state.approval else '') or '—'}  \n"
                f"- **Shipment updated:** {', '.join(receipt.sap_shipment_ids_updated) or 'none'}  \n"
                f"- **Carrier notified:** "
                f"{'Yes — notification recorded' if receipt.project44_notifications else 'No'}  \n"
                f"- **Confirmation id:** {receipt.receipt_id}"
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
    _inject_motion()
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
    if toast := st.session_state.pop("_toast", None):
        st.toast(toast, icon="✅")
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
