# My Hyprland Dotfiles

Minimal, reproducible Arch Linux + Hyprland setup with modular configs and helper scripts.
Refactored for maintainability, fast startup, and GNU Stow compatibility.

## Preview

![Wofi application launcher centered on the Hyprland desktop](assets/wofi-preview.png)
*Wofi application launcher with Waybar.*

![btop system monitor running in Kitty on the Hyprland desktop](assets/btop-preview.png)
*btop in Kitty showing CPU, memory, and processes.*

The previews use `nord-shanghai.png` from the [D3Ext wallpaper gallery](https://github.com/D3Ext/aesthetic-wallpapers/blob/main/pages/Page8.md).

## What This Repo Manages

- Package manifests (`pacman` + AUR)
- Install/bootstrap scripts (Idempotent and safe)
- Hyprland, Waybar, Wofi, Kitty, Dunst, Cursor configs (Modularized)
- Shell setup (`zsh`, `eza`, `fzf`, `zoxide`, `fastfetch`) (Split into aliases, exports, options, plugins)
- Wallpaper curation and rotation scripts
- Systemd user services (Waybar, wallpaper, idle/lock integration, clipboard, battery, network and polkit)

## Repository Structure

- `configs/` symlinked to `~/.config` via stow (e.g. `configs/hypr/hypr` -> `~/.config/hypr`)
- `configs/home/` symlinked to `~` (for dotfiles like `.zshrc`)
- `configs/session/systemd/user/` session services and drop-ins
- `packages/` package lists used by install scripts
- `scripts/` bootstrap and utility scripts
- `wallpapers/` local wallpaper library (images ignored by git)

## Quick Start

```bash
git clone <your-repo-url> ~/my-dotfiles
cd ~/my-dotfiles
bash scripts/bootstrap.sh
```

## Key Scripts

- `scripts/bootstrap.sh` full system setup: packages + stow configs + shell setup.
- `scripts/install-packages.sh` install from `packages/pacman.txt` and `packages/aur.txt`
- `scripts/stow-configs.sh` securely link configs into your home directory (creates base dirs automatically).
- `scripts/setup-shell.sh` set default shell to zsh safely.
- `scripts/install-dev-tools.sh` install Docker/Node/Python/neovim + kickstart.nvim bootstrap.
- `scripts/import-dharmx-walls.sh` import curated wallpaper subsets.

## Codex sync

From a checkout at `~/my-dotfiles`, run `python3 scripts/sync-codex.py` with Python 3.11 or newer. It writes `codex/inventory.json` with user skill names, configured plugin and marketplace names, MCP server names, model defaults, and which commands from `packages/codex-tools.txt` are available. Add a command to that list when you adopt a new standalone CLI. Built-in and account-managed tools may be available even when absent from the local config.

To refresh the inventory every five minutes on Linux, run from the repo root:

```bash
systemctl --user link "$PWD/configs/session/systemd/user/codex-inventory.service"
systemctl --user enable --now "$PWD/configs/session/systemd/user/codex-inventory.timer"
systemctl --user start codex-inventory.service
systemctl --user list-timers codex-inventory.timer
```

The script only updates the local file when the inventory changes. Review the inventory before committing it, especially if you use private plugin or server names. Use `systemctl --user disable --now codex-inventory.timer` to stop the automatic refresh.

For file contents you want to keep in Git, use the existing Stow `home` package. Keep reviewed copies of your global instructions in `configs/home/.codex/AGENTS.md` and personal skills in `configs/home/.agents/skills/<name>/` or `configs/home/.codex/skills/<name>/`. Back up the original files, then preview the links with:

```bash
stow --simulate -v --no-folding --dir=configs --target="$HOME" home
```

Move existing files that conflict to your private backup before running the same command without `--simulate`. Leave Codex's live config and credentials in the home directory. On a new laptop, use the inventory to reinstall plugins, skills, and tools, then reconnect the accounts. Recreate MCP settings from their providers' setup instructions.

## Waybar

- **Weather:** Open-Meteo, every 10 minutes. Benguerir is the default; click to choose Benguerir, Casablanca, Agadir, or optional IP location. Offline failures show a clear fallback.
- **Idle Inhibitor:** The native presentation-mode button pauses automatic idle lock/sleep during meetings. Manual lock and suspend remain available.
- **Systemd Services:** One owner per daemon, tied to `graphical-session.target`. Hyprland 0.57 starts this target itself; UWSM also works. Waybar is started by `session-start.sh` after importing the new display environment, so `waybar.service` is intentionally **disabled** for early target startup. The hook clears a previous login’s start-limit failure. Systemd drop-in directories are deployed with Stow `--no-folding`.

## Wallpapers

### Import curated wallpapers

1. Edit categories in `wallpapers/sources/dharmx-categories.txt`
2. Import a small subset:

```bash
PER_CATEGORY=4 bash scripts/import-dharmx-walls.sh
```

### Set and rotate wallpapers

When `wallpapers/aesthetic-wallpapers/` contains images, the random wallpaper shortcut uses that local collection by default. Its source is the [D3Ext wallpaper gallery](https://github.com/D3Ext/aesthetic-wallpapers). Set `WALLPAPER_DIR` to use a different collection.

- Set a specific wallpaper:
  - `~/.config/hypr/scripts/set-wallpaper.sh /absolute/path/to/image.jpg`
- Set a random wallpaper:
  - `~/.config/hypr/scripts/set-random-wallpaper.sh`
- The wallpaper changes automatically every minute while Hyprpaper is running.
- Keybind:
  - `SUPER + SHIFT + W` picks a random wallpaper

## Notes

- Keep all changes in this repo, then run `scripts/stow-configs.sh`.
- Scripts are designed to be idempotent and run safely multiple times.


## October 2026 compatibility

Hyprland **0.57+** loads `configs/hypr/hypr/hyprland.lua` and the focused modules in `desktop/`. The `.conf` compositor files remain only for the pre-upgrade 0.56 session’s reload path. Edit Lua for future sessions. Hyprpaper, hypridle and hyprlock still use their own `.conf` format.

Apply new desktop links/theme settings with `bash scripts/setup-desktop.sh`. Log out and back in when ready to start the installed compositor version; a reload does not replace the running binary. The setup script never logs you out.

Useful shortcuts: `SUPER+H` help, `SUPER+CTRL+H` focus left, `SUPER+SHIFT+V` floating, `SUPER+F` maximize, `SUPER+SHIFT+F` fullscreen, `SUPER+S` scratch workspace, `SUPER+CTRL+arrows` resize, `SUPER+ALT+W` hide/show bar. The power menu confirms logout/reboot/shutdown.

Wallpaper selection lives at `~/.local/state/hypr/wallpaper`; changing it does not edit tracked config. Empty wallpaper libraries fall back to a bundled Mocha background. GTK uses native Adwaita dark; Qt 5/6 use their installed GTK3 theme plugins. No global DPI multiplier is applied. Kitty uses `remember_window_size no` so a previous maximized window is not restored by `SUPER+Return`; Hyprland still tiles normal terminals.

Shell credentials are loaded from the private machine-local file `~/.local/share/dotfiles/private-env.zsh`, outside the Stow tree. Never add credentials to the repository.

Validation: `python3 -m unittest discover -s tests -v` and `Hyprland --verify-config -c "$PWD/configs/hypr/hypr/hyprland.lua"`.

See the [full audit, versions, verification evidence and remaining manual checks](docs/audit/2026-11-02-hyprland.md).

## Credits

Waybar configuration in `configs/waybar/waybar/` (including `config.jsonc`, `style.css`, XML menus, and `scripts/`) comes from [Firstp1ck/Hyprland-Simple-Setup](https://github.com/Firstp1ck/Hyprland-Simple-Setup) (GPL-3.0). The modules and helpers have been adapted to this repository’s desktop stack.
