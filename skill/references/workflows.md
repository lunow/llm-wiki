# Workflows: Ingest, Query, Lint

Shared rules from SKILL.md apply throughout (bundle-absolute links, index/log upkeep, entity resolution, immutable sources).

## Ingest

Input: a path or URL. Goal: the wiki gets *smarter*, not just bigger — a good ingest updates several existing pages, not only adds one.

1. **Acquire.**
   - Path inside the parent folder → read in place; it will be referenced via `sources` with `../…` paths.
   - Path outside the parent folder, or a URL → capture into `wiki/references/<slug>.md` as a Source page (template in `templates.md`); fetch URLs with WebFetch/curl. Non-markdown files: copy the file itself into `references/`.
2. **Read the source fully.** List the entities and concepts it mentions.
3. **Entity resolution.** For each, find existing pages: `qmd search` if available, else grep filenames + `index.md` + page titles. Map aliases to canonical pages.
4. **Synthesize.** Update existing pages first — integrate new facts, don't append raw quotes. Create new Entity/Concept pages only for genuinely new topics. On every touched page: add/refresh the `sources` entry (`path` + current `sha256`), update `timestamp`, keep `description` accurate.
5. **Contradictions.** When the new source conflicts with an existing claim, don't silently overwrite: record both with the `> ⚠️ Conflict:` convention and links to both sources. Newer primary sources may supersede — then note the supersession instead.
6. **Cross-link** every touched page to related pages (bundle-absolute). New pages must be linked from at least `index.md` plus one related page.
7. **Bookkeeping.** Update `index.md` entries (add new, sync changed descriptions); append `**Ingest** <source> — <pages created/updated>` to `log.md`; run `qmd update` if available.

## Query

Input: a question. Answer from the *wiki*, falling back to raw sources only for gaps (and note the gap).

1. **Retrieve.**
   - qmd on PATH and wiki has >~30 pages: `qmd query "<question>"` (hybrid + rerank); `qmd search` for cheap keyword passes.
   - Otherwise: read bundle-root `index.md`, follow relevant links, grep across `wiki/**/*.md`.
2. **Synthesize the answer** with citations: wiki pages by bundle path, plus original sources where it matters.
3. **Check staleness of what you used**: if a cited page's `sources` hash no longer matches the file on disk, say so and prefer the current source content.
4. **File it back.** If the answer produced a durable cross-topic insight not already on a page, offer to save it as a Synthesis page (then do Ingest-style bookkeeping: index, log, qmd update).

## Lint (health check)

Run from the parent folder; bundle at `./wiki`. Also invoked weekly for every registered wiki by the `io.llm-wiki.weekly-lint` launchd job (`scripts/weekly_lint.sh`).

1. **Mechanical pass:** `python3 <skill-dir>/scripts/wiki_lint.py wiki` → JSON of problems:
   `frontmatter` (missing/unparseable/no `type`), `broken-link`, `orphan`, `unindexed`, `index-frontmatter`, `stale-source` (hash mismatch), `missing-source` (referenced path gone), `timestamp`.
2. **Auto-fix the safe ones**, in order:
   - `frontmatter` / `timestamp`: add or repair fields from the page's own content.
   - `broken-link`: if the target exists elsewhere in the bundle (moved/renamed), repoint; else remove the link, keeping the text.
   - `unindexed`: add the page to the right `index.md` section with its `description`.
   - `orphan`: link it from the most related page, or — if it's a near-duplicate — merge into the canonical page and repoint inbound links.
3. **Stale pages** (`stale-source`): re-read the changed source, update the page's claims to match, refresh `sha256` and `timestamp`. If a source is gone (`missing-source`): note it on the page (`> ⚠️ Source removed:`), keep the claims but mark them unverified.
4. **Judgment pass** (bounded — only pages flagged above plus any touched in the last week per `log.md`): contradictions between pages, claims superseded by newer sources, `description` drift vs. content, missing obvious cross-references.
5. **Bookkeeping:** append `**Lint** <n> problems found, <m> fixed — <one-line summary>` to `log.md`; update the wiki's `Last lint` date in `~/.claude/wiki/registry.md`; `qmd update` if available. If problems remain that need a human (contradictions with no clear winner), list them at the top of the lint summary for the user.
