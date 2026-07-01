"""Google Search Appearance Module — RES-GOOGLE-005 and rules G-017–G-021."""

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


APPEARANCE_RULE_IDS = ("G-017", "G-018", "G-019", "G-020", "G-021")


class TestAppearanceRulesLoad:
    @pytest.mark.parametrize("rule_id", APPEARANCE_RULE_IDS)
    def test_rule_file_exists(self, knowledge_base: Path, rule_id: str) -> None:
        path = knowledge_base / "google" / "rules" / f"{rule_id}.yaml"
        assert path.is_file()

    @pytest.mark.parametrize("rule_id", APPEARANCE_RULE_IDS)
    def test_schema_v1_active(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.schema_version == "1.0"
        assert rule.status == "active"

    @pytest.mark.parametrize("rule_id", APPEARANCE_RULE_IDS)
    def test_references_res_google_005(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert any(
            "RES-GOOGLE-005" in s.title or "RES-GOOGLE-005" in s.url
            for s in rule.source.supporting
        )

    @pytest.mark.parametrize("rule_id", APPEARANCE_RULE_IDS)
    def test_v1_blocks(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.automation is not None
        assert rule.output.pass_message.strip()
        assert rule.google_reference is not None


class TestAppearanceDependencies:
    def test_g017_no_dependencies(self, registry: RuleRegistry) -> None:
        assert registry.rule_dependencies("G-017") == ()

    @pytest.mark.parametrize("rule_id", ("G-018", "G-019", "G-020", "G-021"))
    def test_dependent_rules_require_g017(self, registry: RuleRegistry, rule_id: str) -> None:
        assert registry.rule_dependencies(rule_id) == ("G-017",)

    def test_all_appearance_rules_validate(self, knowledge_base: Path, taxonomy) -> None:
        rules = [
            load_rule_file(knowledge_base / "google" / "rules" / f"{rid}.yaml")
            for rid in APPEARANCE_RULE_IDS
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
        g017 = load_rule_file(knowledge_base / "google" / "rules" / "G-017.yaml")
        g018 = load_rule_file(knowledge_base / "google" / "rules" / "G-018.yaml")
        g018.depends_on = ["G-999"]
        with pytest.raises(RuleValidationError, match="unknown rule"):
            validate_rules([g017, g018], taxonomy)


class TestAppearanceRegistry:
    def test_registry_contains_appearance_rules(self, registry: RuleRegistry) -> None:
        for rule_id in APPEARANCE_RULE_IDS:
            assert rule_id in registry.rule_ids

    def test_registry_has_twenty_one_google_rules(self, registry: RuleRegistry) -> None:
        google = registry.by_domain("google")
        assert len(google) == 21

    def test_rules_by_category_on_page_seo(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("on_page_seo")}
        assert "G-017" in ids

    def test_rules_by_category_snippet_ctr(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("snippet_ctr")}
        assert {"G-018", "G-019"}.issubset(ids)

    def test_rules_by_category_media_seo(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("media_seo")}
        assert "G-020" in ids

    def test_rules_by_category_structured_data(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("structured_data")}
        assert "G-021" in ids

    def test_g017_foundation_in_registry(self, registry: RuleRegistry) -> None:
        g017 = registry.get("G-017")
        assert "title" in g017.title.lower()

    def test_no_circular_dependencies(self, registry: RuleRegistry) -> None:
        for rule_id in APPEARANCE_RULE_IDS:
            deps = registry.rule_dependencies(rule_id)
            assert rule_id not in deps

    def test_rules_by_severity(self, registry: RuleRegistry) -> None:
        major = {r.rule_id for r in registry.rules_by_severity("major")}
        minor = {r.rule_id for r in registry.rules_by_severity("minor")}
        assert {"G-017", "G-018", "G-020", "G-021"}.issubset(major)
        assert "G-019" in minor
