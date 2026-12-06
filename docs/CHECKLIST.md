# FM1EXXL 0.1.9 checklist

Built 2026-12-06 for the Force / Gen1 (ARMv7) and the Gen2 MPCs (aarch64), from 0.1.6 (tested on the author's Force:
the loader's COVERS view). **0.1.7 tested on an Akai Force with MPC OS 3.9.1 (2026-12-06, ARMv7 build)**: the LOADER page's
Q-Link 1 scrolls the list. 0.1.8 / 0.1.9 (built the same day from 0.1.7) add the Gen2 / newer MPC OS fixes: engines copied
to a place that can run them when the drive is `noexec`, and the firmware screens put back on top when MPC takes the overlay
plane. Those, the aarch64 build and the SDK zip are compiled and checked offline, not yet run on a device.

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
| 1 | The aarch64 build and the SDK zip on a Gen2 MPC |
| 2 | SEL ENGINE (SCREENS' second Q-Link page) after the Q-Link page order change |
| 3 | 0.1.8: engines from a `noexec` drive (plugin folder, `/tmp`, in-memory copy) on a Gen2 MPC / newer MPC OS |
| 4 | 0.1.9: firmware screens stay up on MPC OS 3.11 beta (Live III); they only flashed when A / B / C / D was touched |
