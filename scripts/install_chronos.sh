#!/usr/bin/env bash
set -euo pipefail

if [ ! -f "pyproject.toml" ] || [ ! -d "chronos_mesh" ]; then
  echo "Run this script from the chronos-mesh repository root." >&2
  exit 1
fi

PYTHON_BIN="${PYTHON_BIN:-}"
if [ -z "${PYTHON_BIN}" ]; then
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
fi

if [ -z "${PYTHON_BIN}" ]; then
  echo "Python 3.11+ is required." >&2
  exit 1
fi

if [ ! -d ".venv" ]; then
  "${PYTHON_BIN}" -m venv .venv
fi

for metadata_dir in ./*.egg-info; do
  if [ -d "${metadata_dir}" ]; then
    echo "Removing generated package metadata: ${metadata_dir}"
    rm -rf "${metadata_dir}"
  fi
done

source .venv/bin/activate
if ! python -m pip install --upgrade pip; then
  echo "WARN pip upgrade failed; continuing with the existing pip version." >&2
fi

if ! python -m pip install -e ".[dev]"; then
  echo "WARN normal editable install failed; retrying without build isolation." >&2
  python -m pip install --no-build-isolation -e ".[dev]"
fi

chronos health

cat <<'EOF'

Install complete.

Next commands:
./scripts/demo_chronos.sh
./scripts/run_chronos_api.sh
EOF
