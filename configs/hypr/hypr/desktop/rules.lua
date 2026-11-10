-- Wofi is a normal Wayland window so the same rules cover apps and dmenu.
hl.window_rule({ name = "launcher", match = { class = "^(wofi)$" }, float = true, center = true })
hl.window_rule({ name = "audio-settings", match = { class = "^(org.pulseaudio.pavucontrol|pavucontrol)$" }, float = true, center = true, size = "800 560" })
hl.layer_rule({ name = "bar-blur", match = { namespace = "^waybar$" }, blur = true, ignore_alpha = 0.2 })
