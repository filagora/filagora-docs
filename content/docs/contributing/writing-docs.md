---
title: Writing documentation
weight: 25
description: The page types, front matter and rules every page on this site follows, and the check that enforces them.
doc_type: reference
---

Every page on this site, whichever repository it lives in, follows the same standard, so the documentation reads as one book. A script checks it in CI; this page is the rulebook.

## Where a page lives

| What | Where | Shows up at |
| --- | --- | --- |
| A package's guides | `docs/` in that package's repository | `/docs/packages/<name>/` |
| The demo, skeleton and shared workflows | `docs/` in their repositories | `/docs/tooling/<name>/` |
| The support site | `docs/` in `filagora-zencart-site` | `/docs/site/` |
| Concepts, getting started, contributing | `content/docs/` here | `/docs/...` |
| The user guide | `content/guide/` here, and `docs/guide/` in the repository that owns the behaviour | `/guide/` |

A package's README is its landing page and is not edited here. Do not add `_index.md` to a package's `docs/`.

## Three page types

Pick one and say so in `doc_type`. A page that tries to be two things should be two pages.

| `doc_type` | For | Shape |
| --- | --- | --- |
| `concept` | Understanding: how something works and why | Prose; an opening paragraph, then sections |
| `how-to` | Doing: one task from start to finish | `## Before you start`, `## Steps` (a numbered list), `## Check it worked` |
| `reference` | Looking up: lists, options, commands, tables | Short intro, then tables and lists |

Copy the matching file from the `archetypes/` folder of [filagora-docs](https://github.com/filagora/filagora-docs/tree/master/archetypes) to start a page.

## Front matter

All four keys are required.

```yaml
---
title: Add a new block type
weight: 10
description: Register a CMS block type that editors can place on a page.
doc_type: how-to
---
```

- `title`: sentence case, at most 60 characters, no trailing full stop. It is the page heading, so the body has no `#` heading.
- `weight`: an integer; lower numbers sort first within the folder.
- `description`: one sentence, at most 160 characters, ending with a full stop. It appears in search results and link previews.
- `doc_type`: `concept`, `how-to` or `reference`.

## Writing rules

- **File names** are lowercase words joined by hyphens: `register-a-block-type.md`.
- **Headings** start at `##` and go down one level at a time, to `####` at most. Use sentence case.
- **Code blocks** always name a language (`php`, `bash`, `yaml`, `json`, `blade`), or `text` for plain output.
- **Links** to other pages on this site are site-absolute: `/docs/packages/cms/` or `/guide/`, never `../`. Links elsewhere are full URLs. Link to code on GitHub with a full URL.
- **Voice**: second person ("you"), present tense, active voice, short sentences. Name the thing you mean instead of "it" or "this".
- **Terms**: use the product names as the packages' READMEs do (Filagora Core, Filament, Laravel), and write a command or class name in code font every time.
- **No unfinished-work markers** (the capitalised to-do and fix-me words) in published pages.
- **Public means public**: never put a host name, address, token or real person's data in a page or a screenshot. CI runs a leak scan.

## The user guide

Pages under `/guide/` are for people who use the support site, not for developers. Use `how-to` and `concept` types only, keep code and package names out, describe what the reader sees on screen, and take screenshots from seeded demo data.

## The check

```bash
python3 scripts/lint-docs.py                  # every mounted docs/ folder and the hand-written pages
DOCS_LOCAL=1 python3 scripts/lint-docs.py     # the sibling checkouts instead of the pinned commits
python3 scripts/lint-docs.py docs/            # only the files you are writing
```

CI runs the first form on every pull request here and fails the build on any problem. A package's own pull request does not run it yet: a broken page shows up when the pull request that moves the pinned module versions fails, so fix the page in the package and then move the pin.

### The link check

After a build, `scripts/check-links.py` follows every internal link and `#heading` anchor in the built site, so a renamed page or heading that something still points at fails the build:

```bash
hugo --minify -d public
python3 scripts/check-links.py public /
```

The second argument is the site's base path (`/` locally and in CI). External links are not followed.
