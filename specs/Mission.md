# Mission

## Project mission

Build a **multi-agent disruption response demo** for a global freight and logistics company that turns weather, port-congestion, and carrier-exception signals into **ranked, constraint-aware, plain-language rerouting recommendations**, then lets an operations coordinator **approve or reject** before any mock SAP TM / project44 write.

## Why this exists

Today, a disruption coordinator manually reconciles three signal sources, finds affected shipments in SAP TM, checks carrier constraints, compares reroute vs delay cost, and updates records by hand. During peak disruption windows, signals arrive faster than humans can process one-by-one.

This project’s mission is to **shift the coordinator’s job** from data gathering to **decision review**: the system prepares a ready-to-act recommendation package; the human remains the mandatory gate for production writes.

## Success looks like

- A disruption is detected from synthetic multi-source signals.
- Affected shipments are identified from mock SAP TM.
- Reroute options respect contractual carrier lists (hazmat, temp-controlled, oversized, standard).
- Options are ranked by reroute cost vs delay cost.
- A non-technical coordinator can read and act on a plain-language package in the UI.
- No SAP / carrier notification write happens without explicit human approval.
- Every agent and the full pipeline have measurable evaluation metrics.
- Observability (Langfuse) makes agent steps, latencies, and failures visible during the demo.

## Non-goals (for this demo)

- Real Tomorrow.io, Portcast, project44, or SAP TM connectivity
- Fully autonomous production writes
- Replacing SAP TM as system of record
- Hyperscale simulation of all 45,000 active shipments

## Demo posture

Synthetic data, local mocks, strong UI + backend parity, and a timed build that still demonstrates the full human-in-the-loop multi-agent loop end to end.
