# Policy Compiler

The CHRONOS LANGUAGE compiler converts DSL source into the existing
`CompiledPolicy` structure used by the policy layer.

Compiler output includes:

- `version`
- `effective_date`
- `checksum`
- `signature`
- `provenance`
- `genes`

Each compiled gene includes:

- `id`
- `name`
- `rule`
- `severity`
- `dsl` metadata

## Compatibility

Existing YAML policies continue to work through `compile_policy()`.

DSL policies compile through:

```python
compile_dsl_policy(source)
compile_dsl_policy_file(path)
```

The compiler does not replace the YAML loader and does not activate policies at
runtime.

## Validation

The validator rejects rules that are missing:

- condition
- decision
- reason
- witness mode
- approval mode

## Safety

Compiling a policy does not:

- execute actions
- approve actions
- bypass approval gates
- mutate active policy state
- alter the frozen evaluator
