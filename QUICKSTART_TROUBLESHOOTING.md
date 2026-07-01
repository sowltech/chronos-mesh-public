# CHRONOS MESH Troubleshooting

## Python Version Too Old

Check:

```bash
python3 --version
```

Fix: install Python 3.11+ and rerun:

```bash
./scripts/install_chronos.sh
```

## Virtual Environment Missing

Fix:

```bash
./scripts/install_chronos.sh
```

## `chronos: command not found`

Fix:

```bash
source .venv/bin/activate
```

Or run scripts from the repo root; they fall back to `./.venv/bin/chronos`.

## Permission Denied On Scripts

Fix:

```bash
chmod +x scripts/*.sh
```

## Port 8787 Already In Use

Run the API on another port:

```bash
CHRONOS_PORT=8788 ./scripts/run_chronos_api.sh
```

## Package Import Failure

Fix:

```bash
./scripts/install_chronos.sh
./scripts/doctor_chronos.sh
```

## Malformed DSL File

Start from:

```text
examples/demo/chronos_language_demo.chronos
```

Required structure:

```text
CONSTITUTION Enterprise

RULE ProtectSecrets
WHEN action.target CONTAINS "secret"
THEN DENY
BECAUSE "Secrets are constitutionally protected"
WITNESS REQUIRED
APPROVAL REQUIRED
```

## Missing Demo File

Fix:

```bash
git status
git checkout -- examples/demo
```

Only run that restore command if you intentionally want to restore tracked demo examples.
