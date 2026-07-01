"""Pydantic models for SAIKB rule YAML documents — schema v1.0."""

from __future__ import annotations

from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.knowledge.schema import SEVERITY_LEVELS, SUPPORTED_SCHEMA_VERSIONS


class RuleAuthor(BaseModel):
    """Rule document author metadata."""

    name: str
    role: Literal["maintainer", "reviewer", "contributor"]


class RuleMetadata(BaseModel):
    """Provenance and indexing metadata on a rule."""

    domain: str
    created: date
    updated: date
    authors: list[RuleAuthor]
    tags: list[str]
    language: str


class RulePurpose(BaseModel):
    """Business rationale for a rule."""

    summary: str
    outcomes: list[str]


class ImplementationRequirement(BaseModel):
    """Single implementation requirement."""

    id: str
    description: str
    notes: str | None = None


class ImplementationStep(BaseModel):
    """Ordered implementation step."""

    order: int
    action: str


class RuleImplementation(BaseModel):
    """How to apply a rule in practice."""

    scope: list[str]
    requirements: list[ImplementationRequirement]
    steps: list[ImplementationStep]
    exceptions: list[str]


class ValidationMethod(BaseModel):
    """Manual or automated validation approach (audit criteria, not engine flags)."""

    type: Literal["automated", "manual"]
    description: str


class RuleValidation(BaseModel):
    """Pass/fail criteria for rule compliance."""

    methods: list[ValidationMethod]
    pass_criteria: list[str]
    fail_criteria: list[str]


class RuleAutomation(BaseModel):
    """Engine automation contract — replaces legacy method-type inference."""

    detectable: bool
    autofix: bool
    human_review_required: bool


class RuleOutput(BaseModel):
    """Standardized engine result messages (no execution in this phase)."""

    pass_message: str
    fail_message: str
    recommendation: str
    references: list[str] = Field(default_factory=list)


class SourceCitation(BaseModel):
    """External or internal source reference."""

    title: str
    url: str
    accessed: date


class RuleSource(BaseModel):
    """Primary and supporting sources for a rule."""

    primary: SourceCitation
    supporting: list[SourceCitation] = Field(default_factory=list)


class GoogleReference(BaseModel):
    """Structured Google Search Central citation (google domain rules)."""

    doc_id: str
    documentation_url: str
    section: str
    guideline_type: Literal["official", "best_practice", "spam_policy", "quality"]
    applies_to: list[str]
    excerpts: list[str] = Field(default_factory=list)
    notes: str | None = None


class HistoryEntry(BaseModel):
    """Append-only rule changelog entry."""

    version: str
    date: date
    author: str
    action: Literal["created", "updated", "reviewed", "activated", "deprecated"]
    summary: str
    changes: list[str]


class RuleDocument(BaseModel):
    """Complete SAIKB rule document — schema v1.0."""

    schema_version: str
    rule_id: str
    uuid: UUID
    version: str
    title: str
    metadata: RuleMetadata
    category: str
    priority: str
    severity: str
    confidence: str
    rule_type: str
    status: str
    last_reviewed: date
    depends_on: list[str] = Field(default_factory=list)
    automation: RuleAutomation
    output: RuleOutput
    purpose: RulePurpose
    implementation: RuleImplementation
    validation: RuleValidation
    source: RuleSource
    history: list[HistoryEntry]
    google_reference: GoogleReference | None = None
    engines: list[str] = Field(default_factory=list)
    replaces: str | None = None
    related_rules: list[str] = Field(default_factory=list)

    @field_validator("schema_version")
    @classmethod
    def validate_schema_version(cls, value: str) -> str:
        """Reject unsupported schema versions at parse time."""
        if value not in SUPPORTED_SCHEMA_VERSIONS:
            msg = (
                f"Unsupported schema_version {value!r}; "
                f"supported: {sorted(SUPPORTED_SCHEMA_VERSIONS)}"
            )
            raise ValueError(msg)
        return value

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, value: str) -> str:
        """Severity must be a v1.0 controlled value."""
        if value not in SEVERITY_LEVELS:
            msg = f"Invalid severity {value!r}; allowed: {sorted(SEVERITY_LEVELS)}"
            raise ValueError(msg)
        return value

    @field_validator("rule_id")
    @classmethod
    def validate_rule_id_format(cls, value: str) -> str:
        """Rule IDs must look like G-001, T-012, etc."""
        prefix, _, suffix = value.partition("-")
        if not prefix or not suffix.isdigit():
            msg = f"Invalid rule_id format: {value!r}"
            raise ValueError(msg)
        return value

    @field_validator("depends_on")
    @classmethod
    def validate_depends_on_format(cls, value: list[str]) -> list[str]:
        """Dependency IDs must match rule_id format."""
        for dep_id in value:
            prefix, _, suffix = dep_id.partition("-")
            if not prefix or not suffix.isdigit():
                msg = f"Invalid depends_on rule_id: {dep_id!r}"
                raise ValueError(msg)
        return value
