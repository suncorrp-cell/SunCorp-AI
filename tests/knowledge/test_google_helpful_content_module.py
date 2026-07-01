"""Google Helpful Content Module — RES-GOOGLE-002 and derived rules G-003–G-006."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from app.core.config import settings
from app.knowledge import RuleRegistry, load_rule_file, load_taxonomy, validate_rules


@pytest.fixture
def knowledge_base() -> Path:
    return settings.knowledge_base_path


@pytest.fixture
def registry(knowledge_base: Path) -> RuleRegistry:
    return RuleRegistry.bootstrap(knowledge_base)


@pytest.fixture
def taxonomy(knowledge_base: Path):
    return load_taxonomy(knowledge_base / "taxonomy")


NEW_RULE_IDS = ("G-003", "G-004", "G-005", "G-006")


class TestResearchRecord:
    def test_res_google_002_exists(self, knowledge_base: Path) -> None:
        path = knowledge_base.parent / "research" / "google" / "RES-GOOGLE-002.yaml"
        assert path.is_file()

    def test_res_google_002_schema(self, knowledge_base: Path) -> None:
        path = knowledge_base.parent / "research" / "google" / "RES-GOOGLE-002.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert data["research_id"] == "RES-GOOGLE-002"
        assert data["domain"] == "google"
        assert data["source_type"] == "official_guidance"
        assert "creating-helpful-content" in data["source"]["url"]
        assert set(data["applicable_rules"]) == {"G-003", "G-004", "G-005", "G-006"}
        assert data["review_status"] == "approved"


class TestDerivedRules:
    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_rule_file_exists(self, knowledge_base: Path, rule_id: str) -> None:
        path = knowledge_base / "google" / "rules" / f"{rule_id}.yaml"
        assert path.is_file()

    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_schema_v1_and_active(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.schema_version == "1.0"
        assert rule.status == "active"
        assert rule.confidence == "established"

    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_references_res_google_002(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        supporting = [s.title for s in rule.source.supporting]
        urls = [s.url for s in rule.source.supporting]
        assert any("RES-GOOGLE-002" in title for title in supporting)
        assert any("RES-GOOGLE-002" in url for url in urls)

    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_official_google_primary_source(
        self, knowledge_base: Path, rule_id: str
    ) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.source.primary.url.startswith("https://developers.google.com/search/")

    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_google_reference_present(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.google_reference is not None
        assert rule.google_reference.guideline_type == "official"

    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_depends_on_g002(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.depends_on == ["G-002"]

    @pytest.mark.parametrize("rule_id", NEW_RULE_IDS)
    def test_v1_blocks_present(self, knowledge_base: Path, rule_id: str) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / f"{rule_id}.yaml")
        assert rule.severity in {"critical", "major", "minor", "info"}
        assert rule.automation.detectable in {True, False}
        assert rule.output.pass_message.strip()
        assert rule.output.fail_message.strip()
        assert rule.output.recommendation.strip()


class TestRuleTitles:
    def test_g003_title(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-003.yaml")
        assert "search-engine-first" in rule.title.lower()

    def test_g004_title(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-004.yaml")
        assert "original" in rule.title.lower()

    def test_g005_title(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-005.yaml")
        assert "expertise" in rule.title.lower()

    def test_g006_title(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-006.yaml")
        assert "ai" in rule.title.lower()


class TestValidationAndRegistry:
    def test_all_google_rules_validate(self, knowledge_base: Path, taxonomy) -> None:
        rules = [
            load_rule_file(path)
            for path in sorted((knowledge_base / "google" / "rules").glob("G-*.yaml"))
        ]
        paths = {r.rule_id: knowledge_base / "google" / "rules" / f"{r.rule_id}.yaml" for r in rules}
        validate_rules(rules, taxonomy, paths=paths)

    def test_registry_contains_module_rules(self, registry: RuleRegistry) -> None:
        for rule_id in NEW_RULE_IDS:
            assert rule_id in registry.rule_ids

    def test_registry_dependencies(self, registry: RuleRegistry) -> None:
        for rule_id in NEW_RULE_IDS:
            assert registry.rule_dependencies(rule_id) == ("G-002",)

    def test_rules_by_category_content_quality(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("content_quality")}
        assert {"G-002", "G-003", "G-004", "G-006"}.issubset(ids)

    def test_rules_by_category_eeat(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_category("eeat_trust")}
        assert "G-005" in ids

    def test_rules_by_severity_major(self, registry: RuleRegistry) -> None:
        ids = {r.rule_id for r in registry.rules_by_severity("major")}
        assert set(NEW_RULE_IDS).issubset(ids)

    def test_g006_primary_gen_ai_doc(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-006.yaml")
        assert "using-gen-ai-content" in rule.source.primary.url
