# CHRONOS MESH Public Sanitization Report

Date: `2026-07-01`

Public repo target:

```text
sowltech/chronos-mesh-public
```

Public product name:

```text
CHRONOS MESH Public Builder Edition
```

## Files Included

Included public-safe areas:

- `chronos_mesh/`
- `tests/` excluding internal vault-extraction safety tests
- `config/`
- `.github/workflows/ci.yml`
- `examples/demo/`
- `examples/language/`
- `examples/delete_database.json`
- `scripts/check_chronos_setup.sh`
- `scripts/install_chronos.sh`
- `scripts/run_chronos_api.sh`
- `scripts/demo_chronos.sh`
- `scripts/doctor_chronos.sh`
- `scripts/reset_demo_state.sh`
- `README.md`
- `QUICKSTART_COPY_PASTE.md`
- `QUICKSTART_CONSUMER.md`
- `QUICKSTART_DEVELOPER.md`
- `QUICKSTART_TROUBLESHOOTING.md`
- `docs/CHRONOS_LANGUAGE.md`
- `docs/GOVERNANCE_DSL_REFERENCE.md`
- `docs/POLICY_COMPILER.md`
- `docs/CERTIFICATION.md`
- `docs/AGENT_SCHEMA_REFERENCE.md`
- `docs/DRY_RUN_AGENT_EXAMPLES.md`
- `commercial/CHRONOS_10_MINUTE_DEMO.md`
- `commercial/APPROVED_CLAIMS.md`
- `commercial/BANNED_CLAIMS.md`
- `pyproject.toml`
- `Makefile`
- `Dockerfile`
- `LICENSE`
- `.gitignore`
- `.env.example`
- placeholder `data/witness/.gitkeep`
- placeholder `data/approvals/.gitkeep`

## Files Excluded

Excluded private/internal areas and files:

- raw Obsidian vault files
- private witness logs
- private release witness material
- internal handoff documents
- private full-stack and repo audits
- Obsidian discovery and technical index reports
- Obsidian extraction and witness-sync reports
- template export map
- witness index
- customer/commercial proof reports tied to the internal repo
- clean-clone customer test reports tied to the private repo
- local virtualenv and cache directories
- generated runtime data
- internal vault-extraction safety tests with private marker vocabulary
- files classified or suspected as internal-only, do-not-export, needs-review, sovereign-do-not-copy, or secret-risk

## Risky Claims Removed Or Avoided

The public README and included public docs avoid claims that CHRONOS MESH is:

- a formal compliance certification product
- a legal guarantee
- a production enforcement platform
- a universal AI safety standard
- an autonomous execution firewall
- a signed SBOM artifact release
- real network federation

Where these phrases appear in included material, they are used as explicit banned-claim or not-implemented safety boundaries.

## Secret Scan Result

Public export secret-pattern scan result:

```text
No secret-pattern matches found.
```

Patterns checked included common cloud access key shapes, private key headers, token-like values, credential-label wording, and common LLM secret prefixes.

## Independent Validation

Validation was run inside the public export directory with its own virtual environment:

```text
python -m venv .venv: passed
pip install -e ".[dev]": passed
pytest: 61 passed, 1 warning
ruff check .: passed
mypy chronos_mesh: passed
bandit -r chronos_mesh: no issues
python -m compileall chronos_mesh: passed
bash scripts/check_chronos_setup.sh: PASS=19 WARN=0 FAIL=0
bash scripts/demo_chronos.sh: passed
GET /health: passed
GET /metrics: passed
GET /docs: passed
```

The pytest warning is a third-party FastAPI/Starlette TestClient deprecation warning from the local dependency stack.

## Limitations

- This is a builder edition, not a production enforcement product.
- It is dry-run only.
- It does not include private release evidence from the internal repository.
- It does not include raw Obsidian vault content.
- It does not include private witness logs.
- It does not include customer data or payment routes.
- Dependency installation requires normal package-index access unless dependencies are already cached locally.

## Public-Readiness Conclusion

CHRONOS MESH Public Builder Edition is suitable for public GitHub release as a local-first dry-run AI agent governance framework for builders.

It is sanitized for public distribution and excludes internal doctrine, private vault evidence, private witness data, hidden topology, personal data, payment routes, credentials, and commercial intelligence.
