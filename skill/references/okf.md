# OKF v0.1 — condensed conformance rules

The `wiki/` folder is an Open Knowledge Format bundle (spec: GoogleCloudPlatform/knowledge-catalog `okf/SPEC.md`). Summary of what this skill must uphold.

## Bundle

- A directory tree of markdown files; subdirectories allowed at any depth.
- Reserved filenames: `index.md` and `log.md`. Everything else ending in `.md` is a **concept document**.
- Distributable as a git repo, tarball, or subdirectory of a larger repo — keep it self-contained (external material copied into `references/`).

## Concept documents

Two parts: a YAML frontmatter block delimited by `---`, then a free-form markdown body.

Frontmatter fields:

| Field | Status | Meaning |
|---|---|---|
| `type` | **required, non-empty** | Kind of concept, e.g. `Entity`, `Concept`, `Synthesis`, `Source`, `Wiki Schema`. No central registry — descriptive values, consumers tolerate unknown ones. |
| `title` | recommended | Human-readable display name |
| `description` | recommended | Single-sentence summary (reused by index.md entries) |
| `resource` | recommended | URI of the underlying asset (file path or URL the page is about) |
| `tags` | recommended | YAML list, cross-cutting categorization |
| `timestamp` | recommended | ISO 8601 datetime of last *meaningful* change |
| custom keys | allowed | This skill uses `sources:` (list of `{path, sha256}`) for provenance. Consumers must preserve unknown fields. |

Body conventions — three headings with defined meaning, use when applicable:
- `# Schema` — structured description of an asset's columns/fields
- `# Examples` — concrete usage examples
- `# Citations` — numbered external sources: `[1] [Title](URL)`

## Links

- **Bundle-absolute** (preferred for cross-references): start with `/`, resolved from bundle root — `[QMD](/concepts/qmd.md)`. Stable when the linking page moves.
- **Relative**: normal markdown relative paths.
- A link from page A to page B asserts a relationship; the *kind* of relationship lives in surrounding prose, not the link. Consumers treat links as untyped directed edges and tolerate broken ones — but this skill's lint repairs them.

## index.md (reserved)

- **No frontmatter** — exception: the bundle-root `index.md` may declare `okf_version: "0.1"` (and nothing else) in frontmatter.
- Enumerates directory contents as grouped sections; each entry is a relative link plus the target's `description`. Purpose: progressive disclosure — browse without opening pages.
- Any directory may have one; the bundle root should.

## log.md (reserved)

- Optional at any level; this skill always maintains the bundle-root one.
- Flat entries grouped by date, **newest first**, dates as `## YYYY-MM-DD`.
- Entries start with a bold operation word: `**Creation**`, `**Ingest**`, `**Update**`, `**Lint**`.

## Conformance (what lint enforces)

1. Every non-reserved `.md` file has parseable YAML frontmatter.
2. Every frontmatter block has a non-empty `type`.
3. Reserved files follow the structures above.

Consumption stays permissive: never reject a bundle over missing optional fields, unknown types, unknown keys, or broken links — flag and fix, don't refuse.
