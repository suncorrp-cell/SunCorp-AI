"""
SAIKB rule validator — schema v1.0, taxonomy, and dependency checks.
"""

from __future__ import annotations

import re
from pathlib import Path

from app.knowledge.exceptions import RuleValidationError
from app.knowledge.schema import SEVERITY_LEVELS, SUPPORTED_SCHEMA_VERSIONS
from app.knowledge.taxonomy import TaxonomyIndex
from app.schemas.knowledge.rule import RuleDocument

RULE_FILENAME_PATTERN = re.compile(r"^[A-Z]+-\d{3}\.yaml$")


def validate_rule(
    rule: RuleDocument,
    taxonomy: TaxonomyIndex,
    *,
    source_path: Path | None = None,
    expected_domain: str | None = None,
    known_rule_ids: frozenset[str] | None = None,
) -> None:
    """
    Validate a rule against schema v1.0, taxonomy, and file conventions.

    Raises RuleValidationError when any check fails.
    """
    errors: list[str] = []

    if rule.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        errors.append(f"Unsupported schema_version: {rule.schema_version!r}")

    if rule.severity not in SEVERITY_LEVELS:
        errors.append(f"Invalid severity: {rule.severity!r}")

    if rule.rule_id in rule.depends_on:
        errors.append("depends_on must not include the rule itself")

    if known_rule_ids is not None:
        for dep_id in rule.depends_on:
            if dep_id not in known_rule_ids:
                errors.append(f"depends_on references unknown rule: {dep_id!r}")

    if not rule.output.pass_message.strip():
        errors.append("output.pass_message must not be empty")

    if not rule.output.fail_message.strip():
        errors.append("output.fail_message must not be empty")

    if not rule.output.recommendation.strip():
        errors.append("output.recommendation must not be empty")

    if rule.category not in taxonomy.categories:
        errors.append(f"Unknown category: {rule.category!r}")

    if rule.priority not in taxonomy.priorities:
        errors.append(f"Unknown priority: {rule.priority!r}")

    if rule.confidence not in taxonomy.confidence_levels:
        errors.append(f"Unknown confidence: {rule.confidence!r}")

    if rule.status not in taxonomy.rule_statuses:
        errors.append(f"Unknown status: {rule.status!r}")

    if rule.rule_type not in taxonomy.rule_types:
        errors.append(f"Unknown rule_type: {rule.rule_type!r}")

    for engine_id in rule.engines:
        if engine_id not in taxonomy.engines:
            errors.append(f"Unknown engine: {engine_id!r}")

    if expected_domain and rule.metadata.domain != expected_domain:
        errors.append(
            f"metadata.domain {rule.metadata.domain!r} != folder domain {expected_domain!r}"
        )

    if expected_domain == "google" and rule.google_reference is None:
        errors.append("google_reference is required for google domain rules")

    if source_path is not None:
        if not RULE_FILENAME_PATTERN.match(source_path.name):
            errors.append(f"Invalid rule filename: {source_path.name}")
        expected_stem = f"{rule.rule_id}.yaml"
        if source_path.name != expected_stem:
            errors.append(
                f"Filename {source_path.name!r} does not match rule_id {rule.rule_id!r}"
            )

    if not rule.history:
        errors.append("history must contain at least one entry")

    if errors:
        raise RuleValidationError(rule.rule_id, errors)


def validate_rules(
    rules: list[RuleDocument],
    taxonomy: TaxonomyIndex,
    *,
    paths: dict[str, Path] | None = None,
) -> None:
    """Validate a batch of rules including cross-rule dependencies."""
    seen_ids: set[str] = set()
    seen_uuids: set[str] = set()
    known_rule_ids = frozenset(rule.rule_id for rule in rules)

    for rule in rules:
        path = paths.get(rule.rule_id) if paths else None
        domain = rule.metadata.domain
        validate_rule(
            rule,
            taxonomy,
            source_path=path,
            expected_domain=domain,
            known_rule_ids=known_rule_ids,
        )

        if rule.rule_id in seen_ids:
            raise RuleValidationError(rule.rule_id, [f"Duplicate rule_id: {rule.rule_id}"])
        if str(rule.uuid) in seen_uuids:
            raise RuleValidationError(rule.rule_id, [f"Duplicate uuid: {rule.uuid}"])

        seen_ids.add(rule.rule_id)
        seen_uuids.add(str(rule.uuid))

    _validate_dependency_cycles(rules)


def _validate_dependency_cycles(rules: list[RuleDocument]) -> None:
    """Detect circular depends_on chains."""
    graph = {rule.rule_id: set(rule.depends_on) for rule in rules}

    for rule_id in graph:
        visited: set[str] = set()
        stack = list(graph[rule_id])
        while stack:
            current = stack.pop()
            if current == rule_id:
                raise RuleValidationError(
                    rule_id,
                    [f"Circular dependency detected involving {rule_id!r}"],
                )
            if current in visited:
                continue
            visited.add(current)
            stack.extend(graph.get(current, set()))
