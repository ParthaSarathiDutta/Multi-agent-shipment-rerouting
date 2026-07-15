# Langfuse walkthrough (live demo)

Use this during the Gulf / Houston disruption demo to show **what the agents did behind the coordinator screen**.

## Before you open it

1. Start local Langfuse (once):

```bash
./scripts/run_demo.sh --langfuse
# or: make langfuse
```

2. Confirm the app points at local Langfuse in project `.env`:

```bash
LANGFUSE_HOST=http://localhost:3000
# keys must match docker/langfuse/.env init keys — see docker/langfuse/README.md
```

3. Run at least one analysis from the coordinator UI (**Prepare recommendation**) or CLI (`python demo.py` / smoke) so traces exist.

## Login

- URL: [http://localhost:3000](http://localhost:3000)
- Email: `demo@localhost.local`
- Password: `demopassword123`
- Project: **disruption-response** (seeded on first boot)

Do **not** use cloud.langfuse.com for this demo — that project will not see local traces.

## What to click (2–3 minutes)

1. Open **Tracing** (sometimes labeled Observability → Tracing).
2. Sort by newest; open the latest trace from a recommend or approve run.
3. Expand nested observations. Typical names:
   - `orchestrator_recommend` / `orchestrator_execute`
   - `impact_agent`
   - `options_agent`
   - `recommendation_agent` (generation)
   - `execution_agent`
4. Point out: case metadata, timing, and that Recommendation is the plain-language step the coordinator sees.

## What to say (client language)

> “While you reviewed the package, each specialist step was recorded — who was affected, which reroutes were safe, what was written after approval. This is how we show the work behind the recommendation without putting that complexity on the coordinator.”

## Coordinator UI link

In Streamlit, open the sidebar → **Technical details (optional)** → **Open technical run log**. That should open the same Langfuse host as `LANGFUSE_HOST`.

## If traces are empty

- Confirm you are on **localhost:3000**, not cloud.
- Confirm keys in root `.env` match `LANGFUSE_INIT_PROJECT_*` in `docker/langfuse/.env`.
- Re-run **Prepare recommendation** after Langfuse is healthy.
- Check shell exports are not overriding `.env` (project `.env` is preferred by `config.py`).
- Setup details: [docker/langfuse/README.md](../docker/langfuse/README.md)
