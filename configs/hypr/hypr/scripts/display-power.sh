#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in on) action=enable ;; off) action=disable ;; *) exit 1 ;; esac
# The running 0.56 session uses legacy dispatchers; 0.57 uses Lua expressions.
if hyprctl version | head -1 | grep -q '0\.5[0-6]\.'; then
  exec hyprctl dispatch dpms "$1"
fi
exec hyprctl dispatch "hl.dsp.dpms({action='$action'})"
