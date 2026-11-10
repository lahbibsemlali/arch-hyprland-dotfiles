-- Hyprland 0.57: Lua is the only supported configuration provider.
-- Resolve modules beside this file, including when validating the repo directly.
local directory = debug.getinfo(1, "S").source:sub(2):match("(.*/)")
package.path = directory .. "?.lua;" .. package.path
for _, module in ipairs({ "env", "monitors", "input", "appearance", "rules", "keybinds", "autostart" }) do
    require("desktop." .. module)
end
