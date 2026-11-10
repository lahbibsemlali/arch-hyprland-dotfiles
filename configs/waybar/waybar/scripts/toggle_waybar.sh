#!/usr/bin/env sh
# Waybar handles visibility in-process; no replacement bars or stale PID files.
exec pkill -USR1 -u "$(id -u)" -x waybar
