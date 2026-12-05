# FM1EXXL 0.1.5 checklist

Built 2026-12-05 for the Force / Gen1 (ARMv7) and the Gen2 MPCs (aarch64), from 0.1.4 (your Force test: the loader's wheel ran the wrong way and the bar lagged and did not follow), which came from 0.1.3 (UNLOAD, loader last folder and scroll direction, SCREENS' SEL ENGINE Q-Link page added), which came from 0.1.2 (MUTE / SOLO latch and the per-page loader, built on 0.1.1, tested on your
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
| 11 | SCREENS has two Q-Link sub-pages (SCREENS: levels / pans; SEL ENGINE: e_ql1-8), both over the same background, so the four screens show on both | `TUI.json` (fnKeySubIndex 0 and 1), same `sh_bg_0.png` |
| 12 | SEL ENGINE follows the selected machine both ways (turning it moves the machine page; the machine page, a new firmware or a new selection report back) | engine code: `proxy_of`, `select()` |
| 13 | params.lock: 399 keys, new ones appended at the end | gen_vst lock check |
| 14 | Loader: a wheel click (a step of 1) moves one row, right = down; the bar maps the whole list to its whole length; the bar value stays 2 short of each end so the wheel is never stopped by the range | engine code (`set_param` ld_sel, `bar_of`) |
| 15 | aarch64 plugin and 190 aarch64 engines built (ELF 64-bit ARM aarch64, glibc <= 2.36) | `file`, build logs |
| 16 | Three plugin zips (armv7, aarch64, sdk) from the catalog's packaging tools; both installers pass `sh -n`; `catalog_check.py --catalog` OK on armv7 and aarch64 | `tools/package.py` |

## NOT VERIFIED (needs your Force)

| # | What |
|---|---|
| 1 | The big screen on A, B, C, D in your box, live; gone completely when you change page, open KEYS or LOAD / SAVE |
| 2 | HOLD: TAP ONE, the held name, combinations (SEL + REC, HOME + a key), letting go |
| 3 | Every button tap seen by the firmwares (100 ms taps), fast repeated key taps on KEYS |
| 4 | MUTE / SOLO staying on (0.1.2 fix), LOAD / SAVE only over its own page and closing after a load (0.1.2 fix) |
| 5 | MIXER meters; data wheel on the loader list |
| 6 | CPU with four machines and the big screen drawing |
| 7 | SEL ENGINE: the Force shows it as SCREENS' second Q-Link page; the Q-Links play the selected machine and follow a new selection; names on the Q-Link screens |
| 8 | UNLOAD empties the machine; the loader opens in the last folder after a restart |
| 9 | The data wheel: right = down, left = up, one row a click, from the top row too; the bar follows the finger smoothly over the whole list |
| 10 | Anything on a Gen2 MPC or on MPC OS 3.10.x (aarch64 build, SDK zip, engines pack for Gen2, the screens overlay there) |

## Decisions I made (say if you want them changed)

- The screen is stretched to fill your box exactly (518 x 488 from a 240 x 240 screen), as you asked.
- Firmware names on the machine tile are cut at 9 characters ("MUTABLE.."), so they stay inside the tile at 28 px.
- HOLD holds one button or key at a time.
- The SEL ENGINE page uses the same eight strip slots on top as the levels / pans page (your placement), showing the
  selected machine's control names (8 characters, as on the machine page); the Q-Link screens add its letter (A CUTOFF).
- For 2 seconds after the plugin opens, SEL ENGINE ignores values the host restores, so a project load can't move the
  selected machine's knobs.
