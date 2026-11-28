#!/usr/bin/env sh
cd "${XDG_CONFIG_HOME:-$HOME/.config}/wofi" || exit 1

# Rofimoji's Wofi selector can return an empty selection on Escape.
emoji=$(rofimoji --selector wofi --action print --prompt 'Search emoji · Enter to copy' \
    --selector-args='--style=emoji.css --width=600 --height=440 --matching=multi-contains --no-custom-entry --define=line_wrap=word --define=single_click=true') || exit "$?"

[ -n "$emoji" ] || exit 0
printf '%s' "$emoji" | wl-copy
