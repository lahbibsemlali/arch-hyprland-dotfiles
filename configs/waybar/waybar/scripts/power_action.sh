#!/usr/bin/env bash
set -euo pipefail
action="${1:-}"
case "$action" in
  lock) exec loginctl lock-session ;;
  suspend) exec systemctl suspend ;; # hypridle waits for session-lock acquisition
  shutdown|reboot|logout)
    choice="$(printf 'Cancel\nConfirm\n' | wofi --dmenu --prompt "$action" --width 360 --height 180)" || exit 0
    [[ "$choice" == Confirm ]] || exit 0
    case "$action" in
      shutdown) exec systemctl poweroff ;;
      reboot) exec systemctl reboot ;;
      logout)
        if systemctl --user is-active --quiet wayland-session@hyprland.desktop.target; then
          exec uwsm stop
        fi
        if hyprctl version | head -1 | grep -q '0\.5[0-6]\.'; then
          exec hyprctl dispatch exit
        fi
        exec hyprctl dispatch 'hl.dsp.exit()'
        ;;
    esac ;;
  *) echo "Usage: $0 {lock|suspend|shutdown|reboot|logout}" >&2; exit 1 ;;
esac
