#!/usr/bin/env bash
set -euo pipefail
[[ $# == 1 && -f "$1" ]] || { echo "Usage: $0 /path/to/image" >&2; exit 1; }
image="$(realpath -- "$1")"
# hyprpaper's IPC uses commas; newlines are not valid config values.
[[ "$image" != *','* && "$image" != *$'\n'* ]] || { echo "Unsupported comma/newline in image path" >&2; exit 1; }
state="${XDG_STATE_HOME:-$HOME/.local/state}/hypr"
mkdir -p "$state"
temporary="$(mktemp -d "$state/.wallpaper.XXXXXX")"
trap 'rm -rf -- "$temporary"' EXIT
ln -s -- "$image" "$temporary/wallpaper"
mv -Tf -- "$temporary/wallpaper" "$state/wallpaper"
# A stable path keeps the repository config unchanged and survives hotplug/restart.
if pgrep -u "$(id -u)" -x hyprpaper >/dev/null; then
  hyprctl hyprpaper wallpaper ", $image, cover" >/dev/null
  while IFS= read -r monitor; do
    hyprctl hyprpaper wallpaper "$monitor, $image, cover" >/dev/null
  done < <(hyprctl -j monitors | python3 -c 'import json,sys; print("\n".join(m["name"] for m in json.load(sys.stdin)))')
fi
