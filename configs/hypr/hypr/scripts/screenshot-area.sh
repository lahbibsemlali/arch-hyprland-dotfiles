#!/usr/bin/env bash
set -euo pipefail
# Do not allocate a temporary image until the selection is accepted.
geometry="$(slurp)" || exit 0
[[ -n "$geometry" ]] || exit 0
image="$(mktemp --suffix=.png)"
trap 'rm -f -- "$image"' EXIT
grim -g "$geometry" "$image"
choice="$(printf 'Copy\nSave\nCopy + Save\n' | wofi --dmenu --prompt Screenshot)" || exit 0
case "$choice" in
  Copy) wl-copy --type image/png < "$image" ;;
  Save|"Copy + Save")
    directory="$(xdg-user-dir PICTURES 2>/dev/null || printf '%s' "$HOME/Pictures")/Screenshots"
    mkdir -p "$directory"
    file="$directory/shot-$(date +%Y%m%d-%H%M%S-%N).png"
    [[ "$choice" != "Copy + Save" ]] || wl-copy --type image/png < "$image"
    cp -- "$image" "$file"
    ;;
  *) exit 0 ;;
esac
notify-send -a screenshot -t 2000 "Screenshot" "$choice complete"
