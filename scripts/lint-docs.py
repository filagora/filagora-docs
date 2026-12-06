#!/usr/bin/env python3
"""Checks the pages of the docs site against the writing standard
(content/docs/contributing/writing-docs.md).

  python3 scripts/lint-docs.py            # every package's mounted docs/ and the hand-written pages
  python3 scripts/lint-docs.py PATH...    # only these files or folders

Mounted docs come from `hugo config mounts` (so the pinned module versions, or
the sibling checkouts with DOCS_LOCAL=1). Generated pages (README and changelog
landing pages) are not checked: their layout is enforced in the packages by the
README layout check of filagora-shared.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPES = {"concept", "how-to", "reference"}
HAND_WRITTEN = ["content/docs/concepts", "content/docs/getting-started", "content/docs/contributing", "content/guide"]


def mounted_dirs():
    out = subprocess.run(["bash", str(ROOT / "scripts/hugo.sh"), "config", "mounts"],
                         capture_output=True, text=True, check=True).stdout
    dec, i, dirs = json.JSONDecoder(), 0, []
    while i < len(out):
        while i < len(out) and out[i].isspace():
            i += 1
        if i >= len(out):
            break
        if out[i] != "{":
            # Module download progress ("go: downloading ...") can precede the JSON.
            i = out.find("\n", i) + 1 or len(out)
            continue
        mod, i = dec.raw_decode(out, i)
        path = mod.get("path", "")
        if path.startswith("github.com/filagora/") and not path.endswith("/filagora-docs"):
            d = Path(mod["dir"]) / "docs"
            if d.is_dir():
                dirs.append((path.rsplit("/", 1)[1], d))
    return dirs


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    fm = {}
    for line in m.group(1).splitlines():
        k = re.match(r"([A-Za-z_]+):\s*(.*)$", line)
        if k:
            fm[k.group(1)] = k.group(2).strip().strip("\"'")
    return fm, text[m.end():]


def lint(path, label, mounted):
    errs = []
    name = path.name
    text = path.read_text(encoding="utf-8")
    if mounted and name == "_index.md":
        errs.append("no _index.md in a package's docs/: its README is the landing page")
    elif not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*\.md", name) and name != "_index.md":
        errs.append("file name must be lowercase words joined by hyphens")
    fm, body = front_matter(text)
    if fm is None:
        return [f"{label}: no front matter (title, weight, description, doc_type)"] + [f"{label}: {e}" for e in errs]
    title, desc = fm.get("title", ""), fm.get("description", "")
    if not title:
        errs.append("front matter: title is required")
    elif len(title) > 60 or title.endswith("."):
        errs.append("front matter: title is at most 60 characters and has no trailing full stop")
    if not re.fullmatch(r"-?\d+", fm.get("weight", "")):
        errs.append("front matter: weight must be an integer")
    if not desc:
        errs.append("front matter: description is required (one sentence)")
    elif len(desc) > 160 or not desc.endswith("."):
        errs.append("front matter: description is one sentence of at most 160 characters, ending with a full stop")
    if fm.get("doc_type") not in TYPES:
        errs.append("front matter: doc_type must be one of " + ", ".join(sorted(TYPES)))
    in_code, last, h2 = False, 1, []
    for n, line in enumerate(body.splitlines(), 1):
        if line.lstrip().startswith("```"):
            if not in_code and not line.strip()[3:].strip():
                errs.append(f"body line {n}: code fence needs a language (use text for plain output)")
            in_code = not in_code
            continue
        if in_code:
            continue
        h = re.match(r"(#{1,6}) +(.+)", line)
        if h:
            level = len(h.group(1))
            if level == 1:
                errs.append(f"body line {n}: no H1, the title is the page heading")
            elif level > 4 or level > last + 1:
                errs.append(f"body line {n}: heading levels go down one at a time and stop at ####")
            if level == 2:
                h2.append(h.group(2).strip())
            last = level
        if re.search(r"\b(TODO|FIXME)\b", line):
            errs.append(f"body line {n}: no TODO or FIXME in published pages")
        for target in re.findall(r"\]\(([^)\s]+)", line):
            if re.match(r"(https?://|mailto:|#|\{\{<)", target):  # {{< relref ... >}} is checked by Hugo
                continue
            if not target.startswith(("/docs/", "/guide/")):
                errs.append(f"body line {n}: link {target} must be a full URL or start with /docs/ or /guide/")
    if fm.get("doc_type") == "how-to":
        for need in ("Before you start", "Steps"):
            if need not in h2:
                errs.append(f"how-to pages need a '## {need}' section")
    return [f"{label}: {e}" for e in errs]


def main():
    args = [Path(a).resolve() for a in sys.argv[1:]]
    targets = []  # (file, label, mounted)
    if args:
        for a in args:
            files = sorted(a.rglob("*.md")) if a.is_dir() else [a]
            targets += [(f, str(f), "/docs/" in str(f) and "content" not in f.parts) for f in files]
    else:
        for repo, d in mounted_dirs():
            targets += [(f, f"{repo}/{f.relative_to(d.parent)}", True) for f in sorted(d.rglob("*.md"))]
        for sub in HAND_WRITTEN:
            targets += [(f, str(f.relative_to(ROOT)), False) for f in sorted((ROOT / sub).rglob("*.md"))
                        if f.name != "_index.md"]
    problems = [p for f, label, mounted in targets for p in lint(f, label, mounted)]
    print("\n".join(problems) if problems else f"docs lint: {len(targets)} pages, no problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
