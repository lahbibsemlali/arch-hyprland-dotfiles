-- Let GTK/Electron select their native Wayland backends. No global DPI override:
-- monitor scaling already supplies the scale, including mixed-DPI displays.
-- Hyprland 0.57 can be killed by its 200 ms real-time CPU limit during a
-- graphics/monitor stall, without a crash report. Use normal scheduling.
-- https://github.com/hyprwm/Hyprland/discussions/16648
hl.env("HYPRLAND_NO_RT", "1")
hl.env("XCURSOR_THEME", "Adwaita")
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")
hl.env("QT_QPA_PLATFORM", "wayland;xcb")
-- Both installed Qt versions ship the GTK3 platform theme plugin.
hl.env("QT_QPA_PLATFORMTHEME", "gtk3")
