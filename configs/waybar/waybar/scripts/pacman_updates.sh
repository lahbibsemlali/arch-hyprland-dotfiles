#!/usr/bin/env bash
set -euo pipefail
# Each output has a module instance. Share a locked cache to avoid concurrent
# pacman database refreshes and return the same count on both bars.
cache="${XDG_CACHE_HOME:-$HOME/.cache}/waybar"
mkdir -p "$cache"
exec 9>"$cache/updates.lock"
flock -w 20 9 || exit 1
if [[ -f "$cache/updates.count" ]]; then
  age=$(( $(date +%s) - $(stat -c %Y "$cache/updates.count") ))
  value="$(<"$cache/updates.count")"
  if (( age >= 0 && age < 3600 )) && [[ "$value" =~ ^[0-9]+$ ]]; then
    printf '%s\n' "$value"
    exit 0
  fi
fi
status=0
updates="$(checkupdates 2>/dev/null)" || status=$?
case "$status" in
  0) count="$(printf '%s\n' "$updates" | awk 'NF { count++ } END { print count+0 }')" ;;
  2) count=0 ;; # checkupdates documents 2 as "no updates"
  *) printf 'Update check unavailable\n' >&2; exit "$status" ;;
esac
printf '%s\n' "$count" > "$cache/updates.count"
printf '%s\n' "$count"
