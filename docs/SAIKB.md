# SunCorp AI Knowledge Base (SAIKB) — Phase 1

SAIKB is the **file-based knowledge layer** for SunCorp AI. It stores SEO,
visibility, and content-engineering rules as versioned YAML documents —
independent of the FastAPI application, database, and runtime engines.

Phase 1 delivers the **repository structure**, **taxonomy**, **templates**, and
the first production rule (`G-001`). No loaders, parsers, or engines are
implemented yet.

## Repository layout

```
knowledge/
├── taxonomy/              # Controlled vocabularies (shared enums)
├── templates/             # Authoring templates (do not delete)
├── google/
│   ├── rules/             # Rule documents (G-NNN.yaml)
│   ├── sources/           # Canonical source registry (GS-NNN.yaml)
│   └── examples/          # Worked examples for authors
├── ai/
│   ├── rules/
│   ├── sources/
│   └── examples/
├── technical/
│   ├── rules/
│   ├── sources/
│   └── examples/
├── eeat/
│   ├── rules/
│   ├── sources/
│   └── examples/
├── schema/
│   ├── rules/
│   ├── sources/
│   └── examples/
├── ctr/
│   ├── rules/
│   ├── sources/
│   └── examples/
├── internal_links/
│   └── rules/
├── images/
│   └── rules/
├── gbp/
│   └── rules/
├── validation/
│   └── checklists/        # Evaluation / gate checklists
└── experiments/           # Hypothesis and experiment records
```

### Naming conventions

| Asset        | Pattern              | Example                          |
| ------------ | -------------------- | -------------------------------- |
| Google rule  | `G-<NNN>.yaml`       | `knowledge/google/rules/G-001.yaml` |
| Google source| `GS-<NNN>.yaml`      | `knowledge/google/sources/GS-001.yaml` |
| Experiment   | `EXP-<id>.yaml`      | `knowledge/experiments/EXP-2026-001.yaml` |
| Evaluation   | `EVAL-<id>.yaml`     | `knowledge/validation/checklists/EVAL-....yaml` |

Domain prefixes will extend as new domains add rules (e.g. `T-` technical,
`E-` eeat).

## YAML rule schema

Every rule document is a single YAML file with **required top-level fields**:

| Field              | Type   | Taxonomy file        | Description |
| ------------------ | ------ | -------------------- | ----------- |
| `rule_id`          | string | —                    | Stable ID (`G-001`) |
| `uuid`             | uuid   | —                    | Immutable RFC 4122 identifier |
| `version`          | string | —                    | Semver of document content |
| `title`            | string | —                    | Short imperative title |
| `metadata`         | object | —                    | Domain, dates, authors, tags |
| `category`         | enum   | `categories.yaml`    | Rule category |
| `priority`         | enum   | `priorities.yaml`    | Remediation urgency |
| `confidence`       | enum   | `confidence.yaml`    | Evidence strength |
| `purpose`          | object | —                    | `summary` + `outcomes[]` |
| `implementation`   | object | —                    | `scope`, `requirements`, `steps`, `exceptions` |
| `validation`       | object | —                    | `methods`, `pass_criteria`, `fail_criteria` |
| `source`           | object | —                    | `primary` + optional `supporting[]` |
| `status`           | enum   | `rule_status.yaml`   | Lifecycle state |
| `last_reviewed`    | date   | —                    | ISO 8601 `YYYY-MM-DD` |
| `history`          | array  | —                    | Append-only changelog (newest first) |

### Google domain rules

Rules under `knowledge/google/rules/` **must** also include:

| Field               | Type   | Description |
| ------------------- | ------ | ----------- |
| `google_reference`  | object | Structured Search Central citation |

### Optional fields

| Field           | Type     | Description |
| --------------- | -------- | ----------- |
| `rule_type`     | enum     | `rule_types.yaml` — enforcement style |
| `engines`       | string[] | `engines.yaml` ids — scope loading |
| `replaces`      | string   | Superseded rule id |
| `related_rules` | string[] | Cross-references |

### Nested object shapes

```yaml
metadata:
  domain: string           # Required — matches knowledge/<domain>/
  created: string          # Required — YYYY-MM-DD
  updated: string          # Required — YYYY-MM-DD
  authors:                 # Required
    - name: string
      role: maintainer | reviewer | contributor
  tags: string[]           # Required, may be empty
  language: string         # Required — BCP 47 (e.g. en)

google_reference:          # Required for knowledge/google/rules/ only
  doc_id: string           # Search Central doc slug
  documentation_url: string
  section: string
  guideline_type: official | best_practice | spam_policy | quality
  applies_to: string[]     # e.g. web_search, news, images
  excerpts: string[]       # Optional verbatim quotes
  notes: string            # Optional

history:                   # Required — newest entry first
  - version: string
    date: string           # YYYY-MM-DD
    author: string
    action: created | updated | reviewed | activated | deprecated
    summary: string
    changes: string[]

purpose:
  summary: string          # Required
  outcomes: string[]       # Required, may be empty list

implementation:
  scope: string[]          # Required
  requirements:          # Required
    - id: string
      description: string
      notes: string        # Optional
  steps:                   # Required
    - order: integer
      action: string
  exceptions: string[]     # Required, may be empty

validation:
  methods:                 # Required
    - type: automated | manual
      description: string
  pass_criteria: string[]  # Required
  fail_criteria: string[]  # Required

source:
  primary:                 # Required
    title: string
    url: string
    accessed: string       # YYYY-MM-DD
  supporting:              # Optional
    - title: string
      url: string
      accessed: string
```

Authoritative blank schema: `knowledge/templates/rule_template.yaml`.

## How rules will be loaded (future)

Loaders are **not implemented in Phase 1**. The planned flow:

```
knowledge/
    taxonomy/*.yaml  ──► TaxonomyRegistry (in-memory enums + metadata)
    <domain>/rules/*.yaml ──► RuleCatalog (indexed by rule_id, domain, status)
         │
         ▼
    Engine bootstrap (future app/engines/)
         │
         ├── Filter: status == active
         ├── Filter: domain matches engine.domains
         ├── Filter: engines[] empty OR contains engine.id
         └── Validate: category, priority, confidence ids exist in taxonomy
```

1. **Discovery** — Walk `knowledge/<domain>/rules/` for `*.yaml` files.
2. **Parse** — Deserialize YAML into typed models (Pydantic in `app/schemas`).
3. **Validate** — Cross-check enum fields against `knowledge/taxonomy/`.
4. **Index** — Build in-memory catalogs keyed by `rule_id`, `category`, `engine`.
5. **Cache** — Reload on file change (dev) or at deploy (prod); DB sync is a later phase.

The FastAPI app remains unchanged until an explicit API phase; engines read from
the filesystem (or a packaged artifact) directly.

## Why YAML

| Benefit | Rationale |
| ------- | --------- |
| Human-readable | SEO SMEs can author and review rules without deploying code |
| Git-friendly | Diffs, blame, PR review, and rollback are first-class |
| Decoupled | Knowledge evolves independently of application releases |
| Structured enough | Nested objects express purpose, implementation, and validation |
| Loose enough | No migration required when adding optional metadata fields |
| Portable | Same files can feed docs, audits, CMS plugins, and engines |

JSON would be less author-friendly; a database-only model would block offline
review and slow iteration. YAML is the **source of truth** in Phase 1; the
database (when added) will mirror — not replace — these files.

## How future engines will consume rules

Engine contracts are declared in `knowledge/taxonomy/engines.yaml`. Each engine:

1. Declares **domains** it owns (e.g. `seo_audit` → `google`, `technical`).
2. Declares supported **rule_types** (e.g. `requirement`, `threshold`).
3. At runtime, requests `RuleCatalog.for_engine("seo_audit")`.
4. Maps `implementation.requirements` and `validation` blocks to **check
   functions** (automated) or **checklist items** (manual).
5. Respects `priority` for sort order and `confidence` for auto-enforcement
   thresholds.
6. Cites `source.primary.url` in audit reports for transparency.

Example: `G-001` binds to `seo_audit` and `content_engineering`. The SEO Audit
Engine would register title-tag checks from `validation.methods` where
`type: automated`; Content Engineering would use `purpose` and `implementation`
for brief generation — without duplicating knowledge in code.

Experiments (`knowledge/experiments/`) feed back into `confidence` on rules
when the experiment_runner engine completes a cycle.

## Authoring workflow

1. Copy `knowledge/templates/rule_template.yaml` to the target `rules/` folder.
2. Assign the next ID in sequence for that domain (`G-002` when ready — not yet).
3. Set taxonomy fields using ids from `knowledge/taxonomy/`.
4. Set `status: draft` until review; move to `active` after approval.
5. Update `last_reviewed` on every editorial change.
6. Add supporting `sources/` documents when multiple rules share one URL.

## Phase 1 scope boundary

| In scope | Out of scope |
| -------- | ------------ |
| Folder structure | FastAPI / API changes |
| Taxonomy YAML | Database tables |
| Templates | YAML loaders / parsers |
| `G-001` production rule | Engines |
| This documentation | AI agents, authentication |
