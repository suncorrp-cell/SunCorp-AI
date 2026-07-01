"""
SAIKB rule registry — indexed in-memory catalog of validated rules (schema v1.0).
"""

from __future__ import annotations

from pathlib import Path

from app.core.constants import KNOWLEDGE_DOMAINS
from app.knowledge.exceptions import KnowledgeError
from app.knowledge.loader import discover_rule_files, load_rule_file
from app.knowledge.schema import CURRENT_SCHEMA_VERSION, SUPPORTED_SCHEMA_VERSIONS
from app.knowledge.taxonomy import TaxonomyIndex, load_taxonomy
from app.knowledge.validator import validate_rule, validate_rules
from app.schemas.knowledge.rule import RuleDocument


class RuleRegistry:
    """Indexed catalog of validated SAIKB rules."""

    def __init__(self, rules: list[RuleDocument]) -> None:
        self._rules: dict[str, RuleDocument] = {rule.rule_id: rule for rule in rules}

    @staticmethod
    def supported_schema_version() -> str:
        """Return the frozen canonical rule schema version."""
        return CURRENT_SCHEMA_VERSION

    @staticmethod
    def supported_schema_versions() -> frozenset[str]:
        """Return all schema versions accepted by the loader."""
        return SUPPORTED_SCHEMA_VERSIONS

    @property
    def rule_ids(self) -> tuple[str, ...]:
        """All registered rule IDs sorted."""
        return tuple(sorted(self._rules))

    def get(self, rule_id: str) -> RuleDocument:
        """Return a rule by ID or raise KeyError."""
        return self._rules[rule_id]

    def try_get(self, rule_id: str) -> RuleDocument | None:
        """Return a rule by ID or None."""
        return self._rules.get(rule_id)

    def all(self) -> list[RuleDocument]:
        """Return all rules sorted by rule_id."""
        return [self._rules[rule_id] for rule_id in self.rule_ids]

    def rule_dependencies(self, rule_id: str) -> tuple[str, ...]:
        """Return declared depends_on rule IDs for a rule (no execution logic)."""
        rule = self.get(rule_id)
        return tuple(rule.depends_on)

    def rules_by_severity(self, severity: str) -> list[RuleDocument]:
        """Filter rules by v1.0 severity level."""
        return [rule for rule in self.all() if rule.severity == severity]

    def rules_by_category(self, category: str) -> list[RuleDocument]:
        """Filter rules by taxonomy category."""
        return [rule for rule in self.all() if rule.category == category]

    def by_domain(self, domain: str) -> list[RuleDocument]:
        """Filter rules by metadata.domain."""
        return [rule for rule in self.all() if rule.metadata.domain == domain]

    def by_status(self, status: str) -> list[RuleDocument]:
        """Filter rules by lifecycle status."""
        return [rule for rule in self.all() if rule.status == status]

    def active(self) -> list[RuleDocument]:
        """Return production-eligible active rules."""
        return self.by_status("active")

    def by_engine(self, engine_id: str) -> list[RuleDocument]:
        """Rules bound to an engine or open to all engines when list is empty."""
        return [
            rule
            for rule in self.active()
            if not rule.engines or engine_id in rule.engines
        ]

    @classmethod
    def bootstrap(
        cls,
        knowledge_base: Path,
        *,
        domains: tuple[str, ...] = KNOWLEDGE_DOMAINS,
    ) -> RuleRegistry:
        """
        Load taxonomy, discover rules, validate, and build the registry.

        This is the standard entry point for engines consuming SAIKB rules.
        """
        taxonomy_dir = knowledge_base / "taxonomy"
        taxonomy = load_taxonomy(taxonomy_dir)

        rules: list[RuleDocument] = []
        paths: dict[str, Path] = {}

        rule_domains = [d for d in domains if (knowledge_base / d / "rules").is_dir()]

        for domain in rule_domains:
            rules_dir = knowledge_base / domain / "rules"
            for path in discover_rule_files(rules_dir):
                rule = load_rule_file(path)
                validate_rule(
                    rule,
                    taxonomy,
                    source_path=path,
                    expected_domain=domain,
                )
                rules.append(rule)
                paths[rule.rule_id] = path

        validate_rules(rules, taxonomy, paths=paths)

        if not rules:
            msg = f"No rules found under {knowledge_base}"
            raise KnowledgeError(msg)

        return cls(rules)
