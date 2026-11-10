local scripts = '"' .. (os.getenv("XDG_CONFIG_HOME") or os.getenv("HOME") .. "/.config") .. '/hypr/scripts/'
local function exec(key, command, description, options)
    options = options or {}
    options.description = description
    hl.bind(key, hl.dsp.exec_cmd(command), options)
end
local function script(key, file, args, description, options)
    exec(key, scripts .. file .. '"' .. (args or ""), description, options)
end

exec("SUPER + Return", "kitty", "Terminal")
exec("SUPER + B", "google-chrome-stable", "Browser")
exec("SUPER + E", "thunar", "Files")
hl.bind("SUPER + Q", hl.dsp.window.close(), { description = "Close window" })
script("SUPER + SHIFT + E", "power-menu.sh", "", "Power and session menu")
exec("CTRL + ALT + L", "loginctl lock-session", "Lock screen")
exec("SUPER + SPACE", "wofi --show drun", "Applications")
exec("SUPER + ALT + B", '"$HOME/.config/waybar/scripts/bluetooth_wofi.sh"', "Bluetooth menu")
script("SUPER + SHIFT + SPACE", "toggle-kb-layout.sh", "", "Switch English / Arabic")
script("SUPER + V", "clipboard.sh", "", "Clipboard history")
exec("SUPER + PERIOD", "rofimoji --selector wofi --action type --clipboarder wl-copy", "Emoji picker")
script("SUPER + H", "help-menu.sh", "", "Keybinding help")
script("SUPER + ALT + N", "nvim-keybindings.sh", "", "Neovim keybindings")
script("SUPER + SHIFT + W", "set-random-wallpaper.sh", "", "Random wallpaper")
script("SUPER + Print", "screenshot-area.sh", "", "Screenshot selection")
script("Print", "screenshot-area.sh", "", "Screenshot selection")
exec("SUPER + ALT + W", '"$HOME/.config/waybar/scripts/toggle_waybar.sh"', "Show / hide bar")
hl.bind("SUPER + F", hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" }), { description = "Maximize window" })
hl.bind("SUPER + SHIFT + F", hl.dsp.window.fullscreen({ mode = "fullscreen", action = "toggle" }), { description = "Fullscreen window" })
hl.bind("SUPER + SHIFT + V", hl.dsp.window.float({ action = "toggle" }), { description = "Toggle floating" })
hl.bind("SUPER + S", hl.dsp.workspace.toggle_special("scratch"), { description = "Show scratch workspace" })
hl.bind("SUPER + SHIFT + S", hl.dsp.window.move({ workspace = "special:scratch", follow = false }), { description = "Move window to scratch workspace" })
hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- Keep SUPER+H as help and the existing CTRL+H focus shortcut.
for key, direction in pairs({ ["CTRL + H"] = "left", L = "right", K = "up", J = "down", left = "left", right = "right", up = "up", down = "down" }) do
    hl.bind("SUPER + " .. key, hl.dsp.focus({ direction = direction }), { description = "Focus " .. direction })
end
for key, direction in pairs({ H = "left", L = "right", K = "up", J = "down" }) do
    hl.bind("SUPER + SHIFT + " .. key, hl.dsp.window.move({ direction = direction }), { description = "Move window " .. direction })
end
for i = 1, 10 do
    hl.bind("SUPER + " .. i % 10, hl.dsp.focus({ workspace = i }), { description = "Workspace " .. i })
    hl.bind("SUPER + SHIFT + " .. i % 10, hl.dsp.window.move({ workspace = i, follow = true }), { description = "Move to workspace " .. i })
end
for key, delta in pairs({ left = { -40, 0 }, right = { 40, 0 }, up = { 0, -40 }, down = { 0, 40 } }) do
    hl.bind("SUPER + CTRL + " .. key, hl.dsp.window.resize({ x = delta[1], y = delta[2], relative = true }), { repeating = true, description = "Resize " .. key })
end
for key, action in pairs({ XF86AudioRaiseVolume = "up", XF86AudioLowerVolume = "down", XF86AudioMute = "mute", XF86AudioMicMute = "micmute" }) do
    script(key, "volume.sh", " " .. action, "Audio " .. action, { locked = true, repeating = action == "up" or action == "down" })
end
for key, action in pairs({ XF86MonBrightnessUp = "up", XF86MonBrightnessDown = "down" }) do
    script(key, "brightness.sh", " " .. action, "Brightness " .. action, { locked = true, repeating = true })
end
for key, action in pairs({ XF86AudioPlay = "play-pause", XF86AudioPause = "play-pause", XF86AudioNext = "next", XF86AudioPrev = "previous" }) do
    exec(key, "playerctl " .. action, "Media " .. action, { locked = true })
end
