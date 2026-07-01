"""Rule registry unit tests."""

from pathlib import Path

import pytest

from app.knowledge.registry import RuleRegistry


@pytest.fixture
def knowledge_base() -> Path:
    from app.core.config import settings

    return settings.knowledge_base_path


@pytest.fixture
def registry(knowledge_base: Path) -> RuleRegistry:
    return RuleRegistry.bootstrap(knowledge_base)


def test_get_g002(registry: RuleRegistry) -> None:
    rule = registry.get("G-002")
    assert rule.rule_type == "requirement"
    assert rule.priority == "high"


def test_by_domain_google(registry: RuleRegistry) -> None:
    google_rules = registry.by_domain("google")
    assert len(google_rules) >= 2


def test_active_excludes_draft(knowledge_base: Path) -> None:
    registry = RuleRegistry.bootstrap(knowledge_base)
    for rule in registry.active():
        assert rule.status == "active"


def test_try_get_missing(registry: RuleRegistry) -> None:
    assert registry.try_get("G-999") is None
