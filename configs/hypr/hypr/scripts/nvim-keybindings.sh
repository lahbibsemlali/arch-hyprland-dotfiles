#!/usr/bin/env bash
set -euo pipefail
# Installed as hypr/scripts/nvim-keybindings.sh, including through stowed symlinks.
script_dir=$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")
exec /usr/bin/python3 "$script_dir/../keybindings-popup/app.py" "$@"
