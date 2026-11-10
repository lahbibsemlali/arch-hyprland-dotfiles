# Neovim keybindings

Open: **Super + Alt + N** · Close: **q** · Search: **/**

## Keys (leader = Space)

| Keys | Action |
|---|---|
| ff / fg / fr / fb / fG | Files / grep / recent / buffers / Git files |
| fs / fS / fR / fd / fi | File symbols / workspace symbols / references / definitions / implementations |
| fx / fc / fk / fh | Diagnostics / commands / keymaps / help |
| e | File explorer (`g?` for explorer help) |
| lr or cr / ca / co / cf | Rename / code action / organize imports / format |
| lp / li | Select Python / show interpreter |
| gd / K / Space lk | Definition / hover / signature help |
| xx / xd / xq / [d / ]d | Diagnostics / float / quickfix / previous / next |
| gp / gs / gr / gb / gd | Preview / stage / reset hunk / blame / index diff |
| gS / gB / gc / gg / gG | Stage buffer / toggle blame / commits / optional Lazygit / Git status |
| [h / ]h | Previous / next Git hunk |
| db / dB / dc | Breakpoint / conditional breakpoint / launch or continue |
| do / di / dO / dt / dr | Step over / into / out / terminate / restart |
| du / de / dn | Debug UI / inspect expression / debug nearest pytest |
| tn / tf / ta / tl / td | Test nearest / file / project / last / debug nearest |
| to / ts / tS | Test output / summary / stop |
| bn / bp / bd | Next / previous / close buffer (unsaved changes protected) |
| ot or Ctrl-/ | Toggle floating terminal |
| Esc Esc (terminal) | Return to editor mode |
| uf | Toggle format-on-save |

Completion: Ctrl-Space opens, Ctrl-n/p selects, Ctrl-y accepts, Tab/Shift-Tab move
through snippets. Enter retains its normal behavior. Python snippets: def, test,
main. Surround: saiw) adds parentheses around word; sd' deletes quotes; sr)' swaps.
Press Space and wait for WhichKey. Terminal Ctrl-/ transmission varies by emulator;
Space ot is the reliable alternative. Debug UI includes watches, scopes and stack.


## Standard editing and navigation

- `gd`: definition; `K`: hover documentation.
- `[d` / `]d`: previous / next diagnostic.
- `[h` / `]h`: previous / next Git hunk.
- `gcc`: comment line; `gc` with a motion/selection: comment region.
- `Ctrl-h/j/k/l`: move between splits.
- Mini text objects extend `a` / `i`; Mini surround uses `sa` / `sd` / `sr`.
