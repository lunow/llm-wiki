# Page templates

All timestamps ISO 8601. `sources[].path` is resolved from the **bundle root** (`wiki/`), so parent-folder files are `../<file>`. Compute hashes with `shasum -a 256 <file> | cut -d' ' -f1`.

## Entity page — `entities/<kebab-name>.md`

People, organizations, products, systems, datasets. One page per real-world thing; resolve aliases to one canonical name before creating.

```markdown
---
type: Entity
title: Andrej Karpathy
description: AI researcher; author of the LLM-wiki pattern this wiki follows.
tags: [person, ai-research]
timestamp: 2026-07-24T09:00:00Z
sources:
  - path: ../notes/llm-wiki.md
    sha256: abc123…
---

One-paragraph summary of who/what this is and why it matters to this wiki.

## Relationships

- Authored the [LLM-wiki pattern](/concepts/llm-wiki-pattern.md).

## Notes

Facts with attribution. Flag conflicts inline:
> ⚠️ Conflict: source A says X ([ref](/references/a.md)), source B says Y ([ref](/references/b.md)).
```

## Concept page — `concepts/<kebab-topic>.md`

Thematic topics, ideas, mechanisms.

```markdown
---
type: Concept
title: Reciprocal Rank Fusion
description: Method qmd uses to merge keyword and vector search rankings.
tags: [search, ranking]
timestamp: 2026-07-24T09:00:00Z
sources:
  - path: ../docs/search.md
    sha256: abc123…
---

Explanation synthesized across sources — not a copy of any one of them.

# Examples

(when applicable)

# Citations

[1] [Original paper](https://example.com/rrf)
```

## Synthesis page — `syntheses/<kebab-question>.md`

Cross-topic analyses, usually filed from a query whose answer was worth keeping.

```markdown
---
type: Synthesis
title: How search quality changed across releases
description: Timeline of retrieval-quality decisions, synthesized from release notes and design docs.
tags: [search, history]
timestamp: 2026-07-24T09:00:00Z
sources:
  - path: /concepts/reciprocal-rank-fusion.md
    sha256: abc123…
  - path: ../CHANGELOG.md
    sha256: def456…
---

The analysis. Cite wiki pages with bundle-absolute links and raw sources via `sources`.
```

## Source page — `references/<slug>.md`

Captured copy of an **external** source (URL content, or a document from outside the parent folder). The frontmatter wrapper keeps the copy OKF-conformant; the body below the marker is the captured content, verbatim.

```markdown
---
type: Source
title: QMD readme
description: Captured copy of the qmd project README.
resource: https://github.com/tobi/qmd
tags: [captured]
timestamp: 2026-07-24T09:00:00Z
---

Captured 2026-07-24 from https://github.com/tobi/qmd. Content below is verbatim; do not edit.

---

<captured content>
```

Non-markdown externals (PDFs, images) are copied as-is into `references/` and referenced via `resource:`/`sources:` from the pages that use them.

## Bundle root `index.md`

```markdown
---
okf_version: "0.1"
---

# <Parent folder name> wiki

One-line purpose of this wiki.

## Entities

- [Andrej Karpathy](entities/andrej-karpathy.md) — AI researcher; author of the LLM-wiki pattern this wiki follows.

## Concepts

- [Reciprocal Rank Fusion](concepts/reciprocal-rank-fusion.md) — Method qmd uses to merge keyword and vector search rankings.

## Syntheses

## References
```

Entry descriptions are copied from each page's `description` frontmatter — keep them in sync. Subdirectory `index.md` files (add once a directory holds ~10+ pages) have **no frontmatter**.

## Bundle root `log.md`

```markdown
# Log

## 2026-07-24

- **Creation** Initialized wiki from parent folder scan — seeded 4 concept pages, 2 entity pages.
- **Ingest** https://example.com/doc — created /references/doc.md, updated 3 pages.
```

Newest date first; append new entries under today's `## YYYY-MM-DD` heading (create it if missing).

## `wiki/CLAUDE.md` (schema layer)

```markdown
---
type: Wiki Schema
title: Wiki schema and editorial rules
description: Rules any agent must follow when editing this wiki.
timestamp: 2026-07-24T09:00:00Z
---

# Wiki schema

This folder is an LLM-wiki (OKF v0.1 bundle) maintained by the `/wiki` skill.

- Raw sources live in the parent folder and are immutable; external captures live in `references/`.
- Page types: Entity (`entities/`), Concept (`concepts/`), Synthesis (`syntheses/`), Source (`references/`).
- Naming: kebab-case filenames, canonical entity names, one page per topic.
- Every edit: update frontmatter `timestamp`, keep `sources` hashes current, update `index.md`, append to `log.md`.
- Cross-links are bundle-absolute (`/concepts/foo.md`).
- qmd: <collection name, or "declined — do not re-ask">.

## Emphasis

<topics the user asked to emphasize, if any>
```

## Registry — `~/.claude/wiki/registry.md`

```markdown
# LLM-Wiki registry

Maintained by the /wiki skill; read weekly by the `io.llm-wiki.weekly-lint` launchd job.

| Wiki (absolute path) | Initialized | Last lint |
|---|---|---|
| /Users/me/Projects/foo/wiki | 2026-07-24 | 2026-07-24 |
```
