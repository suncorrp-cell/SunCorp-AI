"""Schema v1.0 rule engine hardening tests."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest
import yaml

from app.core.config import settings
from app.knowledge import (
    RuleRegistry,
    load_rule_file,
    load_taxonomy,
    migrate_rule_to_v1,
    validate_rule,
    validate_rules,
)
from app.knowledge.exceptions import RuleLoadError, RuleValidationError
from app.knowledge.loader import load_rule_file as loader_load_rule_file
from app.schemas.knowledge.rule import RuleDocument


@pytest.fixture
def knowledge_base() -> Path:
    return settings.knowledge_base_path


@pytest.fixture
def taxonomy(knowledge_base: Path):
    return load_taxonomy(knowledge_base / "taxonomy")


@pytest.fixture
def registry(knowledge_base: Path) -> RuleRegistry:
    return RuleRegistry.bootstrap(knowledge_base)


class TestSchemaVersion:
    def test_g001_has_schema_v1(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        assert rule.schema_version == "1.0"

    def test_unsupported_schema_version_rejected(self, tmp_path: Path) -> None:
        path = tmp_path / "G-099.yaml"
        path.write_text(
            yaml.dump(
                {
                    "schema_version": "2.0",
                    "rule_id": "G-099",
                    "uuid": "a1b2c3d4-e5f6-4789-a012-3456789abcde",
                    "version": "1.0.0",
                    "title": "Test",
                    "metadata": {
                        "domain": "google",
                        "created": "2026-07-01",
                        "updated": "2026-07-01",
                        "authors": [{"name": "Test", "role": "maintainer"}],
                        "tags": [],
                        "language": "en",
                    },
                    "category": "on_page_seo",
                    "priority": "low",
                    "severity": "info",
                    "confidence": "moderate",
                    "rule_type": "requirement",
                    "status": "draft",
                    "last_reviewed": "2026-07-01",
                    "depends_on": [],
                    "automation": {
                        "detectable": False,
                        "autofix": False,
                        "human_review_required": True,
                    },
                    "output": {
                        "pass_message": "pass",
                        "fail_message": "fail",
                        "recommendation": "fix",
                        "references": [],
                    },
                    "purpose": {"summary": "s", "outcomes": []},
                    "implementation": {
                        "scope": [],
                        "requirements": [],
                        "steps": [],
                        "exceptions": [],
                    },
                    "validation": {
                        "methods": [],
                        "pass_criteria": [],
                        "fail_criteria": [],
                    },
                    "source": {
                        "primary": {
                            "title": "t",
                            "url": "https://example.com",
                            "accessed": "2026-07-01",
                        }
                    },
                    "history": [
                        {
                            "version": "1.0.0",
                            "date": "2026-07-01",
                            "author": "t@t.com",
                            "action": "created",
                            "summary": "s",
                            "changes": ["c"],
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(RuleLoadError, match="Unsupported schema_version"):
            load_rule_file(path)

    def test_supported_schema_version_constant(self, registry: RuleRegistry) -> None:
        assert registry.supported_schema_version() == "1.0"
        assert "1.0" in registry.supported_schema_versions()


class TestSeverity:
    def test_production_rules_have_major_severity(self, registry: RuleRegistry) -> None:
        assert registry.get("G-001").severity == "major"
        assert registry.get("G-002").severity == "major"

    def test_invalid_severity_rejected(self, knowledge_base: Path, taxonomy) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        rule.severity = "blocker"
        with pytest.raises(RuleValidationError, match="Invalid severity"):
            validate_rule(rule, taxonomy, expected_domain="google")

    def test_rules_by_severity(self, registry: RuleRegistry) -> None:
        major_rules = registry.rules_by_severity("major")
        assert {r.rule_id for r in major_rules} >= {"G-001", "G-002"}


class TestDependencies:
    def test_empty_dependencies(self, registry: RuleRegistry) -> None:
        assert registry.rule_dependencies("G-001") == ()
        assert registry.rule_dependencies("G-002") == ()

    def test_unknown_dependency_rejected(
        self, knowledge_base: Path, taxonomy
    ) -> None:
        g001 = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        g002 = load_rule_file(knowledge_base / "google" / "rules" / "G-002.yaml")
        g002.depends_on = ["G-999"]
        with pytest.raises(RuleValidationError, match="unknown rule"):
            validate_rules([g001, g002], taxonomy)

    def test_self_dependency_rejected(self, knowledge_base: Path, taxonomy) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        rule.depends_on = ["G-001"]
        with pytest.raises(RuleValidationError, match="must not include the rule itself"):
            validate_rule(rule, taxonomy, known_rule_ids=frozenset({"G-001"}))

    def test_valid_dependency_chain(self, knowledge_base: Path, taxonomy) -> None:
        g001 = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        g002 = load_rule_file(knowledge_base / "google" / "rules" / "G-002.yaml")
        g002.depends_on = ["G-001"]
        validate_rules([g001, g002], taxonomy)
        assert list(g002.depends_on) == ["G-001"]

    def test_circular_dependency_rejected(self, knowledge_base: Path, taxonomy) -> None:
        g001 = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        g002 = load_rule_file(knowledge_base / "google" / "rules" / "G-002.yaml")
        g001.depends_on = ["G-002"]
        g002.depends_on = ["G-001"]
        with pytest.raises(RuleValidationError, match="Circular dependency"):
            validate_rules([g001, g002], taxonomy)


class TestAutomation:
    def test_g001_automation_block(self, registry: RuleRegistry) -> None:
        automation = registry.get("G-001").automation
        assert automation.detectable is True
        assert automation.autofix is False
        assert automation.human_review_required is True

    def test_legacy_migration_infers_automation(self) -> None:
        legacy = {
            "validation": {
                "methods": [
                    {"type": "automated", "description": "crawl"},
                    {"type": "manual", "description": "review"},
                ]
            }
        }
        migrated = migrate_rule_to_v1(legacy)
        assert migrated["automation"]["detectable"] is True
        assert migrated["automation"]["human_review_required"] is True


class TestOutput:
    def test_g002_output_messages(self, registry: RuleRegistry) -> None:
        output = registry.get("G-002").output
        assert "people-first" in output.pass_message.lower()
        assert output.fail_message
        assert output.recommendation
        assert len(output.references) >= 2

    def test_empty_output_message_rejected(self, knowledge_base: Path, taxonomy) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-001.yaml")
        rule.output.pass_message = "   "
        with pytest.raises(RuleValidationError, match="pass_message"):
            validate_rule(rule, taxonomy, expected_domain="google")


class TestRegistryQueries:
    def test_rules_by_category(self, registry: RuleRegistry) -> None:
        on_page = registry.rules_by_category("on_page_seo")
        content = registry.rules_by_category("content_quality")
        assert any(r.rule_id == "G-001" for r in on_page)
        assert any(r.rule_id == "G-002" for r in content)

    def test_backward_compat_migration_loads_legacy_shape(
        self, tmp_path: Path, knowledge_base: Path
    ) -> None:
        """Legacy YAML without v1.0 fields migrates and loads successfully."""
        source = knowledge_base / "google" / "rules" / "G-001.yaml"
        raw = yaml.safe_load(source.read_text(encoding="utf-8"))
        legacy = copy.deepcopy(raw)
        for key in (
            "schema_version",
            "severity",
            "depends_on",
            "automation",
            "output",
        ):
            legacy.pop(key, None)

        path = tmp_path / "G-001.yaml"
        path.write_text(yaml.dump(legacy), encoding="utf-8")
        rule = loader_load_rule_file(path)
        assert rule.schema_version == "1.0"
        assert rule.severity == "major"
        assert rule.automation.detectable is True
        assert rule.output.pass_message
