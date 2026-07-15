# Local Langfuse (Phase 2+)

Self-hosted Langfuse for demo tracing when cloud keys are unavailable.

## Start

```bash
cd docker/langfuse
cp .env.example .env   # first time only
docker compose up -d
# UI: http://localhost:3000
# Login: demo@localhost.local / demopassword123
```

Postgres is published on host port **5433** (avoids clashes with a local Postgres on 5432).

## Point the app at it

In the project root `.env`:

```bash
LANGFUSE_PUBLIC_KEY=pk-lf-9ca0ae9a-3f00-4481-8f73-bd0a0323a415
LANGFUSE_SECRET_KEY=sk-lf-db2e2d22-ac90-4083-9e76-0b40e99fa2cd
LANGFUSE_HOST=http://localhost:3000
```

These must match `LANGFUSE_INIT_PROJECT_*` in `docker/langfuse/.env`. Project `.env` wins over stale `LANGFUSE_*` exports in your shell.

## Stop

```bash
docker compose -f docker/langfuse/docker-compose.yml down
```

## Live demo walkthrough

For the Gulf / Houston presenter path (login → Tracing → agent spans → what to say), see **[docs/demo_langfuse.md](../../docs/demo_langfuse.md)**.
