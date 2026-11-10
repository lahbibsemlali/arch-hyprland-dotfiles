-- Catppuccin Mocha. Applications control translucency so text is never faded twice.
hl.config({
    general = {
        gaps_in = 2, gaps_out = 4, border_size = 1,
        col = { active_border = "rgba(89b4faee)", inactive_border = "rgba(45475aaa)" },
        resize_on_border = true, allow_tearing = false, layout = "dwindle",
        snap = { enabled = true, monitor_gap = 20, window_gap = 20 },
    },
    dwindle = { force_split = 2, preserve_split = true },
    decoration = {
        rounding = 12, rounding_power = 2,
        active_opacity = 1, inactive_opacity = 1,
        shadow = { enabled = true, range = 8, render_power = 3, color = "rgba(11111b88)" },
        blur = { enabled = true, size = 3, passes = 1, xray = false, popups = false },
    },
    animations = { enabled = true },
})

hl.curve("desktopEase", { type = "bezier", points = { { 0.23, 1 }, { 0.32, 1 } } })
hl.animation({ leaf = "global", enabled = true, speed = 3, bezier = "desktopEase" })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 3, bezier = "desktopEase", style = "popin 95%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 2, bezier = "desktopEase", style = "popin 95%" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 2, bezier = "desktopEase", style = "fade" })
hl.animation({ leaf = "layers", enabled = true, speed = 2, bezier = "desktopEase", style = "fade" })
