# Hyprland modernization implementation plan

**Goal:** Repair and modernize this installed Arch desktop for the October 2026 stable Hyprland release, preserving Catppuccin Mocha and the existing workflow.

**Architecture:** Native execution in the current checkout is necessary because live configuration symlinks point here and pre-existing edits must be retained. Do not commit, restart the compositor, suspend, or log out. Keep the running 0.56.2 session compatible until the user starts the installed 0.57.0 binary.

**Tech stack:** Hyprland 0.57.0 Lua, hyprpaper 0.8.4, hypridle 0.1.8, hyprlock 0.9.6, Waybar 0.15.0, Wofi 1.5.3, Dunst 1.13.2, Kitty 0.49.2, zsh 5.9.2.

**Spec:** User's full audit request in this session. Backup: `.local-backups/20261102-162715`.

## Tasks

- [x] Inventory repository/live settings, package versions, IPC, services, fonts, GPU, monitor geometry and official references. Back up all existing changes before modifications.
- [x] Reproduce script failures with isolated tests: cancellation, update-check status 2, offline weather, wallpaper state persistence.
- [x] Migrate compositor configuration into focused Lua modules; validate using installed Hyprland. Preserve English/Arabic, monitor scaling, workspace launch assignments, and current help shortcut. Leave legacy files only for the existing process's reload path, clearly marked for retirement.
- [x] Repair wallpaper, clipboard, screenshot, audio/brightness and update helpers. Use session-owned systemd services; retain lock-before-suspend and honor idle inhibitors.
- [x] Repair Waybar formats/actions and use its native idle inhibitor. Harmonize Catppuccin colors, readable opacity, spacing and states across the bar, Wofi, Dunst, lock screen and Kitty. Use installed GTK/Qt theme integration.
- [x] Apply live links/theme/services reversibly, reload the running compositor's compatible config, restart desktop daemons, inspect logs and capture bar/launcher UI. Avoid destructive power/lock actions during automated QA.
- [x] Run syntax, config, script regression, systemd, dependency/path and runtime checks. Review connected code with Ponytail, fix findings, write an evidence-based audit report and recovery instructions.

## Review focus

- Canceling a picker must preserve the clipboard and remove temporary screenshots.
- Network loss must produce valid weather JSON; zero package updates is a successful empty result.
- Wallpaper changes must survive restart/hotplug without rewriting tracked configuration.
- A single daemon owner must survive normal startup and UWSM without duplicate processes.
- Suspend must wait for session-lock acquisition; real unlock/resume requires human testing.

## Evidence / progress

- Baseline `Hyprland --verify-config -c .../hyprland.conf`: fails with `unexpected symbol near '#'` because 0.57 only accepts Lua.
- Running compositor 0.56.2 has no config errors, uses the legacy manager, and cannot evaluate Lua. It must be restarted by the user to run 0.57.
- No Context7 version-specific 0.57 snapshot was listed. Use official tagged source, installed 0.57 examples/stubs and actual parser results as the version authority.
- Native checkout execution follows the user's instruction to actually fix the live dotfiles; no new worktree or review approval gate is required for these authorized reversible edits.

- Final evidence: 10 regression tests pass; 41 shell and 4 Python syntax checks pass; Kitty config loader and user-unit verification pass; no live config errors or failed user units. Nested 0.57 runtime loaded 69 unique binds and exercised workspace/floating/fullscreen plus lock rendering. All test compositor/locker/bar/client processes stopped.
- Follow-up user preference: Benguerir default weather, with Casablanca/Agadir city picker; actual city forecast succeeds directly and from a temporary user service.
- Remaining external gates are documented in the audit: user-controlled logout/login, physical lock/sleep/browser-flow testing, and sudo-authenticated installation of four optional thumbnail libraries. These do not block applying the repaired configuration.

- Independent Superpowers/Ponytail final review: no confirmed important regressions; all 10 tests independently passed.
