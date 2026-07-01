from __future__ import annotations


class ChronosLanguageError(ValueError):
    """Base error for CHRONOS Language parsing and validation."""


class ChronosParseError(ChronosLanguageError):
    """Raised when DSL text cannot be parsed."""


class ChronosValidationError(ChronosLanguageError):
    """Raised when parsed DSL fails semantic validation."""
