"""
SAIKB rule loader — reads YAML rule files from knowledge/<domain>/rules/.

Applies v1.0 migration for legacy fields and rejects unsupported schema_version.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.knowledge.exceptions import RuleLoadError
from app.knowledge.migration import migrate_rule_to_v1
from app.knowledge.schema import SUPPORTED_SCHEMA_VERSIONS
from app.schemas.knowledge.rule import RuleDocument


def _assert_supported_schema_version(data: dict[str, Any], path: Path) -> None:
    """Reject explicitly unsupported schema versions before migration defaults."""
    version = data.get("schema_version")
    if version is not None and version not in SUPPORTED_SCHEMA_VERSIONS:
        raise RuleLoadError(
            f"Unsupported schema_version {version!r} in {path}; "
            f"supported: {sorted(SUPPORTED_SCHEMA_VERSIONS)}"
        )


def load_rule_file(path: Path) -> RuleDocument:
    """
    Load and parse a single rule YAML file into a RuleDocument.

    Legacy rules without v1.0 fields are migrated in-memory automatically.
    Raises RuleLoadError on I/O, YAML, unsupported schema, or validation failure.
    """
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RuleLoadError(f"Cannot read rule file {path}: {exc}") from exc

    try:
        data = yaml.safe_load(raw_text)
    except yaml.YAMLError as exc:
        raise RuleLoadError(f"Invalid YAML in {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise RuleLoadError(f"Rule file must contain a mapping: {path}")

    _assert_supported_schema_version(data, path)
    migrated = migrate_rule_to_v1(data)

    try:
        return RuleDocument.model_validate(migrated)
    except ValidationError as exc:
        raise RuleLoadError(f"Schema validation failed for {path}: {exc}") from exc


def discover_rule_files(rules_dir: Path) -> list[Path]:
    """Return sorted rule YAML paths, excluding templates."""
    if not rules_dir.is_dir():
        return []
    return sorted(
        path
        for path in rules_dir.glob("*.yaml")
        if path.is_file() and not path.name.startswith(".")
    )


def load_rules_from_directory(rules_dir: Path) -> list[RuleDocument]:
    """Load all rules from a single knowledge/<domain>/rules/ directory."""
    rules: list[RuleDocument] = []
    errors: list[str] = []

    for path in discover_rule_files(rules_dir):
        try:
            rules.append(load_rule_file(path))
        except RuleLoadError as exc:
            errors.append(str(exc))

    if errors:
        raise RuleLoadError("; ".join(errors))

    return rules


def load_domain_rules(knowledge_base: Path, domain: str) -> list[RuleDocument]:
    """Load all rules for one knowledge domain (e.g. google)."""
    rules_dir = knowledge_base / domain / "rules"
    return load_rules_from_directory(rules_dir)


def load_all_rules(knowledge_base: Path, domains: tuple[str, ...]) -> list[RuleDocument]:
    """Load rules across all configured knowledge domains."""
    all_rules: list[RuleDocument] = []
    for domain in domains:
        all_rules.extend(load_domain_rules(knowledge_base, domain))
    return all_rules
