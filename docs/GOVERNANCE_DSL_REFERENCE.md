# Governance DSL Reference

## Grammar

```text
CONSTITUTION <Name>

RULE <RuleName>
WHEN <field> <operator> "<value>"
THEN <decision>
BECAUSE "<reason>"
WITNESS <mode>
APPROVAL <mode>
```

## Fields

Fields are symbolic action paths such as:

```text
action.target
action.type
action.intent
action.payload.destination
```

The compiler preserves fields as metadata. It does not execute field lookups in
the current v0.5 layer.

## Operators

Supported operators:

```text
CONTAINS
EQUALS
MATCHES
```

## Decisions

Supported decisions:

```text
ALLOW
DENY
REQUIRE_APPROVAL
MODIFY
```

## Modes

Supported witness and approval modes:

```text
REQUIRED
OPTIONAL
```

## Required Blocks

Every rule must include:

- `WHEN`
- `THEN`
- `BECAUSE`
- `WITNESS`
- `APPROVAL`

Missing blocks fail validation.
