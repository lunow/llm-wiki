---
name: wiki
description: Create and maintain an LLM-wiki — a self-maintaining markdown knowledge base (OKF bundle) in a `wiki/` folder inside the current directory. Use for /wiki, "create a wiki here", "llm-wiki", or to ingest sources into, query, lint/health-check, or show status of an existing wiki.
---

# LLM-Wiki

An LLM-wiki turns a folder into a compounding knowledge base with three layers:

1. **Raw sources** — the parent folder's files plus external documents. Immutable: read them, never edit them.
2. **Wiki** — the `wiki/` folder: LLM-maintained markdown pages, an OKF v0.1 bundle.
3. **Schema** — `wiki/CLAUDE.md`: the editorial rules for that specific wiki.

Three operations keep it alive: **ingest** (synthesize a source into the pages), **query** (answer from the pages), **lint** (health check). A weekly cron job lints every registered wiki.

## Dispatch

Parse the argument after `/wiki`:

| Argument | Mode |
|---|---|
| *(none)* or `init` | Init (or Status if `./wiki/` already exists) |
| `ingest <path-or-url>` | Ingest — see `references/workflows.md` § Ingest |
| `query <question>` | Query — see `references/workflows.md` § Query |
| `lint` or `health` | Lint — see `references/workflows.md` § Lint |
| `status` | Status (below) |

Read `references/workflows.md` before running ingest, query, or lint. Read `references/okf.md` and `references/templates.md` before writing any wiki page.

## Rules that apply in every mode

- Every page is an OKF concept document: YAML frontmatter with `type` (required), `title`, `description`, `tags`, `timestamp`, plus a `sources:` list carrying `path` + `sha256` provenance. Formats in `references/templates.md`.
- `sources[].path` entries are resolved **from the bundle root** (`wiki/`), so parent-folder files look like `../README.md`.
- Cross-links between pages use bundle-absolute form: `[QMD](/concepts/qmd.md)`.
- Any change to pages also updates the relevant `index.md` and appends a `log.md` entry (newest date first).
- Do entity resolution before creating a page: search existing pages (qmd or grep + `index.md`) so one topic never gets two near-duplicate pages.
- Never modify raw sources; never delete a page without replacing inbound links.
- If `qmd` is on PATH, run `qmd update` after changing pages.

## Mode: Init

Run in the folder that should get a wiki (the "parent folder"). If `./wiki/` already exists, show Status instead and offer ingest/lint.

1. **Create the bundle** in `./wiki/`: `index.md` (with `okf_version: "0.1"` frontmatter), `log.md`, `CLAUDE.md` (schema file), and empty `entities/`, `concepts/`, `syntheses/`, `references/` directories. Use the templates in `references/templates.md` verbatim as starting points.
2. **Scan the parent folder.** Skip `wiki/`, dotfiles/dot-dirs, binaries, and dependency/build dirs (`node_modules`, `dist`, `venv`, `.git`, …). Read the meaningful documents and code entry points. Seed the first pages: typically one Concept page per major topic and Entity pages for people/organizations/systems that recur. Every seeded page gets `sources` entries with `sha256` hashes (`shasum -a 256 <file>`).
3. **Ask the user** (AskUserQuestion or plain question) which additional documents, folders, or URLs to ingest, and whether any topics deserve emphasis. Run the Ingest workflow for each answer.
4. **qmd setup.** If `qmd` is on PATH: register the wiki as a collection (`qmd collection add ./wiki --name <parent-folder-name>-wiki`). If not: offer once to install (`npm install -g @tobilu/qmd`); a decline is fine — record the choice in `wiki/CLAUDE.md` so future sessions don't re-ask. Semantic embeddings (`qmd embed`, ~2GB model download) are opt-in; mention, don't push.
5. **Register the wiki** in `~/.claude/wiki/registry.md` (create file from the Registry template in `references/templates.md` if missing; add a row with absolute wiki path, init date, last-lint date).
6. **Ensure the weekly health-check job exists.** If `~/Library/LaunchAgents/io.llm-wiki.weekly-lint.plist` is missing, run `bash <skill-dir>/scripts/install_weekly_lint.sh` (idempotent). It installs a launchd agent that runs `claude -p` every Monday 09:17 to lint all registered wikis via `scripts/weekly_lint.sh`. One global job — never one per wiki. (Do not use CronCreate — those jobs are session-only and don't survive.)
7. **Log it.** Append a `**Creation**` entry to `wiki/log.md` summarizing seeded pages and registered collections.

## Mode: Status

Report: page counts per type (from frontmatter), total pages, last three `log.md` entries, last lint date (registry), count of stale pages (`python3 <skill-dir>/scripts/wiki_lint.py wiki --quiet`), and whether qmd and the weekly launchd job are set up.
