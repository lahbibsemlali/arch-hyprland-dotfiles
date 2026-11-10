#!/usr/bin/env bash
set -euo pipefail
# Cancellation is a successful no-op; never pipe empty input into wl-copy.
selection="$(cliphist list | wofi --dmenu --prompt "Clipboard" --width 720 --height 420)" || exit 0
[[ -n "$selection" ]] || exit 0
printf '%s\n' "$selection" | cliphist decode | wl-copy
notify-send -a clipboard -t 1200 "Clipboard" "Copied selection"
