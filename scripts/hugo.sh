#!/usr/bin/env bash
# Runs hugo from the repository root, whatever the current directory.
#   bash scripts/hugo.sh server
#
# Each public package's docs/ folder is mounted by Hugo Modules from the
# package's default branch (see module.imports in hugo.yaml). To preview edits
# you have not pushed yet, point the modules at the sibling checkouts:
#   DOCS_LOCAL=1 bash scripts/hugo.sh server
# PACKAGES_DIR (default: the directory holding this repository) is where the
# checkouts are. Nothing about this reaches the repository: it only sets
# HUGO_MODULE_REPLACEMENTS for this one run.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [ "${DOCS_LOCAL:-}" = 1 ]; then
  packages_dir="${PACKAGES_DIR:-$(cd "$root/.." && pwd)}"
  replacements=""
  for repo in $(grep -o 'github.com/filagora/filagora-[a-z-]*' hugo.yaml | sort -u | sed 's|.*/||'); do
    [ "$repo" = filagora-docs ] && continue
    [ -d "$packages_dir/$repo" ] || continue
    replacements="${replacements:+$replacements,}github.com/filagora/$repo -> $packages_dir/$repo"
  done
  export HUGO_MODULE_REPLACEMENTS="$replacements"
fi
exec hugo "$@"
