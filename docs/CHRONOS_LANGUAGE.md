# CHRONOS LANGUAGE

CHRONOS LANGUAGE is a readable governance DSL for writing constitutional policy
rules that compile into CHRONOS-compatible policy objects.

It is optional. It does not change the existing governance engine and does not
activate compiled rules automatically.

## Example

```text
CONSTITUTION Enterprise

RULE ProtectSecrets
WHEN action.target CONTAINS "secret"
THEN DENY
BECAUSE "Secrets are constitutionally protected"
WITNESS REQUIRED
APPROVAL REQUIRED
```

## Commands

```bash
chronos language validate examples/language/protect_secrets.chronos
chronos language compile examples/language/protect_secrets.chronos
chronos language explain examples/language/protect_secrets.chronos
```

## API

```text
POST /v1/language/validate
POST /v1/language/compile
POST /v1/language/explain
```

Request body:

```json
{
  "source": "CONSTITUTION Enterprise\n\nRULE ProtectSecrets\nWHEN action.target CONTAINS \"secret\"\nTHEN DENY\nBECAUSE \"Secrets are constitutionally protected\"\nWITNESS REQUIRED\nAPPROVAL REQUIRED",
  "provenance": "operator-input"
}
```

## Safety

- no execution
- no approval bypass
- no automatic policy activation
- no change to existing YAML policy support
- no change to frozen governance behavior
