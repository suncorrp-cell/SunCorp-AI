"""
SAIKB knowledge ingestion layer — load, validate, and register rules.

Pipeline:
    RES-GOOGLE-001 (evidence) → G-002 (rule YAML)
        → RuleLoader → RuleValidator → RuleRegistry → engines (future)
"""

from app.knowledge.exceptions import KnowledgeError, RuleLoadError, RuleValidationError
from app.knowledge.loader import load_all_rules, load_domain_rules, load_rule_file
from app.knowledge.migration import migrate_rule_to_v1
from app.knowledge.registry import RuleRegistry
from app.knowledge.schema import (
    CURRENT_SCHEMA_VERSION,
    SEVERITY_LEVELS,
    SUPPORTED_SCHEMA_VERSIONS,
)
from app.knowledge.taxonomy import TaxonomyIndex, load_taxonomy
from app.knowledge.validator import validate_rule, validate_rules
from app.schemas.knowledge.rule import RuleDocument

__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "KnowledgeError",
    "RuleDocument",
    "RuleLoadError",
    "RuleRegistry",
    "RuleValidationError",
    "SEVERITY_LEVELS",
    "SUPPORTED_SCHEMA_VERSIONS",
    "TaxonomyIndex",
    "load_all_rules",
    "load_domain_rules",
    "load_rule_file",
    "load_taxonomy",
    "migrate_rule_to_v1",
    "validate_rule",
    "validate_rules",
]
