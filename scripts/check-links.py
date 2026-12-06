#!/usr/bin/env python3
"""Check the internal links and anchors of a built site.

    hugo --minify -d public && python3 scripts/check-links.py public

Every href and src that points inside the site must reach a file, and a
#fragment must name an id on that page. External links are not followed.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        for key in ("href", "src"):
            if a.get(key) and tag in ("a", "img", "link", "script"):
                self.links.append(a[key])


def target(root, base, page, link):
    """The file a link reaches, or None when it leaves the site."""
    u = urlsplit(link)
    if u.scheme or u.netloc or link.startswith(("mailto:", "tel:", "javascript:", "data:")):
        return None, u.fragment
    path = unquote(u.path)
    if not path:
        return page, u.fragment
    if path.startswith("/"):
        if not path.startswith(base):
            return None, u.fragment
        path = path[len(base):]
        dest = root / path.lstrip("/")
    else:
        dest = (page.parent / path).resolve()
    if dest.is_dir() or path.endswith("/"):
        dest = dest / "index.html"
    return dest, u.fragment


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
    base = sys.argv[2] if len(sys.argv) > 2 else "/"
    parsed, problems = {}, []

    def load(path):
        if path not in parsed:
            p = Page()
            p.feed(path.read_text(errors="replace"))
            parsed[path] = p
        return parsed[path]

    for page in sorted(root.rglob("*.html")):
        for link in load(page).links:
            dest, fragment = target(root, base, page, link)
            if dest is None:
                continue
            if not dest.exists():
                problems.append(f"{page.relative_to(root)}: {link} reaches no file")
            elif fragment and dest.suffix == ".html" and fragment not in load(dest).ids:
                problems.append(f"{page.relative_to(root)}: {link} names no such heading")
    for line in problems:
        print(line)
    print(f"link check: {len(parsed)} pages, {len(problems)} problems")
    return 1 if problems else 0


sys.exit(main())
