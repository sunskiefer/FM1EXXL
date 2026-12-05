# FM1EXXL 0.1.0 checklist

Built 2026-12-05 for the Force (ARMv7). Nothing here could run on a Force: the build machine has no ARM emulator, and no
desktop build was made. **PASS** = checked here, with the check named. **NOT VERIFIED** = only your Force can show it.

## PASS (checked offline)

| # | What | How it was checked |
|---|---|---|
| 1 | 42 engine files built for ARMv7 (speed-optimised, -O2) | build log: 42 built, 0 failed |
| 2 | Each engine exports only `fm1x_engine`, needs only glibc 2.4 calls, armv7-a hard-float | `nm`, `objdump`, `readelf` |
| 3 | `fm1exxl.so`: exports only `VSTPluginMain`, highest glibc 2.17 (the Force allows 2.31), links with `--no-undefined` | `nm`, `objdump` |
| 4 | Engine and overlay compile with no warnings (`-Wall -Wextra -Wshadow`, the check that would have caught XYZ 0.0.1's bug) | compiler |
| 5 | The screens thread and page search are in the binary | `build.sh` string check |
| 6 | Every caption fits its tile at the Meta4 sizes (tile rows 26 px and up) | `tools/gen.py` text-fit check: 0 problems |
| 7 | All 8 page views drawn like the approved render | skin previews (`build/preview`, `docs/media/page_*.png`) |
| 8 | Screen markers only on SCREENS and on PARAMETERS with SCREEN on, exact colours | pixel check of the built skin images |
| 9 | Release zip: catalog check OK (0 warnings); `install.sh` and `uninstall.sh` pass `sh -n`; L'Cronx quoted as `'L'\''Cronx ...'` | `catalog_check.py --catalog`, `sh -n` |
| 10 | No network address in any shipped file | search of the unpacked zip |
| 11 | Each firmware's own labels and screen read correctly (X0X: TUNE ATTACK DECAY P.DPTH; GHOULBOX: BUZZ WHL DLVL REL; screens 240 x 240) | the firmware modules run as an inspection tool (`docs/media`) |
| 12 | Credits: all 42 engines have author, licence and source; all 42 licence texts fetched from the authors' repositories | `tools/credits.py`, engines pack `LICENSES/` |
| 13 | Panel editor opens and works with no script errors | headless Chrome |
| 14 | 190 factory setups, every firmware they name is in the engines pack | `tools/factory.py` |

## NOT VERIFIED (needs your Force)

| # | What |
|---|---|
| 1 | **Sound**: any engine running on the Force's ARM, and CPU load with four machines playing |
| 2 | **Screens**: the overlay drawing on the Force's display, in the right place, at about 20 pictures a second |
| 3 | Q-Links 1-7 turning the firmware's knobs, Q-Link 8 the level, names following the firmware |
| 4 | Tiles: selecting machines, the 1-16 grid, A-D / ALL, FIRMWARES / SETUPS (one lit at a time) |
| 5 | The firmware buttons: a tap reaching the firmware (each tap is held 60 ms) |
| 6 | LOAD / SAVE over pages 1-3 and BACK; list taps; the data wheel and Q-Link 1 on the list |
| 7 | Loading engines from a USB drive or SD card (and the copy-to-/tmp fallback if the drive refuses to run programs) |
| 8 | Projects: saving and reopening with the firmwares' own memory; setups and machine files |
| 9 | MIDI by channel from other Force tracks; firmware sequencers following the Force's clock |
| 10 | MPC OS version: the skin is 3.x format (the release tool says 3.x only, not 2.x) |
| 11 | Level balance of the factory setups |

## Decisions I made (say if you want them changed)

- **SCREEN** (PARAMETERS) shows the selected machine's screen over the middle three button columns; those six buttons are
  hidden while it is on.
- **Q-Links**: 1-4 = the firmware's four knobs under its screen, 5 = its select knob, 6-7 = its two other knobs, 8 = level.
  The number on the strip is the Q-Link's own position (0-127); the firmware's real value is on its screen (FM-1 knobs turn
  endlessly, the firmware doesn't report a value).
- **Firmware buttons** are taps (pressed and released); a long hold isn't possible from a tap.
- **MIDI clock**: the Force's tempo and start/stop go to all four machines (as EFM Rack's CLOCK and RESET inputs do).
- **Engines** are separate files (`.fm1x`) in a separate pack, for the external drive (as asked). Saved by firmware name.
- **Your screens placement** goes in `fm1exxl/user/screens.txt` so updates keep it.
- **tested.json** is not added: it lists device tests, and there isn't one yet.

## Not in 0.1.0

59 of EFM Rack's firmware packages (one closed source, 58 without a native host build): `CHANGELOG.md`.
