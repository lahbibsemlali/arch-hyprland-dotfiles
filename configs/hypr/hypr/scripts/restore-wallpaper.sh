#!/usr/bin/env bash
set -euo pipefail
state="${XDG_STATE_HOME:-$HOME/.local/state}/hypr/wallpaper"
[[ ! -f "$state" ]] || exit 0
exec "$(dirname "$(realpath "${BASH_SOURCE[0]}")")/set-random-wallpaper.sh" --quiet
