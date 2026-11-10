#!/usr/bin/env python3
"""Use the shared Wayland keybinding menu, without Tk/XWayland or log files."""
import os
os.execv(os.path.expanduser("~/.config/hypr/scripts/help-menu.sh"), ["help-menu.sh"])
