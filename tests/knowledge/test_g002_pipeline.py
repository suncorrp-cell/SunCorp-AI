"""End-to-end pipeline: RES-GOOGLE-001 evidence → G-002 → Loader → Validator → Registry."""

from pathlib import Path

import pytest

from app.core.config import settings
from app.knowledge import RuleRegistry, load_rule_file, load_taxonomy, validate_rule
from app.knowledge.exceptions import RuleValidationError


@pytest.fixture
def knowledge_base() -> Path:
    """Project knowledge directory."""
    return settings.knowledge_base_path


@pytest.fixture
def taxonomy(knowledge_base: Path):
    return load_taxonomy(knowledge_base / "taxonomy")


class TestG002Pipeline:
    """G-002 loads, validates, and registers from RES-GOOGLE-001-derived rule YAML."""

    def test_g002_file_exists(self, knowledge_base: Path) -> None:
        path = knowledge_base / "google" / "rules" / "G-002.yaml"
        assert path.is_file()

    def test_loader_parses_g002(self, knowledge_base: Path) -> None:
        path = knowledge_base / "google" / "rules" / "G-002.yaml"
        rule = load_rule_file(path)

        assert rule.rule_id == "G-002"
        assert rule.title.startswith("Content must be created primarily for people")
        assert rule.category == "content_quality"
        assert rule.status == "active"
        assert rule.google_reference is not None
        assert rule.google_reference.doc_id == "creating-helpful-content"

    def test_validator_accepts_g002(self, knowledge_base: Path, taxonomy) -> None:
        path = knowledge_base / "google" / "rules" / "G-002.yaml"
        rule = load_rule_file(path)
        validate_rule(rule, taxonomy, source_path=path, expected_domain="google")

    def test_g002_cites_res_google_001(self, knowledge_base: Path) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-002.yaml")
        supporting_titles = [s.title for s in rule.source.supporting]
        assert any("RES-GOOGLE-001" in title for title in supporting_titles)
        assert any("people-first" in change.lower() or "RES-GOOGLE-001" in change
                   for entry in rule.history for change in entry.changes)

    def test_registry_includes_g002(self, knowledge_base: Path) -> None:
        registry = RuleRegistry.bootstrap(knowledge_base)

        assert "G-001" in registry.rule_ids
        assert "G-002" in registry.rule_ids

        g002 = registry.get("G-002")
        assert g002.confidence == "established"
        assert "content_engineering" in g002.engines

    def test_registry_active_google_rules(self, knowledge_base: Path) -> None:
        registry = RuleRegistry.bootstrap(knowledge_base)
        google_active = [
            r for r in registry.by_engine("content_engineering")
            if r.metadata.domain == "google"
        ]
        rule_ids = {r.rule_id for r in google_active}
        assert "G-002" in rule_ids

    def test_invalid_category_rejected(self, knowledge_base: Path, taxonomy) -> None:
        rule = load_rule_file(knowledge_base / "google" / "rules" / "G-002.yaml")
        rule.category = "not_a_real_category"

        with pytest.raises(RuleValidationError) as exc_info:
            validate_rule(rule, taxonomy, expected_domain="google")

        assert "Unknown category" in str(exc_info.value)
