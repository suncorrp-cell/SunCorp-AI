"""
Frozen SAIKB rule schema version and controlled vocabularies.

Schema v1.0 is locked before additional rules are added. Severity is defined
here (not in taxonomy/) to avoid coupling engine contracts to editorial taxonomy.
"""

from __future__ import annotations

# Canonical frozen schema version for all production rules
CURRENT_SCHEMA_VERSION: str = "1.0"

SUPPORTED_SCHEMA_VERSIONS: frozenset[str] = frozenset({CURRENT_SCHEMA_VERSION})

SEVERITY_LEVELS: frozenset[str] = frozenset({"critical", "major", "minor", "info"})

# Maps legacy priority values to v1.0 severity when auto-migrating rules
PRIORITY_TO_SEVERITY: dict[str, str] = {
    "critical": "critical",
    "high": "major",
    "medium": "minor",
    "low": "info",
    "informational": "info",
}
