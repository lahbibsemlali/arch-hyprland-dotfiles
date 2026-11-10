#!/usr/bin/env bash
set -euo pipefail
# Keep the user's mirrors and require package-manager review/confirmation.
if command -v yay >/dev/null 2>&1; then
  exec yay -Syu
elif command -v paru >/dev/null 2>&1; then
  exec paru -Syu
else
  exec sudo pacman -Syu
fi
