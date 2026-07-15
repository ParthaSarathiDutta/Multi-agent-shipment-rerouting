# Tech Stack

Stack required to execute this project (timed demo with synthetic data; no live vendor APIs).

## Language and app runtime

| Layer | Choice | Role |
|---|---|---|
| Language | Python 3.11+ | Agents, mocks, evaluation, data generation |
| Validation / guardrails | **Pydantic** | Structured I/O schemas, policy checks, reject malformed agent outputs |
| Orchestration | Lightweight Python orchestrator (agent modules) | Sequential multi-agent pipeline with HITL gate |
| UI | **Streamlit** (locked for Phase 0) | Coordinator review, approve/reject, before/after shipment view — **UI is as important as the backend** |

## Models (Gemini)

| Role | Model | Used for |
|---|---|---|
| Primary LLM | **Gemini 3.5 Flash-Lite** (runtime alias: `gemini-flash-latest` if the literal model id is unavailable) | Agent reasoning, recommendation language, orchestration helpers |
| Judge / review model | **Gemini 3.1 Pro** | LLM-as-judge evaluations, recommendation quality review |
| Synthetic data generator | **Gemini 3.1 Flash-Lite** | Generate weather / port / project44 / SAP / constraint fixtures |
| Embeddings | **Gemini Embedding 2** | Embed documents/signals when retrieval is needed |

## Data and retrieval

| Component | Choice | Role |
|---|---|---|
| System fixtures | Local JSON under `data/` | Mock Tomorrow.io, Portcast, project44, SAP TM, constraints |
| Vector database | **ChromaDB** | Store embeddings for disruption/shipment/context retrieval |
| Embedding model | **Gemini Embedding 2** | Populate and query ChromaDB |

## Observability

| Component | Choice | Role |
|---|---|---|
| Tracing / monitoring / logging | **Langfuse** | Trace each agent call, latencies, token usage, errors, evaluation scores |

## Guardrails and safety

| Component | Choice | Role |
|---|---|---|
| Schema + policy guardrails | **Pydantic** models | Validate disruption events, shipment sets, options, recommendation packages, approval payloads |
| Write policy | Explicit approval record required | Execution Agent cannot write mock SAP / project44 without a validated approval |

## Evaluation tooling

| Component | Choice | Role |
|---|---|---|
| Offline metrics | Python eval scripts + labeled synthetic ground truth | Impact F1, constraint compliance, ranking metrics, execution exactness |
| LLM judge | **Gemini 3.1 Pro** | Faithfulness, clarity, end-to-end decision quality rubrics |
| Metric logging | **Langfuse** scores / traces | Attach per-agent and system metrics to runs |

## External systems (mocked only)

| System | Demo representation |
|---|---|
| Tomorrow.io FleetIQ | `weather_signals.json` + mock client |
| Portcast | `port_congestion.json` + mock client |
| project44 | exceptions/slots/notifications JSON + mock client |
| SAP TM | `sap_shipments.json` read/write mock |
| Approved-carrier DB | `constraints.json` |

## Suggested project dependencies (indicative)

- `google-genai` (or current Gemini SDK) for Flash-Lite / Pro / Embedding 2
- `chromadb`
- `langfuse`
- `pydantic`
- UI framework (e.g. `streamlit`)
- `python-dotenv` for API keys

## Environment expectations

- Gemini API key available for LLM, judge, synthetic generation, and embeddings
- Langfuse host + keys for local/cloud tracing
- No AWS account or real freight-vendor credentials required for the demo
