#!/usr/bin/env bash
# Optional external-monitor DDC/CI helper. Laptop keys use brightnessctl instead.
set -euo pipefail
command -v ddcutil >/dev/null || { notify-send "Monitor brightness" "Install ddcutil and configure I2C access first"; exit 1; }
args=()
[[ -z "${BUS1:-}" ]] || args+=(--bus "$BUS1")
case "${1:-}" in
  '') exec ddcutil "${args[@]}" getvcp 10 --terse ;;
  +[0-9]*|-[0-9]*)
    [[ "$1" =~ ^[+-][0-9]{1,3}$ ]] || exit 1
    exec ddcutil "${args[@]}" setvcp 10 "${1:0:1}" "${1:1}" ;;
  *) [[ "$1" =~ ^[0-9]{1,3}$ ]] && (( 10#$1 <= 100 )) || exit 1
     exec ddcutil "${args[@]}" setvcp 10 "$1" ;;
esac
