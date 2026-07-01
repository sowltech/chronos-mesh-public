#!/usr/bin/env bash
set -euo pipefail

HOST="${CHRONOS_HOST:-127.0.0.1}"
PORT="${CHRONOS_PORT:-8787}"
export CHRONOS_MESH_DATA_DIR="${CHRONOS_MESH_DATA_DIR:-/tmp/chronos-api-demo}"

if command -v uvicorn >/dev/null 2>&1; then
  UVICORN_BIN="uvicorn"
elif [ -x "./.venv/bin/uvicorn" ]; then
  UVICORN_BIN="./.venv/bin/uvicorn"
else
  echo "uvicorn command not found. Run ./scripts/install_chronos.sh first." >&2
  exit 1
fi

cat <<EOF
API: http://${HOST}:${PORT}
Docs: http://${HOST}:${PORT}/docs
Health: http://${HOST}:${PORT}/health
Metrics: http://${HOST}:${PORT}/metrics
EOF

"${UVICORN_BIN}" chronos_mesh.main:app --host "${HOST}" --port "${PORT}"
