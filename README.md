# LLM-Wiki skill

A Claude Code skill (`/wiki`) that turns any folder into a self-maintaining LLM-wiki: a compounding markdown knowledge base that an LLM builds, cross-links, and health-checks over time.

Built on three ideas:

- **[Karpathy's LLM-wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)** — immutable raw sources → LLM-maintained wiki pages → a schema file with editorial rules; kept alive by three operations: *ingest*, *query*, *lint*.
- **[OKF v0.1](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md)** — the wiki folder is an Open Knowledge Format bundle: markdown pages with YAML frontmatter, `index.md` catalogs, a `log.md` changelog.
- **[qmd](https://github.com/tobi/qmd)** — optional local search (BM25 / semantic / hybrid) for querying wikis too large to navigate via `index.md`.

## Install

```bash
./install.sh   # symlinks ./skill -> ~/.claude/skills/wiki
```

## Use

In any folder, inside Claude Code:

| Command | Does |
|---|---|
| `/wiki` | Initialize `./wiki/` — scans the folder, seeds first pages, asks what else to ingest |
| `/wiki ingest <path-or-url>` | Synthesize a new source into the wiki (updates existing pages, not just adds) |
| `/wiki query <question>` | Answer from the wiki with citations; file durable findings back as Synthesis pages |
| `/wiki lint` | Health check: broken links, orphans, OKF conformance, stale pages, contradictions |
| `/wiki status` | Page counts, last lint, staleness summary |

## How it stays healthy

- Every page records provenance in frontmatter: `sources: [{path, sha256}]`. Lint mechanically detects when a source changed after the page was synthesized.
- `skill/scripts/wiki_lint.py` (stdlib-only) does the deterministic checks; the model handles judgment (contradictions, merges, re-synthesis).
- Every initialized wiki is registered in `~/.claude/wiki/registry.md`; a launchd agent (`io.llm-wiki.weekly-lint`, installed on first init) runs headless Claude Code every Monday to lint all registered wikis. Remove it with `skill/scripts/install_weekly_lint.sh --uninstall`.

## Layout of a wiki

```
wiki/                 # OKF v0.1 bundle
├── index.md          # catalog (okf_version: "0.1")
├── log.md            # date-grouped changelog, newest first
├── CLAUDE.md         # schema: editorial rules for this wiki
├── entities/         # people, orgs, systems
├── concepts/         # thematic pages
├── syntheses/        # cross-topic analyses
└── references/       # captured copies of external sources
```

Raw sources in the parent folder are referenced in place (never modified); only external material is copied into `references/`.
