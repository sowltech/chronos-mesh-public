# CHRONOS MESH Developer Quickstart

## Install

```bash
git clone https://github.com/sowltech/chronos-mesh.git
cd chronos-mesh
./scripts/install_chronos.sh
```

## Validate

```bash
pytest
ruff check .
mypy chronos_mesh
bandit -r chronos_mesh
python -m compileall chronos_mesh
```

## CLI

```bash
source .venv/bin/activate
chronos health
chronos witness verify
chronos agents list
chronos certification score examples/demo/agent_certification_sample.json
chronos language validate examples/demo/chronos_language_demo.chronos
```

## API

```bash
./scripts/run_chronos_api.sh
```

API docs:

```text
http://127.0.0.1:8787/docs
```

## Package Version

Current package version: `0.5.0`.

## Extension Points

- Add dry-run agent adapters under `chronos_mesh/agents/`.
- Add synthetic action samples under `examples/`.
- Add governance DSL examples under `examples/language/` or `examples/demo/`.
- Extend docs and tests before changing behavior.

## Guardrails

Do not add real execution, approval bypass, production enforcement, or raw private vault content.
