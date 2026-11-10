#!/usr/bin/env bash
set -euo pipefail
command -v timeshift >/dev/null || { notify-send "Snapshot" "Timeshift is not installed"; exit 1; }
exec pkexec timeshift --create --comments "Manual snapshot"
