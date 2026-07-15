# Suggested Architecture

## My prompts

- I have given the problem statement of a case study. Can you come up with a suggested architecture for this problem?
- I forgot to mention that I actually don't have all those API connections, so I would rely on you to generate the synthetic data.
- This is a timed demo setup, so we have to complete everything in two and a half hours.
- We need to generate this in three data (synthetic datasets for the three disruption sources).
- You can simplify the structure — keep the same architecture, but simplify the overall structure.
- As of now, can you just write the suggested architecture in a file called `suggested_architecture.md`, with my prompts as bullet points above a line?

---

## Problem in one sentence

Turn three independent disruption feeds into ranked, constraint-aware, plain-language reroute recommendations that a coordinator can approve, then execute in (mock) SAP TM and project44.

## Design constraints (demo)

- **No real API credentials** — all systems are synthetic local data.
- **Timed demo: ~2.5 hours** to build and show end-to-end.
- Same **logical multi-agent architecture** as the case study, but a **stripped local runtime**.

## What stays vs what gets cut

| Production idea | Demo substitute |
|---|---|
| Tomorrow.io / Portcast / project44 APIs | JSON fixtures + mock clients |
| SAP TM REST | Local `sap_shipments.json` read/write |
| Approved-carrier relational DB | `constraints.json` |
| EventBridge + Step Functions + ECS | One Python process, sequential orchestrator |
| Ops web UI | **Streamlit** coordinator UI (approve/reject HITL); CLI is dev-only fallback |
| Bedrock / cloud LLM | Gemini 3.5 Flash-Lite for recommendations; templated text fallback if no API key |
| 45k shipments | ~40 shipments, 1 canned disruption, 3–5 affected loads |

## Simplified architecture

```mermaid
flowchart TB
  subgraph data [Synthetic Data data/]
    Weather[weather_signals.json]
    Port[port_congestion.json]
    P44[project44_slots.json]
    SAP[sap_shipments.json]
    Cons[constraints.json]
  end

  subgraph mocks [Mock Clients]
    WeatherAPI[mock_tomorrow]
    PortAPI[mock_portcast]
    P44API[mock_project44]
    SapAPI[mock_sap_tm]
  end

  subgraph agents [Agents Python]
    Orch[Orchestrator]
    Impact[Impact Agent]
    Options[Options Agent]
    Rec[Recommendation Agent]
    Exec[Execution Agent]
  end

  subgraph hitl [HITL]
    UI[Streamlit Coordinator UI]
    Audit[audit_log.json]
  end

  Weather --> WeatherAPI
  Port --> PortAPI
  P44 --> P44API
  SAP --> SapAPI
  Cons --> Options

  WeatherAPI --> Orch
  PortAPI --> Orch
  P44API --> Orch
  Orch --> Impact
  Impact --> SapAPI
  Orch --> Options
  Options --> P44API
  Orch --> Rec
  Rec --> UI
  UI -->|approved| Exec
  Exec --> SapAPI
  Exec --> P44API
  Exec --> Audit
```

## Agent model (collapsed for speed)

Keep the **story** of specialized agents, but implement **5 modules** instead of 7 cloud services:

1. **Orchestrator** — loads the disruption case, calls agents in order, enforces “no write before approval.”
2. **Impact Agent** — given a signal (e.g. Port of LA congestion / SE US weather), finds matching shipments in mock SAP.
3. **Options Agent** — merges Constraint + Routing + Cost:
   - filter carriers by commodity rules in `constraints.json`
   - pull mock project44 slots/rates
   - score reroute cost vs delay cost
   - return top 3 ranked options per affected shipment
4. **Recommendation Agent** — builds a plain-language package (template first; LLM polish if API key available).
5. **Execution Agent** — only after Streamlit UI approval: update mock SAP shipment record + append project44 “notification” + audit log.

## Synthetic data design

Under `data/`:

- `weather_signals.json` — 2–3 events (one severe enough to trigger the demo)
- `port_congestion.json` — 4–5 ports; one with high congestion score
- `project44_exceptions.json` — carrier capacity failures aligned to the scenario
- `project44_slots.json` — alternate carriers with slots, ETAs, rates
- `sap_shipments.json` — ~40 active loads across hubs; 3–5 clearly hit by the chosen disruption
- `constraints.json` — approved carriers for `standard`, `hazmat`, `temp_controlled`, `oversized`

**Canned demo scenario:** e.g. “Hurricane risk on Gulf routes + Port of Houston congestion” → Impact finds 4 shipments (including 1 hazmat) → Options excludes non-approved hazmat carriers → Recommendation shows ranked reroutes → Coordinator approves → mock SAP updates.

## Repo shape (minimal)

```text
Multi-agentic_system_prep/
  data/                 # synthetic fixtures
  mocks/                # thin readers/writers over JSON
  agents/               # orchestrator + specialists
  ui/                   # Streamlit coordinator UI
  schemas/              # shared Pydantic models
  evals/                # metrics
  demo.py               # one-command end-to-end runner
  README.md             # how to run + talk track
```

## End-to-end demo flow

```mermaid
sequenceDiagram
  participant Demo as demo.py
  participant Orch as Orchestrator
  participant Impact as Impact Agent
  participant Options as Options Agent
  participant Rec as Recommendation Agent
  participant Coord as Streamlit UI
  participant Exec as Execution Agent

  Demo->>Orch: Load canned disruption
  Orch->>Impact: Find affected shipments
  Impact-->>Orch: 3 to 5 shipments
  Orch->>Options: Rank feasible reroutes
  Options-->>Orch: Top 3 options each
  Orch->>Rec: Plain-language package
  Rec-->>Coord: Show package
  Coord->>Orch: Approve option 1
  Orch->>Exec: Execute
  Exec-->>Demo: SAP updated + notify + audit
```

## HITL (required, Streamlit-first)

Coordinator UI actions:

- **Approve** a selected option → Execution Agent runs
- **Reject** → case closed, no writes
- No silent auto-write path exists in code

## 2.5-hour build schedule

| Time | Work |
|---|---|
| 0:00–0:25 | Generate synthetic JSON + mock clients |
| 0:25–1:10 | Impact + Options + Orchestrator pipeline |
| 1:10–1:35 | Recommendation package + CLI HITL gate |
| 1:35–1:55 | Execution Agent + audit log + before/after SAP printout |
| 1:55–2:30 | Dry-run demo, fix edge cases, README talk track |

## What the demo still shows well

- Multi-source disruption → affected shipments
- Constraint-aware carrier filtering
- Cost-ranked alternatives
- Plain-language recommendation
- Human approval before any “production” write
- Auditable execution against mock SAP / project44

## Explicitly out of scope for this timed demo

- Real Tomorrow.io / Portcast / project44 / SAP connectivity
- AWS EventBridge, Step Functions, ECS
- Web UI / auth / multi-user queue
- Scaling to 45k shipments
- Parallel multi-disruption load testing
