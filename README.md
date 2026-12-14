# ac-race-launcher

[![tests](https://github.com/onepunchconsulting-art/ac-race-launcher/actions/workflows/tests.yml/badge.svg)](https://github.com/onepunchconsulting-art/ac-race-launcher/actions/workflows/tests.yml)

A small race configurator for **Assetto Corsa on Linux (Steam + Proton)**, for people whose stock
launcher does not start.

> Unofficial community tool. Not affiliated with or endorsed by Kunos Simulazioni or 505 Games.
> "Assetto Corsa" is their trademark. You need your own copy of the game from Steam; this project
> contains no game files.

## The problem

Assetto Corsa starts through `AssettoCorsa.exe`, a .NET/CEF launcher. On many Linux setups that
launcher hangs, crashes or shows a blank window under Proton. The simulator itself, `acs.exe`, runs
fine, but it has no menus: it reads the car, track and session from `race.ini` and drives straight
onto the track.

## What this does

Press **Play** in Steam. A window opens before the game, where you pick:

| Tab | Choices |
|---|---|
| **Track** | Picture grid of every track and layout, with the layout map in the corner. Type to filter. |
| **Car** | Picture grid of every car (mods included). Type to filter (`ferrari`, `gt3`…). |
| **Session** | Practice / Hotlap / Race vs AI, opponents (limited by the track's pit boxes), AI strength, laps, weather, time of day, air temperature, your skin (with preview) |
| **Assists** | Rookie / Gamer / Pro presets, plus ABS, TC, stability, gearbox, clutch, ideal line, damage, fuel, tyre wear, blankets, slipstream |
| **Controls** | Device: gamepad / keyboard + mouse / wheel (wheel only once one is bound), keyboard next to the pad, stick and steering feel (speed, gamma, filter, deadzone, speed sensitivity, rumble), mouse steering and sensitivity |

**Start race** writes `race.ini` and `assists.ini` into the game's Proton prefix, then starts `acs.exe`
in place of the stock launcher, through Steam's own command, so the overlay, Proton version and
playtime all still work. Closing the window means the game does not start. Your last choice is
remembered.

## Requirements

- Linux, Steam (native or Flatpak) with Assetto Corsa installed in any Steam library
- Python 3.9+ and PyQt6 (`python-pyqt6` on Arch, `python3-pyqt6` on Debian/Ubuntu/Fedora)
- The game must have been started once from Steam, so that Proton creates its prefix
- Optional: `kdialog` for the text-only picker (`ac-race` without arguments)

## Install

```sh
git clone https://github.com/onepunchconsulting-art/ac-race-launcher.git
cd ac-race-launcher
./install.sh
```

The installer copies `ac-race` and `ac-race-gui` to `~/.local/bin`, adds an **AC Race** menu entry
and shows the game folders it found. Root is not needed.

Then in Steam: **Assetto Corsa → Properties → General → Launch options**:

```
/home/YOU/.local/bin/ac-race --wrap %command%
```

The installer prints this line with your real path. With Feral GameMode, use
`… --wrap gamemoderun %command%`.

## Usage

- **Steam → Play**: configurator, then the race.
- **App menu → AC Race**: the same window. Start goes through Steam, and the window does not
  appear a second time.
- `ac-race --where`: shows which game and config folders were detected.
- `ac-race --dry ks_nordschleife:nordschleife ks_porsche_911_gt3_r_2016 race 5 3`: prints the
  `race.ini` it would write.

### Files it writes

All in the Proton prefix, `…/compatdata/244210/pfx/drive_c/users/steamuser/Documents/Assetto Corsa/cfg/`:

- `race.ini`: rewritten on every start (that is how `acs.exe` gets its session)
- `assists.ini`: on first write the old file is kept as `assists.ini.bak-<time>`
- `controls.ini`: edited in place. Only the values you change in the Controls tab are touched;
  key bindings, wheel axes, force feedback and the file's line endings stay as they are. One backup
  per day, `controls.ini.bak-<date>`.

And `~/.config/ac-race/last.json` for your last choice. Video settings are not touched; edit
`video.ini` in the same folder. Binding keys, buttons or a wheel is not done here yet: edit
`controls.ini` or bind them once on a system where the stock launcher works.

## Troubleshooting

- **"not found in any Steam library"**: set the paths yourself:
  `AC_GAME_DIR=…/steamapps/common/assettocorsa AC_CFG_DIR=…/Documents/Assetto\ Corsa/cfg ac-race --where`.
  Put the same variables in front of the Steam launch line.
- **Window does not open from Steam**: run `ac-race --wrap echo test` in a terminal. It should open
  the window and print `test` after Start.
- **Wrong car or track in game**: compare the result with `ac-race --dry …` and open an issue with
  the output.
- **Assists not applied**: not yet confirmed on every setup that `acs.exe` reads `assists.ini` from the
  Documents folder. Please report what you see.

## Uninstall

```sh
./install.sh --uninstall
```

Then clear the launch options in Steam.

## Development

```sh
python3 -m unittest discover -s tests     # fake game folder; no Steam, game or Qt needed
```

`ac-race` holds the game logic: library search, content scan and the `race.ini` format. `ac-race-gui`
is the Qt window and the `--wrap` Steam wrapper.

Tested on: Arch Linux, KDE Plasma 6 (Wayland), Proton 11, Steam (native). Reports from other
distros, Steam Deck and Flatpak Steam are welcome.

## License

MIT, see [LICENSE](LICENSE).
