# SAIKB Research Layer

Evidence and research artifacts that **inform** rules but are not rules themselves.
Use this layer for deep references, study summaries, patent notes, and experiment
write-ups before they are distilled into `knowledge/<domain>/rules/`.

| Folder | `domain` value | Purpose |
| ------ | -------------- | ------- |
| `google/` | `google` | Google publications, Search Central analyses |
| `ai/` | `ai` | AI visibility, LLM retrieval, citation research |
| `academic/` | `academic` | Peer-reviewed papers, theses, formal studies |
| `patents/` | `patents` | Patent filings and claims |
| `industry/` | `industry` | Vendor research, conference decks, reports |
| `experiments/` | `experiments` | Raw experiment designs, results, post-mortems |

## Relationship to `knowledge/`

```
research/<domain>/...        ──► evidence gathering & synthesis
        │
        ▼
knowledge/<domain>/rules/    ──► actionable rules (e.g. G-001)
knowledge/<domain>/sources/  ──► canonical citations shared by rules
knowledge/experiments/       ──► governed experiment registry (EXP-*)
```

Link research to rules via `applicable_rules: ["G-001"]`.

## Authoring

1. Copy `templates/findings_template.yaml` to `research/<domain>/`.
2. Assign ID `RES-<PREFIX>-<NNN>` (e.g. `RES-GOOGLE-001`).
3. Set `domain` to match the parent folder.
4. Set `review_status: draft` until `reviewed_by` approves.
5. Map completed research to rules in `applicable_rules`.

Full schema: [docs/SAIKB.md](../docs/SAIKB.md#research-document-schema).
