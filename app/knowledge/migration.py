"""
Backward-compatible migration of rule YAML to schema v1.0.

Legacy rules missing v1.0 fields are upgraded in-memory at load time.
Explicit unsupported schema_version values are rejected by the loader.
"""

from __future__ import annotations

from typing import Any

from app.knowledge.schema import CURRENT_SCHEMA_VERSION, PRIORITY_TO_SEVERITY


def migrate_rule_to_v1(data: dict[str, Any]) -> dict[str, Any]:
    """
    Ensure a raw rule dict conforms to schema v1.0 field requirements.

    Only fills missing v1.0 keys; does not overwrite author-supplied values.
    """
    migrated: dict[str, Any] = dict(data)

    if "schema_version" not in migrated:
        migrated["schema_version"] = CURRENT_SCHEMA_VERSION

    if "depends_on" not in migrated:
        migrated["depends_on"] = []

    if "severity" not in migrated:
        priority = str(migrated.get("priority", "medium"))
        migrated["severity"] = PRIORITY_TO_SEVERITY.get(priority, "minor")

    if "automation" not in migrated:
        migrated["automation"] = _infer_automation(migrated)

    if "output" not in migrated:
        migrated["output"] = _infer_output(migrated)

    return migrated


def _infer_automation(data: dict[str, Any]) -> dict[str, bool]:
    """Derive automation block from legacy validation.methods flags."""
    methods = data.get("validation", {})
    if isinstance(methods, dict):
        method_list = methods.get("methods", [])
    else:
        method_list = []

    has_automated = any(
        isinstance(item, dict) and item.get("type") == "automated"
        for item in method_list
    )
    has_manual = any(
        isinstance(item, dict) and item.get("type") == "manual"
        for item in method_list
    )

    return {
        "detectable": has_automated,
        "autofix": False,
        "human_review_required": has_manual or not has_automated,
    }


def _infer_output(data: dict[str, Any]) -> dict[str, Any]:
    """Derive minimal output block from legacy rule fields."""
    rule_id = str(data.get("rule_id", "RULE"))
    title = str(data.get("title", "Rule requirement"))

    primary = data.get("source", {})
    primary_url = ""
    if isinstance(primary, dict):
        primary_entry = primary.get("primary", {})
        if isinstance(primary_entry, dict):
            primary_url = str(primary_entry.get("url", ""))

    references: list[str] = [primary_url] if primary_url else []

    supporting = primary.get("supporting", []) if isinstance(primary, dict) else []
    if isinstance(supporting, list):
        for item in supporting:
            if isinstance(item, dict) and item.get("url"):
                references.append(str(item["url"]))

    return {
        "pass_message": f"{rule_id} passed: {title}",
        "fail_message": f"{rule_id} failed: {title}",
        "recommendation": (
            "Review implementation.requirements and validation.fail_criteria; "
            "remediate before publish."
        ),
        "references": references,
    }
