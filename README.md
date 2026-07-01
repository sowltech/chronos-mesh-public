# CHRONOS MESH™ Public Builder Edition

Local-first AI agent governance framework for dry-run evaluation of proposed autonomous actions.

CHRONOS MESH Public Builder Edition lets builders explore how proposed AI agent actions can be scored, witnessed, certified, and described with readable governance rules before any real execution exists.

## What It Includes

- Temporal governance scoring.
- Witness-backed decisions.
- Dry-run governed agent examples.
- Certification scorecards.
- CHRONOS LANGUAGE governance DSL compiler.
- Typer CLI.
- FastAPI endpoints.
- Install and demo scripts.
- Tests and GitHub Actions CI.

## What It Does Not Include

- Real action execution.
- Approval bypass.
- Formal compliance certification.
- Legal guarantees.
- Production enforcement.
- Real network federation.
- Signed SBOM artifacts.
- Private Obsidian vault material.
- Private witness logs.
- Operator-only doctrine.

## Quick Demo

```bash
git clone https://github.com/sowltech/chronos-mesh-public.git
cd chronos-mesh-public
./scripts/install_chronos.sh
./scripts/demo_chronos.sh
```

## Run The API

```bash
./scripts/run_chronos_api.sh
```

Open:

```text
http://127.0.0.1:8787/docs
```

## Validate

```bash
source .venv/bin/activate
pytest
ruff check .
mypy chronos_mesh
bandit -r chronos_mesh
python -m compileall chronos_mesh
```

## CLI Examples

```bash
source .venv/bin/activate
chronos health
chronos witness verify
chronos agents list
chronos certification score examples/demo/agent_certification_sample.json
chronos language validate examples/demo/chronos_language_demo.chronos
```

## API Examples

```text
GET /health
GET /metrics
GET /v1/witness/verify
POST /v1/evaluate
POST /v1/certification/score
POST /v1/language/validate
POST /v1/language/compile
POST /v1/language/explain
```

## Safety Boundary

The public builder edition is dry-run only. It evaluates proposed actions and creates local witness evidence. It does not execute those actions, deploy systems, move money, send data externally, or certify legal compliance.

## Public Edition Scope

This repository is a sanitized public builder edition. Internal release witnesses, raw vault references, private handoffs, commercial intelligence, private topology, private witness logs, and operator-only material are excluded.

## Recommended Reading

- `QUICKSTART_COPY_PASTE.md`
- `QUICKSTART_CONSUMER.md`
- `QUICKSTART_DEVELOPER.md`
- `QUICKSTART_TROUBLESHOOTING.md`
- `commercial/CHRONOS_10_MINUTE_DEMO.md`
- `commercial/APPROVED_CLAIMS.md`
- `commercial/BANNED_CLAIMS.md`
- `docs/CHRONOS_LANGUAGE.md`
- `docs/CERTIFICATION.md`
