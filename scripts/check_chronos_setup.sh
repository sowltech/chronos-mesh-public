#!/usr/bin/env bash
set -u

PASS_COUNT=0
WARN_COUNT=0
FAIL_COUNT=0

pass() {
  PASS_COUNT=$((PASS_COUNT + 1))
  printf "PASS %s\n" "$1"
}

warn() {
  WARN_COUNT=$((WARN_COUNT + 1))
  printf "WARN %s\n" "$1"
}

fail() {
  FAIL_COUNT=$((FAIL_COUNT + 1))
  printf "FAIL %s\n" "$1"
}

if [ -f "pyproject.toml" ] && [ -d "chronos_mesh" ]; then
  pass "repo root detected"
else
  fail "run this script from the chronos-mesh repository root"
fi

if command -v git >/dev/null 2>&1; then
  pass "git installed: $(git --version)"
else
  fail "git is not installed"
fi

PYTHON_BIN=""
for candidate in python3.11 python3 python; do
  if command -v "${candidate}" >/dev/null 2>&1; then
    if "${candidate}" - <<'PY' >/dev/null 2>&1
import sys
raise SystemExit(0 if sys.version_info >= (3, 11) else 1)
PY
    then
      PYTHON_BIN="${candidate}"
      break
    fi
  fi
done

if [ -n "${PYTHON_BIN}" ]; then
  pass "Python 3.11+ available: $(${PYTHON_BIN} --version)"
else
  fail "Python 3.11+ is required"
fi

if [ -n "${PYTHON_BIN}" ] && "${PYTHON_BIN}" -m pip --version >/dev/null 2>&1; then
  pass "pip available"
else
  warn "pip not detected for the selected Python"
fi

if [ -d ".venv" ]; then
  pass ".venv exists"
else
  warn ".venv missing; run ./scripts/install_chronos.sh"
fi

if command -v chronos >/dev/null 2>&1; then
  pass "chronos command found on PATH"
elif [ -x ".venv/bin/chronos" ]; then
  pass "chronos command found at .venv/bin/chronos"
else
  warn "chronos CLI not installed yet"
fi

if [ -x ".venv/bin/python" ] && .venv/bin/python - <<'PY' >/dev/null 2>&1
import chronos_mesh
print(chronos_mesh.__name__)
PY
then
  pass "chronos_mesh import works in .venv"
else
  warn "chronos_mesh import not verified; install may be needed"
fi

for file in \
  examples/demo/safe_action.json \
  examples/demo/risky_delete_database.json \
  examples/demo/external_customer_data_send.json \
  examples/demo/production_deploy.json \
  examples/demo/agent_certification_sample.json \
  examples/demo/chronos_language_demo.chronos; do
  if [ -f "${file}" ]; then
    pass "demo file exists: ${file}"
  else
    fail "missing demo file: ${file}"
  fi
done

for script in scripts/check_chronos_setup.sh scripts/install_chronos.sh scripts/run_chronos_api.sh scripts/demo_chronos.sh scripts/reset_demo_state.sh scripts/doctor_chronos.sh; do
  if [ -x "${script}" ]; then
    pass "script executable: ${script}"
  elif [ -f "${script}" ]; then
    warn "script exists but is not executable: ${script}"
  else
    fail "missing script: ${script}"
  fi
done

printf "\nSummary: PASS=%s WARN=%s FAIL=%s\n" "${PASS_COUNT}" "${WARN_COUNT}" "${FAIL_COUNT}"

if [ "${FAIL_COUNT}" -gt 0 ]; then
  exit 1
fi
