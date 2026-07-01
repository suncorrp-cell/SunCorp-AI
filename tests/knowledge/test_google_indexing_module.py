"""Google Indexing Module — RES-GOOGLE-004 and rules G-012–G-016."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.core.config import settings
from app.knowledge import RuleRegistry, load_rule_file, load_taxonomy, validate_rules
from app.knowledge.exceptions import RuleValidationError


@pytest.fixture
def knowledge_base() -> Path:
    return settings.knowledge_base_path


@pytest.fixture
def registry(knowledge_base: Path) -> RuleRegistry:
    return RuleRegistry.bootstrap(knowledge_base)


@pytest.fixture
def taxonomy(knowledge_base: Path):
    return load_taxonomy(knowledge_base / "taxonomy")


INDEXING_RULE_IDS = ("G-012", "G-013", "G-014", "G-015", "G-016")


class TestIndexingRulesLoad:
    @pytest.mark.parametrize("rule_id", INDEXING_RULE_IDS)
    def test_rule_file_exists(self, knowledge_base: Path, rule_id: str) -> None:
        path = knowledge_base / "google" / "rules" / f"{rule_id}.yaml"
        assert path.is_file()

    @pytest.mark.parametrize("rule_id", INDEXING_RULE_IDS)
    def test_schema_v1_active(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.schema_version == "1.0"
        assert rule.status == "active"
        assert rule.category == "technical_seo"

    @pytest.mark.parametrize("rule_id", INDEXING_RULE_IDS)
    def test_references_res_google_004(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert any(
            "RES-GOOGLE-004" in s.title or "RES-GOOGLE-004" in s.url
            for s in rule.source.supporting
        )

    @pytest.mark.parametrize("rule_id", INDEXING_RULE_IDS)
    def test_v1_blocks(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.automation is not None
        assert rule.output.pass_message.strip()
        assert rule.google_reference is not None


class TestIndexingDependencies:
    def test_g012_no_dependencies(self, registry: RuleRegistry) -> None:
        assert registry.rule_dependencies("G-012") == ()

    @pytest.mark.parametrize("rule_id", ("G-013", "G-014", "G-015", "G-016"))
    def test_dependent_rules_require_g012(self, registry: RuleRegistry, rule_id: str) -> None:
        assert registry.rule_dependencies(rule_id) == ("G-012",)

    def test_all_indexing_rules_validate(self, knowledge_base: Path, taxonomy) -> None:
        rules = [
            load_rule_file(knowledge_base / "google" / "rules" / f"{rid}.yaml")
            for rid in INDEXING_RULE_IDS
        ]
        paths = {
            r.rule_id: knowledge_base / "google" / "rules" / f"{r.rule_id}.yaml"
            for r in rules
        }
        validate_rules(rules, taxonomy, paths=paths)

    def test_all_google_rules_validate_together(self, knowledge_base: Path, taxonomy) -> None:
        paths = sorted((knowledge_base / "google" / "rules").glob("G-*.yaml"))
        rules = [load_rule_file(p) for p in paths]
        path_map = {
            r.rule_id: knowledge_base / "google" / "rules" / f"{r.rule_id}.yaml"
            for r in rules
        }
        validate_rules(rules, taxonomy, paths=path_map)

    def test_broken_dependency_rejected(self, knowledge_base: Path, taxonomy) -> None:
        g012 = load_rule_file(knowledge_base / "google" / "rules" / "G-012.yaml")
        g013 = load_rule_file(knowledge_base / "google" / "rules" / "G-013.yaml")
        g013.depends_on = ["G-999"]
        with pytest.raises(RuleValidationError, match="unknown rule"):
            validate_rules([g012, g013], taxonomy)


class TestIndexingRegistry:
    def test_registry_contains_indexing_rules(self, registry: RuleRegistry) -> None:
        for rule_id in INDEXING_RULE_IDS:
            assert rule_id in registry.rule_ids

    def test_registry_has_twenty_one_google_rules(self, registry: RuleRegistry) -> None:
        google = registry.by_domain("google")
        assert len(google) == 21

    def test_rules_by_category_technical_seo(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("technical_seo")}
        assert set(INDEXING_RULE_IDS).issubset(ids)

    def test_g012_foundation_in_registry(self, registry: RuleRegistry) -> None:
        g012 = registry.get("G-012")
        assert "indexab" in g012.title.lower()

    def test_no_circular_dependencies(self, registry: RuleRegistry) -> None:
        for rule_id in INDEXING_RULE_IDS:
            deps = registry.rule_dependencies(rule_id)
            assert rule_id not in deps

    def test_rules_by_severity(self, registry: RuleRegistry) -> None:
        major = {r.rule_id for r in registry.rules_by_severity("major")}
        minor = {r.rule_id for r in registry.rules_by_severity("minor")}
        assert {"G-012", "G-013", "G-014", "G-015"}.issubset(major)
        assert "G-016" in minor
