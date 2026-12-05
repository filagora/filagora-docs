#!/usr/bin/env bash
# Runs hugo from the repository root, whatever the current directory.
#   bash scripts/hugo.sh server
set -euo pipefail
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec hugo "$@"
