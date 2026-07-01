#!/usr/bin/env bash
set -euo pipefail

DEMO_DIR="${CHRONOS_MESH_DATA_DIR:-/tmp/chronos-commercial-demo}"
API_DEMO_DIR="/tmp/chronos-api-demo"

case "${DEMO_DIR}" in
  /tmp/chronos-*|/private/tmp/chronos-*) ;;
  *)
    echo "Refusing to reset non-demo path: ${DEMO_DIR}" >&2
    exit 1
    ;;
esac

for path in "${DEMO_DIR}" "${API_DEMO_DIR}"; do
  if [ -e "${path}" ]; then
    rm -rf "${path}"
    echo "Removed demo state: ${path}"
  else
    echo "No demo state found: ${path}"
  fi
done

echo "Demo reset complete. Source files and reports were not touched."
