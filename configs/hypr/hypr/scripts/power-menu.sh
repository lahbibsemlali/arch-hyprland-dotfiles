#!/usr/bin/env bash
set -euo pipefail
choice="$(printf 'Lock\nSuspend\nLog out\nReboot\nPower off\n' | wofi --dmenu --prompt Session --width 360 --height 300)" || exit 0
case "$choice" in
  Lock) action=lock ;; Suspend) action=suspend ;; 'Log out') action=logout ;;
  Reboot) action=reboot ;; 'Power off') action=shutdown ;; *) exit 0 ;;
esac
exec "$HOME/.config/waybar/scripts/power_action.sh" "$action"
