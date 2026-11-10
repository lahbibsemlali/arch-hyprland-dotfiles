hl.on("hyprland.start", function()
    -- 0.57 starts its own graphical-session target. Services have one owner.
    hl.exec_cmd('"$HOME/.config/hypr/scripts/session-start.sh"')
    hl.exec_cmd("kitty", { workspace = "1 silent" })
    hl.exec_cmd("google-chrome-stable", { workspace = "2 silent" })
end)
