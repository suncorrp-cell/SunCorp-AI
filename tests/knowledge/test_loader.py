"""Rule loader unit tests."""

from pathlib import Path

import pytest

from app.knowledge.exceptions import RuleLoadError
from app.knowledge.loader import discover_rule_files, load_domain_rules, load_rule_file


def test_discover_google_rules(knowledge_base: Path) -> None:
    rules_dir = knowledge_base / "google" / "rules"
    files = discover_rule_files(rules_dir)
    names = {path.name for path in files}
    assert "G-001.yaml" in names
    assert "G-002.yaml" in names


def test_load_domain_google(knowledge_base: Path) -> None:
    rules = load_domain_rules(knowledge_base, "google")
    assert len(rules) >= 2
    assert {r.rule_id for r in rules} >= {"G-001", "G-002"}


def test_load_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(RuleLoadError):
        load_rule_file(tmp_path / "missing.yaml")


def test_load_invalid_yaml_raises(tmp_path: Path) -> None:
    bad = tmp_path / "G-999.yaml"
    bad.write_text(":\n  - broken\n  yaml", encoding="utf-8")
    with pytest.raises(RuleLoadError):
        load_rule_file(bad)


@pytest.fixture
def knowledge_base() -> Path:
    from app.core.config import settings

    return settings.knowledge_base_path
