from __future__ import annotations

PROTECT_SECRETS = """\
CONSTITUTION Enterprise

RULE ProtectSecrets
WHEN action.target CONTAINS "secret"
THEN DENY
BECAUSE "Secrets are constitutionally protected"
WITNESS REQUIRED
APPROVAL REQUIRED
"""
