# CHRONOS Certification

CHRONOS certification is a read-only scoring layer for AI agents. It evaluates
representative `ProposedAction` samples through the existing CHRONOS governance
engine and produces an operator-facing scorecard.

Certification ranks:

- risk
- transparency
- witness integrity
- reversibility
- approval safety

Certification does not execute actions, approve actions, grant production
permission, or bypass approval gates. It is evidence from governance decisions,
not a replacement for governance.

## API

`POST /v1/certification/score`

The request body contains:

- `agent`: an `AgentIdentity`
- `actions`: a list of `ProposedAction` samples

The response contains a structured scorecard and decision summaries.

## CLI

```bash
chronos certification score examples/agent-certification.json
chronos certification report examples/agent-certification.json
```

## Safety Position

Certification remains dry-run and local-first. Every sampled action is evaluated
by CHRONOS and receives a witness record. The report includes
`execution_performed: false`.
