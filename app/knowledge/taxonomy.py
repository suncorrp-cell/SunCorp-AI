"""
Taxonomy index loaded from knowledge/taxonomy/*.yaml.

Validates rule enum fields against controlled vocabularies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from app.knowledge.exceptions import KnowledgeError


@dataclass(frozen=True)
class TaxonomyIndex:
    """In-memory controlled vocabularies for SAIKB rules."""

    categories: frozenset[str] = field(default_factory=frozenset)
    priorities: frozenset[str] = field(default_factory=frozenset)
    confidence_levels: frozenset[str] = field(default_factory=frozenset)
    rule_statuses: frozenset[str] = field(default_factory=frozenset)
    rule_types: frozenset[str] = field(default_factory=frozenset)
    engines: frozenset[str] = field(default_factory=frozenset)


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        msg = f"Expected mapping in taxonomy file: {path}"
        raise KnowledgeError(msg)
    return data


def _extract_ids(items: list[dict[str, Any]] | None, key: str = "id") -> frozenset[str]:
    if not items:
        return frozenset()
    return frozenset(str(item[key]) for item in items if key in item)


def load_taxonomy(taxonomy_dir: Path) -> TaxonomyIndex:
    """Load all taxonomy YAML files from knowledge/taxonomy/."""
    if not taxonomy_dir.is_dir():
        msg = f"Taxonomy directory not found: {taxonomy_dir}"
        raise KnowledgeError(msg)

    categories_data = _load_yaml(taxonomy_dir / "categories.yaml")
    priorities_data = _load_yaml(taxonomy_dir / "priorities.yaml")
    confidence_data = _load_yaml(taxonomy_dir / "confidence.yaml")
    status_data = _load_yaml(taxonomy_dir / "rule_status.yaml")
    types_data = _load_yaml(taxonomy_dir / "rule_types.yaml")
    engines_data = _load_yaml(taxonomy_dir / "engines.yaml")

    return TaxonomyIndex(
        categories=_extract_ids(categories_data.get("categories")),
        priorities=_extract_ids(priorities_data.get("priorities")),
        confidence_levels=_extract_ids(confidence_data.get("confidence_levels")),
        rule_statuses=_extract_ids(status_data.get("statuses")),
        rule_types=_extract_ids(types_data.get("rule_types")),
        engines=_extract_ids(engines_data.get("engines")),
    )
