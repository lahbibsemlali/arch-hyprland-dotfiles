#!/usr/bin/env bash
set -euo pipefail
hyprctl binds -j | python3 -c '
import json,sys
rows=[]
for bind in json.load(sys.stdin):
    mask=bind.get("modmask",0)
    mods=[name for bit,name in [(64,"SUPER"),(4,"CTRL"),(8,"ALT"),(1,"SHIFT")] if mask & bit]
    key=bind.get("key") or "code:"+str(bind.get("keycode",0))
    action=bind.get("description") or (bind.get("dispatcher", "")+" "+str(bind.get("arg", "")))
    rows.append(" + ".join(mods+[key])+"  →  "+action)
print("\n".join(sorted(set(rows))))
' | wofi --dmenu --prompt "Keybindings" --width 900 --height 500 >/dev/null || true
