#!/usr/bin/env bash
set -euo pipefail
script_dir="$(dirname "$(realpath "${BASH_SOURCE[0]}")")"
state="${XDG_STATE_HOME:-$HOME/.local/state}/hypr/wallpaper"
repo_wallpapers="$script_dir/../../../../wallpapers"
candidates=("${WALLPAPER_DIR:-$repo_wallpapers/aesthetic-wallpapers}")
[[ -n "${WALLPAPER_DIR:-}" ]] || candidates+=("$HOME/Pictures/Wallpapers")
candidates+=("$repo_wallpapers" "$HOME/.config/hypr/wallpapers")
images=()
for directory in "${candidates[@]}"; do
  [[ -d "$directory" ]] || continue
  directory="$(realpath -- "$directory")"
  mapfile -d '' -t images < <(find "$directory" -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.webp' \) -print0)
  (( ${#images[@]} == 0 )) || break
done
if (( ${#images[@]} == 0 )); then
  images=("$script_dir/../wallpapers/default.svg")
fi
last="$(readlink -f "$state" 2>/dev/null || true)"
# Filter the previous image instead of retrying an unbounded random loop.
choices=()
for image in "${images[@]}"; do [[ "$image" == "$last" ]] || choices+=("$image"); done
(( ${#choices[@]} > 0 )) || choices=("${images[@]}")
index="$(shuf -i "0-$((${#choices[@]}-1))" -n 1)"
"$script_dir/set-wallpaper.sh" "${choices[index]}"
[[ "${1:-}" == --quiet ]] || notify-send -a hyprpaper -h string:x-dunst-stack-tag:wallpaper "Wallpaper" "$(basename "${choices[index]}")"
