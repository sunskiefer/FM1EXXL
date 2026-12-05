# FM1EXXL 0.1.3 checklist

Built 2026-12-05 for the Force (ARMv7), from 0.1.2 (MUTE / SOLO latch and the per-page loader, built on 0.1.1, tested on your
Force: LOAD / SAVE, the pages and the pads work). Nothing here could run on a Force: no ARM emulator here and no desktop build
was made. **PASS** = checked here, with the check named. **NOT VERIFIED** = only your Force can show it.

## PASS (checked offline)

| # | What | How it was checked |
|---|---|---|
| 1 | `fm1exxl.so` built for ARMv7, exports only `VSTPluginMain` | build, `nm` |
| 2 | Engine and overlay compile with no warnings (`-Wall -Wshadow`) | compiler |
| 3 | The machine page is your exported layout (A), copied to B, C, D; the SCREEN tile deleted | `art/layout.json`, previews |
| 4 | Each machine page's main view carries its own screen markers; KEYS and loader views carry none (so the screen is hidden there) | pixel check of all 12 machine backgrounds |
| 5 | The screen fills your box (518 x 488) | overlay code, `layout/screens.txt` (written from the layout) |
| 6 | Captions fit at the Meta4 sizes; LOAD / SAVE on two lines ("LOAD /", "SAVE"); long firmware names cut to 9 characters | text-fit check: 0 problems, previews |
| 7 | Skin: no overlapping touch boxes, loader controls never take the data wheel | `skin_check`, `skin_post` |
| 8 | The 14 buttons reach the firmware as the FM-1's buttons (EFM Rack's button table; X0X FX / GLO / SEQ pages open) | firmwares run offline |
| 9 | Release zip: catalog check OK; `install.sh` / `uninstall.sh` pass `sh -n`; L'Cronx quoted | `catalog_check.py --catalog`, `sh -n` |
| 10 | No network address in any shipped file | search of the unpacked zip |

## NOT VERIFIED (needs your Force)

| # | What |
|---|---|
| 1 | The big screen on A, B, C, D in your box, live; gone completely when you change page, open KEYS or LOAD / SAVE |
| 2 | HOLD: TAP ONE, the held name, combinations (SEL + REC, HOME + a key), letting go |
| 3 | Every button tap seen by the firmwares (100 ms taps), fast repeated key taps on KEYS |
| 4 | MUTE / SOLO staying on (0.1.2 fix), LOAD / SAVE only over its own page and closing after a load (0.1.2 fix) |
| 5 | MIXER meters; data wheel on the loader list |
| 6 | CPU with four machines and the big screen drawing |

## Decisions I made (say if you want them changed)

- The screen is stretched to fill your box exactly (518 x 488 from a 240 x 240 screen), as you asked.
- Firmware names on the machine tile are cut at 9 characters ("MUTABLE.."), so they stay inside the tile at 28 px.
- HOLD holds one button or key at a time.
