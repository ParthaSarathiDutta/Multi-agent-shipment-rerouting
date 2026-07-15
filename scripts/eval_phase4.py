#!/usr/bin/env python3
"""Phase 4 eval: print per-agent metrics + EEDQ + TTAR for the canned case."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import get_settings
from evals.pipeline import TTAR_SOFT_SLA_SECONDS
from evals.runner import report_as_dict, run_phase4_eval


def main() -> None:
    settings = get_settings()
    assert settings.gemini_api_key, "GEMINI_API_KEY required for judge + recommend path"

    report = run_phase4_eval()
    payload = report_as_dict(report)

    print("=" * 60)
    print(f"Phase 4 eval — {report.case_id}")
    print("=" * 60)
    print(
        f"Impact F1={report.impact.f1:.3f}  "
        f"P={report.impact.precision:.3f} R={report.impact.recall:.3f}  "
        f"critical_miss={report.impact.critical_miss_rate:.3f}"
    )
    print(
        f"CSRQ={report.csrq.csrq:.3f}  "
        f"compliance={report.csrq.constraint_compliance:.3f}  "
        f"feasibility={report.csrq.slot_feasibility:.3f}  "
        f"NDCG@3={report.csrq.ndcg_at_3:.3f}  "
        f"violations={report.csrq.violation_count}"
    )
    print(
        f"Recommendation Faithfulness={report.recommendation.faithfulness:.3f}  "
        f"Clarity={report.recommendation.clarity:.3f}  "
        f"Faith×Clarity={report.recommendation.faithfulness_x_clarity:.3f}  "
        f"[{report.recommendation.judge_model}]"
    )
    if report.recommendation.rationale:
        print(f"  judge: {report.recommendation.rationale[:160]}")
    print(
        f"Pipeline integrity={report.pipeline.integrity:.3f}  "
        f"order_ok={report.pipeline.step_order_ok}  "
        f"TTAR={report.ttar_seconds:.1f}s  "
        f"soft_SLA(<={TTAR_SOFT_SLA_SECONDS:.0f}s)={report.pipeline.within_soft_sla}"
    )
    print(
        f"SWE(approve)={report.swe_approve.swe:.3f}  "
        f"unauthorized={report.swe_approve.unauthorized_write_rate:.3f}  "
        f"fields={report.swe_approve.field_exactness:.3f}  "
        f"notify={report.swe_approve.notification_success:.3f}"
    )
    print(f"PolicyHoldCredit(reject)={report.policy_hold.policy_hold_credit:.3f}")
    print(
        f"EEDQ(approved)={report.eedq_approved.eedq:.3f}  "
        f"EEDQ(hold)={report.eedq_hold.eedq:.3f}"
    )
    print("=" * 60)

    out = ROOT / "data" / "phase4_eval_last.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Wrote {out.relative_to(ROOT)}")

    # Soft assertions for demo health
    assert report.impact.critical_miss_rate == 0.0, "critical-miss must be 0 on demo"
    assert report.csrq.violation_count == 0, "CSRQ constraint violations must be 0"
    assert report.policy_hold.policy_hold_credit == 1.0
    assert report.swe_approve.unauthorized_write_rate == 0.0
    assert report.swe_approve.swe > 0.0
    print("Phase 4 eval OK")


if __name__ == "__main__":
    main()
