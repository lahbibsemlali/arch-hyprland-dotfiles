# Screenshot-triggered session loss — 4 November 2026

## Observed

At 09:17:54 the active Hyprland 0.57.0 session disappeared immediately after the user pressed SUPER+Print, before slurp's selection crosshair appeared. Its log ends during normal input processing. No new compositor crash report or core dump was produced. `start-hyprland` logged `Couldn't waitpid for hyprland: No child processes` and `Hyprland exit not-cleanly, restarting`, then restarted PID 655606 with `--safe-mode`.

The old 0.56.2 report supplied by the user is dated September 24 and describes a separate failure to initialize a seat/display during startup. It is not evidence for this screenshot incident. Hyprpaper's SIGSEGV and hypridle's abort at 09:17 followed the Wayland connection loss and do not establish the original compositor failure's cause.

## Likely cause and mitigation

The recovered 0.57 compositor was running `SCHED_RR|SCHED_RESET_ON_FORK`, priority 1, with `RLIMIT_RTTIME` 150000 us soft / 200000 us hard. These settings, the missing core/report, truncated log and watchdog message match the [upstream real-time scheduling failure report](https://github.com/hyprwm/Hyprland/discussions/16648), including its Intel observations. A slow main-thread graphics/kernel operation can pass the hard limit before the soft-limit signal handler can run. This is a strong match, not a traced proof that SIGKILL caused this particular incident.

Applied the documented supported mitigation: `hl.env("HYPRLAND_NO_RT", "1")` in `desktop/env.lua`. Demoted the live compositor with `chrt -o -R -p 0 <PID>`, preserving reset-on-fork. Verified `SCHED_OTHER|SCHED_RESET_ON_FORK`, priority 0. No kernel/driver flags or package changes were made.

## Recovery

Restored the user's profile inside the existing safe-mode process by replacing only its temporary `/run/user/1000/hypr/<instance>/recoverycfg.lua` with a loader for `~/.config/hypr/hyprland.lua`, then reloading. This preserves newly opened applications. The process retains its `--safe-mode` launch argument, but now runs the saved profile: 70 bindings, both physical outputs at 125%, and no config errors. The next normal login loads the profile directly.

Private pre-edit config, original temporary recovery config, launcher output and the previous compositor log are preserved under `.local-backups/20261104-092732-screenshot-crash/`. Existing user edits, including the newly added keybinding popup, were retained.

## Verification

- Installed Hyprland parser: `config ok`; 13 script/deployment regressions passed.
- Isolated 0.57 compositor with normal scheduling: three valid PNG captures, plus slurp's `selection` layer appearing/cancelling; compositor survived and all test processes were stopped.
- Real desktop after mitigation: slurp appeared and was cancelled automatically; a 64×32 capture returned a valid PNG; original compositor PID 655606 remained unchanged and both monitor scales stayed 1.25.
- Session daemons were checked/refreshed against the recovered compositor environment.

A short successful test cannot establish long-term compositor stability or prove the precise underlying kernel call. No deliberate repeat of the crash under real-time scheduling was attempted on the working desktop. Hyprland 0.57.1 was released November 3, but its published fixes do not establish that this real-time problem is fixed; the installed version remains 0.57.0.
