#!/usr/bin/env bash
# Compatibility entry point; keep a single dependency manifest for the desktop.
set -euo pipefail
exec bash "$(dirname "${BASH_SOURCE[0]}")/install-packages.sh"
