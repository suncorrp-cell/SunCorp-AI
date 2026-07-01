# SunCorp AI — Knowledge Roadmap (SAIKB)

This document tracks the evolution of the **SunCorp AI Knowledge Base (SAIKB)** —
what exists today, what is in progress, and what is planned. It is the single
planning reference for knowledge engineers, rule authors, and engine developers.

**Related docs:** [SAIKB.md](SAIKB.md) · [knowledge/README.md](../knowledge/README.md) · [research/README.md](../research/README.md)

---

## Vision

SAIKB is the **authoritative, versioned knowledge layer** for SunCorp AI. It
separates *evidence* (research), *policy* (rules), and *bundling* (modules) from
application runtime code. Engines consume validated rules; they do not embed
SEO or visibility guidance in code.

```
research/<domain>/     Evidence & citations (RES-*)
        ↓
knowledge/<domain>/    Rules (G-*, T-*, …) — schema v1.0
        ↓
modules/               Curated rule bundles per topic
        ↓
Rule Engine            Loader → Validator → Registry
        ↓
Engines (planned)      seo_audit, content_engineering, …
```

---

## Current state (completed)

### Infrastructure

| Asset | Status | Location |
| ----- | ------ | -------- |
| Knowledge repository layout | Done | `knowledge/` |
| Research repository layout | Done | `research/` |
| Taxonomy (categories, priorities, confidence, status, types, engines) | Done | `knowledge/taxonomy/` |
| Authoring templates (rule, source, experiment, evaluation, research) | Done | `knowledge/templates/`, `research/templates/` |
| Rule schema v1.0 (frozen) | Done | `schema_version: "1.0"` |
| Rule Engine (loader, validator, registry) | Done | `app/knowledge/` |
| Test coverage for rules & registry | Done | `tests/knowledge/` |

### Rule schema v1.0 fields

`schema_version` · `severity` · `depends_on` · `automation` · `output` · plus
core rule fields (`purpose`, `implementation`, `validation`, `source`, `history`,
`google_reference` for Google domain rules).

### Research records

| ID | Topic | Status |
| -- | ----- | ------ |
| `RES-GOOGLE-001` | Google Search Essentials — helpful content overview | Approved |
| `RES-GOOGLE-002` | Creating helpful, reliable, people-first content | Approved |

### Production rules (Google domain)

| Rule | Title | Module |
| ---- | ----- | ------ |
| `G-001` | Unique, descriptive HTML title element | — (on-page SEO) |
| `G-002` | Content created primarily for people | Helpful Content |
| `G-003` | Avoid search-engine-first content | Helpful Content |
| `G-004` | Provide original value | Helpful Content |
| `G-005` | Demonstrate first-hand expertise | Helpful Content |
| `G-006` | Responsible use of AI-generated content | Helpful Content |

### Modules

| Module | File | Rules |
| ------ | ---- | ----- |
| Google Helpful Content | `knowledge/google/modules/helpful-content.yaml` | G-002 – G-006 |

---

## Phase map

### Phase 1 — Foundation ✅

- Repository structure, taxonomy, templates
- First production rule (`G-001`)
- FastAPI health check only (no knowledge API)

### Phase 2 — Evidence & rule authoring ✅ (in progress)

- Research layer (`RES-*`) with document tracking
- Research → rule derivation workflow
- Rule schema v1.0 frozen
- Rule Engine (load, validate, register)
- Google Helpful Content module (G-002 – G-006)

### Phase 3 — Domain expansion 🔲

Expand rules across SAIKB domains using the same pipeline:

| Domain | Prefix | Priority topics | Target module |
| ------ | ------ | --------------- | ------------- |
| `google/` | `G-` | Titles, snippets, indexing, spam policies | `titles-snippets`, `indexing` |
| `technical/` | `T-` | Crawlability, Core Web Vitals, canonicals | `technical-foundation` |
| `eeat/` | `E-` | Authorship, trust, YMYL | `eeat-trust` |
| `schema/` | `S-` | JSON-LD, rich results | `structured-data` |
| `ctr/` | `C-` | Snippets, meta descriptions | `serp-presentation` |
| `internal_links/` | `IL-` | Link graph, anchor text | `internal-linking` |
| `images/` | `I-` | Alt text, formats, image SEO | `media-seo` |
| `gbp/` | `GBP-` | Profile completeness, local | `local-presence` |
| `ai/` | `A-` | AI visibility, citation | `ai-visibility` |

Each new rule batch follows:

1. Author or update `RES-<DOMAIN>-<NNN>` from **official sources only**
2. Derive rules from evidence
3. Register in a `knowledge/<domain>/modules/<name>.yaml` manifest
4. Validate via `RuleRegistry.bootstrap()`
5. Add tests under `tests/knowledge/`

### Phase 4 — Sources & examples 🔲

| Asset | Purpose |
| ----- | ------- |
| `knowledge/<domain>/sources/GS-*.yaml` | Shared canonical citations |
| `knowledge/<domain>/examples/` | Worked before/after examples for authors |
| Cross-rule source deduplication | One URL update propagates to many rules |

### Phase 5 — Validation & experiments 🔲

| Asset | Purpose |
| ----- | ------- |
| `knowledge/validation/checklists/EVAL-*.yaml` | Pre-publish and audit gates |
| `knowledge/experiments/EXP-*.yaml` | Governed experiments affecting `confidence` |
| `research/experiments/` | Raw experiment data feeding governed records |

### Phase 6 — Engine consumption 🔲

No evaluation engine exists yet. Planned sequence per module:

```
Module manifest → RuleRegistry.by_engine(id) → check functions (future)
```

| Engine | Domains | Status |
| ------ | ------- | ------ |
| `seo_audit` | google, technical, ctr, internal_links, images | Planned |
| `content_engineering` | eeat, google, ai | Planned |
| `schema_validator` | schema | Planned |
| `gbp_optimizer` | gbp | Planned |
| `ai_visibility` | ai | Planned |
| `experiment_runner` | experiments | Planned |

Engine work is **out of scope** until rule catalog depth justifies it.

### Phase 7 — Persistence & API 🔲

| Capability | Notes |
| ---------- | ----- |
| Database mirror of rules | Files remain source of truth; DB for query scale |
| Knowledge API | Read-only rule/registry endpoints |
| pgvector embeddings | Semantic rule discovery (optional) |
| Authentication | Tenant-scoped rule access |

---

## Google domain roadmap (detail)

### Completed modules

#### Helpful Content (`helpful-content.yaml`)

| Step | Item | Status |
| ---- | ---- | ------ |
| Research | `RES-GOOGLE-002` | ✅ |
| Rules | G-002 – G-006 | ✅ |
| Module manifest | `helpful-content.yaml` | ✅ |
| Tests | `test_google_helpful_content_module.py` | ✅ |

### Next Google modules (proposed)

| Module | Research needed | Example rules | Official source focus |
| ------ | --------------- | ------------- | --------------------- |
| `titles-snippets` | `RES-GOOGLE-003` | G-007+ | Title links, meta descriptions, snippets |
| `indexing-crawling` | `RES-GOOGLE-004` | G-0xx | Indexing, robots, canonicalization |
| `spam-policies` | `RES-GOOGLE-005` | G-0xx | Search Essentials spam policies |
| `structured-data-intro` | Link to `schema/` domain | G-0xx | Search appearance, rich results |

> `G-001` (title tags) will be folded into `titles-snippets` module when that
> manifest is created.

---

## Authoring standards (all phases)

### Research

- **Official sources only** for Google domain research
- Required fields per `research/templates/findings_template.yaml`
- `document_tracking` for living documentation
- `review_status: approved` before rule derivation

### Rules

- **Schema v1.0 only** — `schema_version: "1.0"`
- Every rule cites research in `source.supporting`
- Google rules require `google_reference`
- `depends_on` must reference existing rule IDs
- `history` is append-only

### Modules

- One YAML manifest per topic under `knowledge/<domain>/modules/`
- Lists research, rules (with roles), sources, engines, categories
- Does not replace rule files — aggregates them

---

## Metrics & definition of done

A knowledge deliverable is **done** when:

| Check | Requirement |
| ----- | ----------- |
| Research | Approved `RES-*` with official citations |
| Rules | Active, schema v1.0, pass `validate_rules()` |
| Module | Manifest lists all rules and research |
| Tests | Pytest coverage for load, validate, registry |
| Docs | Referenced in this roadmap |

---

## Out of scope (until explicitly scheduled)

- AI agents and autonomous remediation
- Autofix execution (`automation.autofix` is declarative only)
- FastAPI knowledge endpoints
- Database tables for rules
- Frontend / CMS integrations
- Non-official SEO blog guidance as primary evidence

---

## Revision history

| Date | Change |
| ---- | ------ |
| 2026-07-01 | Initial roadmap — Phase 1–2 complete, Helpful Content module shipped |
