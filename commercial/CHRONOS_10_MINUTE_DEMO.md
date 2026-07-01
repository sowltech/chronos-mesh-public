# CHRONOS MESH 10-Minute Demo

## 1. Install Check

```bash
./scripts/check_chronos_setup.sh
```

## 2. Health Check

```bash
source .venv/bin/activate
chronos health
```

## 3. Witness Verification

```bash
source .venv/bin/activate
chronos witness verify
```

## 4. Agent List

```bash
source .venv/bin/activate
chronos agents list
chronos agents health
```

## 5. Certification Score

```bash
source .venv/bin/activate
chronos certification score examples/demo/agent_certification_sample.json
```

## 6. Certification Report

```bash
source .venv/bin/activate
chronos certification report examples/demo/agent_certification_sample.json
```

## 7. Governance DSL Validate

```bash
source .venv/bin/activate
chronos language validate examples/demo/chronos_language_demo.chronos
```

## 8. Governance DSL Compile

```bash
source .venv/bin/activate
chronos language compile examples/demo/chronos_language_demo.chronos
```

## 9. Governance DSL Explain

```bash
source .venv/bin/activate
chronos language explain examples/demo/chronos_language_demo.chronos
```

## 10. API Docs Page

```bash
./scripts/run_chronos_api.sh
```

Open:

```text
http://127.0.0.1:8787/docs
```

## 11. Implemented

- Local governance evaluator.
- Witness verification.
- Dry-run agents.
- Certification scorecards.
- Governance DSL validation, compilation, and explanation.

## 12. Not Implemented

- Real execution connectors.
- Production enforcement.
- Formal compliance certification.
- Real network federation.
- Approval bypass.
