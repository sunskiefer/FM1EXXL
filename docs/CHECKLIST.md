# FM1EXXL 0.1.13 checklist

Built 2026-12-07 for the Force / Gen1 (ARMv7) and the Gen2 MPCs (aarch64), from 0.1.9 (0.1.7 tested on the author's Force).
**0.1.13 tested on a Gen2 MPC (aarch64 build) with MPC OS 3.11 beta (2026-12-07, by a tester).** 0.1.10-0.1.13 paint the
screens into MPC's own picture on newer MPC OS (MPC there clears the overlay plane, so screens on it flickered), only into
the screens' holes so MPC's Q-Link panel stays on top; the screens are no longer buttons; level and pan glide. The ARMv7
build of 0.1.8-0.1.13 hasn't been run on a Force yet.

## Tested on a Gen2 MPC (aarch64, MPC OS 3.11 beta)

| # | What |
|---|---|
| 1 | Engines load (aarch64 engines pack 0.2.1) and play |
| 2 | The four screens and the machine pages' screen stay up and draw correctly (0.1.11 first showed them; 0.1.13 all of it) |
| 3 | MPC's 4-Q-Link panel pops up on top of the screens while a Q-Link is touched; the screens keep running (0.1.12) |
| 4 | Tapping a screen no longer hides it; machines are selected with the tiles under the screens (0.1.13) |
| 5 | No clicks when turning the A-D level / pan Q-Links (0.1.13) |

## Tested on the Force (MPC OS 3.9.1)

| # | What |
|---|---|
| 1 | Loader COVERS view: the firmwares' covers flow with the cursor, name / version / author / licence beside it (0.1.6) |
| 2 | LOADER page: Q-Link 1 scrolls the list up and down (0.1.7) |

## Checked offline

| # | What | How it was checked |
|---|---|---|
| 1 | `fm1exxl.so` built for ARMv7 and aarch64, exports only `VSTPluginMain` | build, `nm` |
| 2 | Q-Link pages listed in tab order, SCREENS' SEL ENGINE page last (Tab / SubTab numbers unchanged) | `Q-Links.json`, `Q-Links - 8by1.json` (`skin_post`) |
| 3 | FAV and FAVOURITE latch like MUTE / SOLO (a tap on the lit button turns it off); with FAV on, folders and BACK stay | engine code (`latch`, `do_list`) |
| 4 | Covers: the 183 pictures read as big-endian RGB565 (the firmwares' own screen order) | compared with the plugin's own screen decode |
| 5 | The `covers` folder is not listed; a cover replaced on the drive is read again | engine and overlay code |
| 6 | Release zips: `catalog_check.py --catalog` OK (armv7, aarch64); `install.sh` / `uninstall.sh` pass `sh -n`; L'Cronx quoted | `tools/package.py` |
| 7 | params.lock: 411 keys, new ones appended at the end | gen_vst lock check |
| 8 | No network address in any shipped file | search of the unpacked zip |

## Not yet verified

| # | What |
|---|---|
| 1 | The SDK zip on a Gen2 MPC (the aarch64 zip is tested) |
| 2 | SEL ENGINE (SCREENS' second Q-Link page) after the Q-Link page order change |
| 3 | 0.1.8: engines from a `noexec` drive (plugin folder, `/tmp`, in-memory copy) on a Gen2 MPC / newer MPC OS |
| 4 | The ARMv7 build of 0.1.8-0.1.13 on a Force (screens on the overlay plane there; the frame mode only starts when MPC keeps taking the plane back) |
