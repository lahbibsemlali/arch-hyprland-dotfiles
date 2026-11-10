#!/usr/bin/env bash
# Apply the repository's desktop links and native dark-theme preferences.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
config="${XDG_CONFIG_HOME:-$HOME/.config}"
mkdir -p "$config"

# This setting predates repository ownership on the original machine.
portal="$config/xdg-desktop-portal/hyprland-portals.conf"
if [[ -f "$portal" && ! -L "$portal" ]]; then
  backup="${XDG_STATE_HOME:-$HOME/.local/state}/dotfiles/backups/$(date +%Y%m%d-%H%M%S)"
  mkdir -p -m 700 "$backup"
  mv -- "$portal" "$backup/hyprland-portals.conf"
fi
stow --dir="$root/configs" --target="$config" --restow hypr waybar wofi dunst kitty gtk portal
# The user manager ignores symlinked drop-in directories. Link their files,
# keeping systemd/user/*.service.d as real directories.
stow --dir="$root/configs" --target="$config" --no-folding --restow session

gsettings set org.gnome.desktop.interface color-scheme prefer-dark
gsettings set org.gnome.desktop.interface gtk-theme Adwaita-dark
gsettings set org.gnome.desktop.interface icon-theme Adwaita
gsettings set org.gnome.desktop.interface cursor-theme Adwaita
gsettings set org.gnome.desktop.interface cursor-size 24
gsettings set org.gnome.desktop.interface font-name 'Noto Sans 10'

systemctl --user daemon-reload
# The compositor's start event starts these, and PartOf stops them at logout.
# Do not enable XDG autostarts as a second owner.
systemctl --user disable waybar.service
echo 'Desktop linked. Log out and back in to run the installed Hyprland 0.57 Lua configuration.'
