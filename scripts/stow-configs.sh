#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CONFIGS_DIR="${REPO_ROOT}/configs"

if ! command -v stow >/dev/null 2>&1; then
  echo "GNU stow is required. Install it first (pacman -S stow)."
  exit 1
fi

if [[ ! -d "${CONFIGS_DIR}" ]]; then
  echo "Missing configs directory: ${CONFIGS_DIR}"
  exit 1
fi

# Ensure base directories exist before stowing
mkdir -p "${HOME}/.config"
mkdir -p "${HOME}/.local/bin"

cd "${CONFIGS_DIR}"
for dir in */; do
  pkg="${dir%/}"
  if [[ "${pkg}" == "home" ]]; then
    echo "Linking ${pkg} into ${HOME}"
    stow -v -R --ignore='\.bak(\..*)?$' -t "${HOME}" "${pkg}"
  elif [[ "${pkg}" == "session" ]]; then
    echo "Linking ${pkg} into ~/.config without folding systemd drop-in directories"
    stow -v -R --no-folding -t "${HOME}/.config" "${pkg}"
  else
    echo "Linking ${pkg} into ~/.config"
    stow -v -R -t "${HOME}/.config" "${pkg}"
  fi
done

echo "Config symlinks updated."
