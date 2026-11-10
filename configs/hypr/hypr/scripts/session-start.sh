#!/usr/bin/env bash
set -euo pipefail
# Import only display/theme variables, never the shell's entire environment.
dbus-update-activation-environment --systemd WAYLAND_DISPLAY DISPLAY \
  XDG_CURRENT_DESKTOP XDG_SESSION_TYPE XDG_SESSION_DESKTOP \
  HYPRLAND_INSTANCE_SIGNATURE XCURSOR_THEME XCURSOR_SIZE HYPRCURSOR_SIZE \
  QT_QPA_PLATFORM QT_QPA_PLATFORMTHEME
# A bar from the previous display can fail during logout and hit systemd's
# start limit. Recover it only after importing this login's display environment.
if systemctl --user is-failed --quiet waybar.service; then
  systemctl --user reset-failed waybar.service
fi
# Hyprland 0.57 (or UWSM) owns graphical-session.target; do not replace it.
systemctl --user start waybar.service dunst.service hyprpaper.service hypridle.service \
  hypr-clipboard-text.service hypr-clipboard-image.service hypr-battery-guard.service \
  hypr-polkit.service hypr-network-applet.service
