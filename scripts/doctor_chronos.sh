#!/usr/bin/env bash
set -u

FAIL=0

run_check() {
  label="$1"
  shift
  printf "\n== %s ==\n" "${label}"
  if "$@"; then
    printf "PASS %s\n" "${label}"
  else
    printf "FAIL %s\n" "${label}"
    FAIL=1
  fi
}

if [ -x "scripts/check_chronos_setup.sh" ]; then
  run_check "setup check" bash scripts/check_chronos_setup.sh
else
  echo "FAIL setup check: scripts/check_chronos_setup.sh missing"
  FAIL=1
fi

if [ -x ".venv/bin/chronos" ]; then
  CHRONOS_BIN="./.venv/bin/chronos"
elif command -v chronos >/dev/null 2>&1; then
  CHRONOS_BIN="chronos"
else
  CHRONOS_BIN=""
fi

if [ -n "${CHRONOS_BIN}" ]; then
  export CHRONOS_MESH_DATA_DIR="${CHRONOS_MESH_DATA_DIR:-/tmp/chronos-doctor-demo}"
  export CHRONOS_AGENTS_ENABLED="${CHRONOS_AGENTS_ENABLED:-true}"
  run_check "CLI health" "${CHRONOS_BIN}" health
  run_check "witness verify" "${CHRONOS_BIN}" witness verify
else
  echo "FAIL chronos CLI not found. Suggested fix: ./scripts/install_chronos.sh"
  FAIL=1
fi

for file in examples/demo/agent_certification_sample.json examples/demo/chronos_language_demo.chronos; do
  if [ -f "${file}" ]; then
    echo "PASS demo file: ${file}"
  else
    echo "FAIL demo file missing: ${file}"
    FAIL=1
  fi
done

if [ -x ".venv/bin/python" ]; then
  run_check "package version" .venv/bin/python - <<'PY'
from importlib.metadata import distributions
import tomllib

with open("pyproject.toml", "rb") as handle:
    expected = tomllib.load(handle)["project"]["version"]

versions = sorted(
    {
        dist.version
        for dist in distributions()
        if dist.metadata["Name"].lower() == "chronos-mesh"
    }
)
print(f"expected={expected} installed={','.join(versions)}")
raise SystemExit(0 if expected in versions else 1)
PY
else
  echo "WARN package version not checked because .venv/bin/python is missing"
fi

if [ "${FAIL}" -ne 0 ]; then
  cat <<'EOF'

Suggested fixes:
- Run from the repository root.
- Run: ./scripts/install_chronos.sh
- If scripts are not executable, run: chmod +x scripts/*.sh
- If port 8787 is busy, run: CHRONOS_PORT=8788 ./scripts/run_chronos_api.sh
EOF
  exit 1
fi

echo "CHRONOS doctor complete."
