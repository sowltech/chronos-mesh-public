#!/usr/bin/env bash
set -euo pipefail

export CHRONOS_MESH_DATA_DIR="${CHRONOS_MESH_DATA_DIR:-/tmp/chronos-commercial-demo}"
export CHRONOS_AGENTS_ENABLED="${CHRONOS_AGENTS_ENABLED:-true}"

if command -v chronos >/dev/null 2>&1; then
  CHRONOS_BIN="chronos"
elif [ -x "./.venv/bin/chronos" ]; then
  CHRONOS_BIN="./.venv/bin/chronos"
else
  echo "chronos command not found. Activate the project virtualenv or install the package first." >&2
  exit 1
fi

"${CHRONOS_BIN}" health
"${CHRONOS_BIN}" witness verify
"${CHRONOS_BIN}" agents list
"${CHRONOS_BIN}" agents health
"${CHRONOS_BIN}" certification score examples/demo/agent_certification_sample.json
"${CHRONOS_BIN}" certification report examples/demo/agent_certification_sample.json
"${CHRONOS_BIN}" language validate examples/demo/chronos_language_demo.chronos
"${CHRONOS_BIN}" language compile examples/demo/chronos_language_demo.chronos
"${CHRONOS_BIN}" language explain examples/demo/chronos_language_demo.chronos

echo "CHRONOS demo complete. No real actions were executed."
