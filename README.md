# Filagora docs

Developer documentation for the [Filagora](https://github.com/filagora) packages, built with
[Hugo](https://gohugo.io) and the [Hextra](https://imfing.github.io/hextra/) theme.

With [DDEV](https://ddev.readthedocs.io), nothing else is needed:

```bash
ddev start
ddev serve           # https://filagora-docs.ddev.site:1313/
```

Or install the tools yourself. Needs Hugo **extended** 0.160.1+ and Go 1.24+ (no Node or Sass: Hextra ships its compiled CSS); see
[This documentation site](content/docs/contributing/docs-site.md).

```bash
hugo server
```

Concept, user-guide and contributing pages are hand-written under `content/docs/`. The package and
tooling pages are generated from each package's README on every build (not committed on
`master`). To preview them locally:

```bash
bash scripts/sync-packages.sh        # sibling checkouts; SYNC_SOURCE=github fetches releases
```

See [This documentation site](content/docs/contributing/docs-site.md) for versioning and
publishing. Do not add private hostnames, IP addresses or personal email addresses: CI runs a
leak scan.

## Licence

MIT. See [LICENSE](LICENSE).
