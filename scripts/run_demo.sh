#!/usr/bin/env bash
# One-command demo prep / launch for the Gulf–Houston disruption walkthrough.
# Usage (from repo root):
#   ./scripts/run_demo.sh              # prep checks + print next steps
#   ./scripts/run_demo.sh --ui         # prep, then start Streamlit
#   ./scripts/run_demo.sh --scores     # prep, then print Phase 4 EEDQ scores
#   ./scripts/run_demo.sh --langfuse   # also try to start local Langfuse
#   ./scripts/run_demo.sh --all        # langfuse + prep + UI (foreground)

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

START_UI=0
RUN_SCORES=0
START_LANGFUSE=0
RESET_FIXTURES=1

usage() {
  cat <<'EOF'
Disruption Response Demo — Phase 5 launcher

Usage: ./scripts/run_demo.sh [options]

Options:
  --ui          Start Streamlit coordinator UI after prep
  --scores      Run scripts/eval_phase4.py after prep
  --langfuse    Start/verify local Langfuse (docker/langfuse)
  --no-reset    Skip demo fixture reset
  --check       Alias for --no-reset (health check only)
  --all         Equivalent to --langfuse --ui
  -h, --help    Show this help

First-time setup: make setup   (or see README.md)

Talk track:     docs/demo_talk_track.md
Langfuse guide: docs/demo_langfuse.md
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ui) START_UI=1 ;;
    --scores) RUN_SCORES=1 ;;
    --langfuse) START_LANGFUSE=1 ;;
    --no-reset|--check) RESET_FIXTURES=0 ;;
    --all) START_LANGFUSE=1; START_UI=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1"; usage; exit 1 ;;
  esac
  shift
done

VENV_PYTHON="${ROOT}/.venv/bin/python"
VENV_STREAMLIT="${ROOT}/.venv/bin/streamlit"
if [[ ! -x "$VENV_PYTHON" ]]; then
  echo "[fail] .venv not found. One-time setup:"
  echo "  make setup"
  echo "  # or: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
  exit 1
fi
PYTHON="$VENV_PYTHON"
if [[ -x "$VENV_STREAMLIT" ]]; then
  STREAMLIT="$VENV_STREAMLIT"
else
  STREAMLIT="streamlit"
fi

if ! "$PYTHON" -c "import streamlit, pydantic_settings" 2>/dev/null; then
  echo "[fail] Python dependencies missing in .venv. Run: make setup"
  exit 1
fi
echo "[ok] .venv and core dependencies present"

echo "============================================================"
echo " Disruption Response Demo — Gulf / Houston"
echo "============================================================"
echo " Repo: $ROOT"
echo

# --- Load .env into this shell (for checks only; app still uses config.py) ---
if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  echo "[ok] .env loaded"
else
  echo "[warn] .env missing — run: cp .env.example .env"
fi

# --- Gemini ---
if [[ -z "${GEMINI_API_KEY:-}" ]]; then
  echo "[fail] GEMINI_API_KEY is not set."
  echo "  cp .env.example .env   # then add your key"
  exit 1
fi
echo "[ok] GEMINI_API_KEY is set"

# --- Langfuse ---
LF_HOST="${LANGFUSE_HOST:-http://localhost:3000}"
if [[ -n "${LANGFUSE_PUBLIC_KEY:-}" && -n "${LANGFUSE_SECRET_KEY:-}" ]]; then
  echo "[ok] LANGFUSE_* keys present (host: $LF_HOST)"
else
  echo "[warn] LANGFUSE_* keys missing — tracing falls back to local JSON"
fi

# Warn when app keys disagree with docker/langfuse seeded project keys
LF_DOCKER_ENV="$ROOT/docker/langfuse/.env"
if [[ -f "$LF_DOCKER_ENV" && -n "${LANGFUSE_PUBLIC_KEY:-}" ]]; then
  init_pub=$(grep -E '^LANGFUSE_INIT_PROJECT_PUBLIC_KEY=' "$LF_DOCKER_ENV" 2>/dev/null | cut -d= -f2- | tr -d '"' | tr -d "'" || true)
  init_sec=$(grep -E '^LANGFUSE_INIT_PROJECT_SECRET_KEY=' "$LF_DOCKER_ENV" 2>/dev/null | cut -d= -f2- | tr -d '"' | tr -d "'" || true)
  if [[ -n "$init_pub" && "$init_pub" != "${LANGFUSE_PUBLIC_KEY}" ]]; then
    echo "[warn] LANGFUSE_PUBLIC_KEY in .env does not match docker/langfuse/.env — traces may be empty"
  elif [[ -n "$init_sec" && "$init_sec" != "${LANGFUSE_SECRET_KEY:-}" ]]; then
    echo "[warn] LANGFUSE_SECRET_KEY in .env does not match docker/langfuse/.env — traces may be empty"
  elif [[ -n "$init_pub" ]]; then
    echo "[ok] Langfuse keys match docker/langfuse/.env"
  fi
fi

if [[ "$START_LANGFUSE" -eq 1 ]]; then
  echo
  echo "Starting local Langfuse…"
  if ! command -v docker >/dev/null 2>&1; then
    echo "[warn] docker not found — skip Langfuse start"
  else
    LF_DIR="$ROOT/docker/langfuse"
    if [[ ! -f "$LF_DIR/.env" && -f "$LF_DIR/.env.example" ]]; then
      cp "$LF_DIR/.env.example" "$LF_DIR/.env"
      echo "[ok] created docker/langfuse/.env from example"
    fi
    (cd "$LF_DIR" && docker compose up -d)
    echo "Waiting for Langfuse health…"
    for i in $(seq 1 30); do
      code=$(curl -s -o /dev/null -w '%{http_code}' "$LF_HOST/api/public/health" 2>/dev/null || echo 000)
      if [[ "$code" == "200" ]]; then
        echo "[ok] Langfuse healthy at $LF_HOST"
        break
      fi
      sleep 2
      if [[ "$i" -eq 30 ]]; then
        echo "[warn] Langfuse health not ready yet — open $LF_HOST later"
      fi
    done
  fi
fi

# Quick health probe even without --langfuse
if curl -s -o /dev/null -w '' "$LF_HOST/api/public/health" 2>/dev/null; then
  code=$(curl -s -o /dev/null -w '%{http_code}' "$LF_HOST/api/public/health" || echo 000)
  if [[ "$code" == "200" ]]; then
    echo "[ok] Langfuse reachable at $LF_HOST"
  else
    echo "[info] Langfuse not up ($LF_HOST). Start with: ./scripts/run_demo.sh --langfuse"
  fi
else
  echo "[info] Langfuse not up ($LF_HOST). Start with: ./scripts/run_demo.sh --langfuse"
fi

# --- Fixtures ---
if [[ "$RESET_FIXTURES" -eq 1 ]]; then
  echo
  echo "Resetting demo fixtures…"
  "$PYTHON" - <<'PY'
from mocks.demo_reset import ensure_baseline, reset_demo_fixtures
ensure_baseline()
r = reset_demo_fixtures()
print(f"[ok] restored {r['shipments_restored']} shipments; notifications cleared")
PY
fi

# --- Chroma hint ---
if [[ ! -d "$ROOT/.chroma" ]]; then
  echo "[warn] .chroma missing — Impact retrieval may be weaker. Run: make index"
else
  echo "[ok] .chroma present"
fi

echo
echo "------------------------------------------------------------"
echo " Next steps for the live walkthrough"
echo "------------------------------------------------------------"
echo " 1. Coordinator UI:  streamlit run ui/app.py"
echo "    → http://localhost:8501"
echo " 2. Talk track:       docs/demo_talk_track.md"
echo " 3. Langfuse guide:   docs/demo_langfuse.md  ($LF_HOST)"
echo " 4. Quality scores:   python scripts/eval_phase4.py"
echo "    or:               ./scripts/run_demo.sh --scores"
echo "------------------------------------------------------------"
echo " Make shortcuts:  make demo | make ui | make scores | make langfuse"
echo

if [[ "$RUN_SCORES" -eq 1 ]]; then
  echo "Running Phase 4 eval (scores)…"
  "$PYTHON" "$ROOT/scripts/eval_phase4.py"
fi

if [[ "$START_UI" -eq 1 ]]; then
  echo "Starting Streamlit coordinator UI…"
  echo "Open http://localhost:8501  (Ctrl+C to stop)"
  exec "$STREAMLIT" run ui/app.py --server.headless true --browser.gatherUsageStats false
fi

echo "Prep complete. Start the UI when ready:"
echo "  ./scripts/run_demo.sh --ui"
echo "  # or: make ui"
