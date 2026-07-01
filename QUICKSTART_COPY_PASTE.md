# CHRONOS MESH Copy-Paste Quickstart

## Shortest Setup

```bash
git clone https://github.com/sowltech/chronos-mesh.git
cd chronos-mesh
./scripts/install_chronos.sh
./scripts/demo_chronos.sh
```

## Start The API

```bash
./scripts/run_chronos_api.sh
```

Open:

```text
http://127.0.0.1:8787/docs
```

## Expected Output

Setup should end with:

```text
Install complete.

Next commands:
./scripts/demo_chronos.sh
./scripts/run_chronos_api.sh
```

The demo should show:

```text
status: ok
witness valid: true
agents listed
certification report generated
language validation valid
language compile output
language explain safety flags
CHRONOS demo complete. No real actions were executed.
```

## Safety

The demo uses synthetic dry-run examples. It does not execute real actions, contact external services, or bypass approvals.
