#!/usr/bin/env python3
"""Mechanical OKF bundle checks for the /wiki skill.

Usage: python3 wiki_lint.py <bundle-dir> [--quiet]

Prints JSON:
  {"bundle": ..., "pages": N, "ok": bool, "counts": {check: n}, "problems": [
      {"file": "concepts/foo.md", "check": "stale-source", "detail": "..."}]}

--quiet prints only {"pages", "ok", "counts"}.

Stdlib only. The frontmatter parser covers the subset emitted by
references/templates.md: scalars, inline lists [a, b], block lists of scalars,
and block lists of {key: value} dicts (used by `sources:`). It is not a full
YAML parser; pages needing more should still parse for the fields checked here.
"""

import hashlib
import json
import os
import re
import sys

RESERVED = {"index.md", "log.md"}
ORPHAN_EXEMPT = {"CLAUDE.md"}  # schema file; not a content page
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
KV_RE = re.compile(r"([A-Za-z_][\w-]*):\s*(.*)$")
TS_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?)?$"
)


def strip_quotes(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_value(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [strip_quotes(x) for x in inner.split(",") if x.strip()] if inner else []
    return strip_quotes(v)


def parse_frontmatter(text):
    """Return (dict, body_offset_ok) or (None, error_string)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, "no frontmatter block"
    fm = {}
    key = None
    for i, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            return fm, None
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        stripped = line.strip()
        if indent == 0:
            m = KV_RE.match(stripped)
            if not m:
                return None, "unparseable frontmatter line %d: %r" % (i, stripped)
            key, val = m.group(1), m.group(2).strip()
            fm[key] = [] if val == "" else parse_value(val)
        else:
            if key is None:
                return None, "indented frontmatter line %d without a key" % i
            if not isinstance(fm.get(key), list):
                fm[key] = []
            if stripped.startswith("- "):
                item = stripped[2:].strip()
                m = KV_RE.match(item)
                if m:
                    fm[key].append({m.group(1): strip_quotes(m.group(2))})
                else:
                    fm[key].append(strip_quotes(item))
            else:
                m = KV_RE.match(stripped)
                if m and fm[key] and isinstance(fm[key][-1], dict):
                    fm[key][-1][m.group(1)] = strip_quotes(m.group(2))
    return None, "unterminated frontmatter block"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_link(target):
    """Strip anchors/queries; return None for external or intra-page links."""
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return None
    return target.split("#", 1)[0].split("?", 1)[0] or None


def main():
    args = [a for a in sys.argv[1:] if a != "--quiet"]
    quiet = "--quiet" in sys.argv
    if len(args) != 1 or not os.path.isdir(args[0]):
        sys.stderr.write(__doc__)
        sys.exit(2)
    root = os.path.abspath(args[0])

    problems = []

    def add(relfile, check, detail):
        problems.append({"file": relfile, "check": check, "detail": detail})

    md_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                md_files.append(os.path.join(dirpath, fn))

    texts, fms = {}, {}
    for path in md_files:
        rel = os.path.relpath(path, root)
        with open(path, encoding="utf-8", errors="replace") as f:
            texts[rel] = f.read()

    pages = [r for r in texts if os.path.basename(r) not in RESERVED]
    indexes = [r for r in texts if os.path.basename(r) == "index.md"]

    # 1. Frontmatter conformance for concept documents
    for rel in pages:
        fm, err = parse_frontmatter(texts[rel])
        fms[rel] = fm
        if err:
            add(rel, "frontmatter", err)
            continue
        if not str(fm.get("type", "")).strip():
            add(rel, "frontmatter", "missing or empty required field 'type'")
        ts = fm.get("timestamp")
        if not ts:
            add(rel, "timestamp", "missing recommended field 'timestamp'")
        elif not TS_RE.match(str(ts)):
            add(rel, "timestamp", "not ISO 8601: %r" % ts)

    # 2. index.md rules: no frontmatter, except okf_version-only at bundle root
    for rel in indexes:
        fm, err = parse_frontmatter(texts[rel])
        if fm is None:
            continue  # no frontmatter — fine
        if rel == "index.md" and set(fm) <= {"okf_version"}:
            continue
        add(rel, "index-frontmatter",
            "index.md must not have frontmatter (root may declare only okf_version)")

    # 3. Links: broken targets + inbound map for orphan/index checks
    inbound = {rel: set() for rel in texts}
    indexed = set()
    for rel, text in texts.items():
        body = text
        fm_end = None
        if text.startswith("---"):
            m = re.search(r"\n---\s*\n", text)
            if m:
                fm_end = m.end()
                body = text[fm_end:]
        for target in LINK_RE.findall(body):
            t = norm_link(target)
            if t is None:
                continue
            if t.startswith("/"):
                resolved = os.path.normpath(os.path.join(root, t.lstrip("/")))
            else:
                resolved = os.path.normpath(
                    os.path.join(root, os.path.dirname(rel), t))
            if not os.path.exists(resolved):
                add(rel, "broken-link", target)
                continue
            tr = os.path.relpath(resolved, root)
            if tr in inbound and tr != rel:
                inbound[tr].add(rel)
                if os.path.basename(rel) == "index.md":
                    indexed.add(tr)

    # 4. Orphans and unindexed pages
    for rel in pages:
        base = os.path.basename(rel)
        if base in ORPHAN_EXEMPT:
            continue
        if not inbound[rel]:
            add(rel, "orphan", "no inbound links from any page or index.md")
        elif rel not in indexed:
            add(rel, "unindexed", "not listed in any index.md")

    # 5. Source provenance: existence + hash staleness
    for rel in pages:
        fm = fms.get(rel)
        if not fm:
            continue
        srcs = fm.get("sources")
        if not isinstance(srcs, list):
            continue
        for s in srcs:
            if not isinstance(s, dict) or "path" not in s:
                continue
            p = s["path"]
            resolved = (os.path.normpath(os.path.join(root, p.lstrip("/")))
                        if p.startswith("/")
                        else os.path.normpath(os.path.join(root, p)))
            if not os.path.exists(resolved):
                add(rel, "missing-source", p)
            elif s.get("sha256") and os.path.isfile(resolved):
                if sha256_file(resolved) != s["sha256"]:
                    add(rel, "stale-source", "%s changed since synthesis" % p)

    counts = {}
    for p in problems:
        counts[p["check"]] = counts.get(p["check"], 0) + 1
    out = {"bundle": root, "pages": len(pages), "ok": not problems,
           "counts": counts}
    if not quiet:
        out["problems"] = problems
    print(json.dumps(out, indent=2))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
