# FM1EXXL 0.1.2 checklist

Built 2026-12-05 for the Force (ARMv7), from 0.1.1 (tested on your Force: LOAD / SAVE, the pages and the pads work;
MUTE / SOLO didn't stay on and the loader stayed open over every page: both fixed here). Nothing here
could run on a Force: the build machine has no ARM emulator, and no desktop build was made. **PASS** = checked here, with
the check named. **NOT VERIFIED** = only your Force can show it.

## PASS (checked offline)

| # | What | How it was checked |
|---|---|---|
| 1 | `fm1exxl.so` built for ARMv7: exports only `VSTPluginMain`, links with `--no-undefined` | build, `nm` |
| 2 | Engine and overlay compile with no warnings (`-Wall -Wshadow`) | compiler |
| 3 | The screens thread and page search are in the binary | `build.sh` string check |
| 4 | Every caption fits its tile at the Meta4 sizes (tile rows 26 px and up; MONO needed the black keys widened to 91 px) | `tools/gen.py` text-fit check: 0 problems |
| 5 | Skin: no overlapping touch boxes, no Q-Link on a control a page doesn't show | `skin_check` (0 warnings) |
| 6 | All 20 page views drawn (SCREENS, A-D main / SCREEN / KEYS / loader, MIXER, LOADER) | previews (`docs/media/page_*.png`) |
| 7 | 84 loader controls set to never take the data wheel's focus; only the list (ld_sel) keeps it | `tools/skin_post.py` |
| 8 | Each machine page uses only that machine's own parameters (366 parameters, the same block for A, B, C, D) | `params.json`, `layout.conf` |
| 9 | All 42 firmwares make sound (from MIDI notes, the FM-1 keys or their own sequencer); none is MIDI-only | each firmware run offline (`midionly` test); LOOM was quiet in that short test, see below |
| 10 | Release zip: catalog check OK; `install.sh` and `uninstall.sh` pass `sh -n`; L'Cronx quoted as `'L'\''Cronx ...'` | `catalog_check.py --catalog`, `sh -n` |
| 11 | No network address in any shipped file | search of the unpacked zip |

## NOT VERIFIED (needs your Force)

| # | What |
|---|---|
| 1 | **MUTE / SOLO** stay lit and silent after a tap; the next tap turns them off |
| 1b | **LOAD / SAVE** opens the loader only over the page it was pressed on; loading something closes it; BACK closes it |
| 2 | **Data wheel** scrolls the loader list (touch the list's bar once if it doesn't at first) |
| 3 | Pads play the selected machine; selecting another while a note is held: the note still ends |
| 4 | Machine pages: Q-Links turn the firmware's knobs, Q-Link 6 the level, names follow the firmware; the 14 buttons reach it |
| 5 | KEYS: touch row and 16 pads reach the firmware (X0X responds; FMini, Golana, S1Vave play from MIDI only) |
| 6 | SCREEN on A, B, C, D shows that machine's screen in the gap between the buttons |
| 7 | MIXER: pan, fader, MUTE, SOLO; the meters drawn live beside the faders |
| 8 | Automation recorded on a machine page stays on that machine when another is selected |
| 9 | Projects saved in 0.1.0 open in 0.1.1 (channels are ignored now) |
| 10 | LOOM: quiet in the offline test; check it makes sound on the Force (it is a groovebox with its own engines) |
| 11 | CPU load with four machines and the MIXER meters on screen |

## Decisions I made (say if you want them changed)

- **SCREENS Q-Links** are the four levels and the four pans (each machine's own Q-Links are on its page).
- **Machine tile** on each machine page: tap it so the pads play that machine (a page shown doesn't select by itself, so
  playing automation never switches the pads).
- **MIXER meters** are drawn by the screens overlay over their slots, not by parameters, so nothing gets recorded as
  automation. If the Force's overlay plane couldn't blend, the meters stay empty rather than cover the faders.
- **Pan** is a balance (centre = both sides full).
- **Mute** silences the machine but keeps it running (its sequencer and screen go on).
- **Firmware buttons and keys** are taps (pressed and released); a long hold isn't possible from a tap.
