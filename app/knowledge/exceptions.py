"""SAIKB rule ingestion errors."""

from __future__ import annotations


class KnowledgeError(Exception):
    """Base error for knowledge layer operations."""


class RuleLoadError(KnowledgeError):
    """YAML could not be read or parsed."""


class RuleValidationError(KnowledgeError):
    """Rule document failed schema or taxonomy validation."""

    def __init__(self, rule_id: str | None, errors: list[str]) -> None:
        self.rule_id = rule_id
        self.errors = errors
        message = f"Rule {rule_id or '<unknown>'} validation failed: " + "; ".join(errors)
        super().__init__(message)
