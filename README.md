# FM1EXXL

FM1 has a VCV Rack 2 emulator that is open source. Now FM-1 firmwares run inside the Force.

FM1EXXL is an instrument plugin for the Akai Force (MPC OS, first-generation 32-bit hardware). It runs **four FM-1
firmwares at once** (machines A, B, C and D), each one the firmware's own program compiled from its author's open source
and running natively on the Force, not emulated. You play them from the Force's own MIDI: each machine listens on its own
MIDI channel. Their controls are on the Q-Links and their screens are drawn on the plugin page.

Built from [EFM Rack](https://github.com/slimtome-svg/efm-rack) (FM-1 firmware player for VCV Rack 2, GPL-3.0-or-later),
which plays two firmwares at a time; FM1EXXL plays four.

**Status: 0.1.0, built for the Force (ARMv7). Not yet tested on a Force.** Sound, the screens and every page are only
checked once it runs on a device: see `docs/CHECKLIST.md` for what was verified and what wasn't.

## What it does

- **4 machines, any firmware in each.** 42 firmwares come in the engines pack (`engines_src/ENGINES.md`), each with its
  author, licence and source. Load one into a machine the way you load a preset.
- **The Force's own MIDI.** Each machine has a MIDI channel (A 1, B 2, C 3, D 4 to start; 1-16; two machines may share one).
  The Force's tempo and transport drive the firmwares' own sequencers (MIDI clock, start and stop).
- **Q-Links are the controls.** Q-Links 1-4 turn the four knobs the firmware shows on its screen (their names follow the
  firmware, live), 5 is the firmware's select knob, 6-7 its other knobs, 8 the machine's level. No knobs on screen.
  The Force records Q-Link moves as automation.
- **The screens.** All four firmware screens (colour, about 20 pictures a second) are drawn over the SCREENS page; the
  selected machine's screen can also show on the PARAMETERS page (SCREEN). Their place is yours to set (`fm1exxl/screens.txt`).
- **The firmware's buttons.** The 14 FM-1 buttons (OCT -, OCT +, FX, SELECT, ENV, LFO, EDIT, GLOBAL, HOME, SAVE, ARP, SEQ,
  PLAY, REC) as big tiles, for the selected machine.
- **LOAD / SAVE from any page.** Browse any folder on the Force, a USB drive or an SD card. Load a firmware into A, B, C, D or
  all four; save and load one machine (`.fm1m`) or all four as a setup (`.fm1s`), with each firmware's own memory (its sounds
  and patterns) saved by firmware name. No limit on saves. **190 factory setups** built in (`docs/FACTORY_SETUPS.md`).
- **Projects keep everything**: firmwares, channels, levels, Q-Links, and each firmware's own memory (kept in the plugin's
  `fm1exxl/user/projects/` folder, named by the project).

## Pages

The Force's own page change goes through them in this order:

1. **SCREENS**: the Q-Link strip (names and values of the selected machine), the four screens, the four machine tiles (tap
   one, or its screen, to select it), LOAD / SAVE.
2. **PARAMETERS**: the Q-Link strip, the 14 firmware buttons, LEVEL, LOAD / SAVE, SCREEN.
3. **MIDI**: four small pickers (machine and its channel), LOAD / SAVE, and a 1-16 grid that sets the selected machine's channel.
   Q-Links 1-4 set the channels of A-D.
4. **LOADER** (also opened by LOAD / SAVE on any page): the folder list, A / B / C / D / ALL, FIRMWARES / SETUPS, PLACES, UP,
   LOAD, SAVE, BACK, NEW FOLDER. The data wheel and Q-Link 1 scroll the list.

Full guide: [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

## Install

1. **The plugin**: `FM1EXXL-0.1.0-mpc-armv7.zip` from the release. Unzip, copy the folder to the Force and run its
   `install.sh` as root (the zip's `INSTALL.md` has the steps; it asks nothing about your network, use your Force's own address).
2. **The firmwares**: `FM1EXXL-engines-0.1.0-mpc-armv7.zip`. Unzip it to the top of a USB drive or SD card that stays in the
   Force (you get `FM1EXXL/engines/...` on the drive). FM1EXXL finds it there. You can also copy the `engines` folder into the
   plugin's `fm1exxl/` folder instead.

## Not included

- **Closed source**: Baud Girl FM-1+VA (and any firmware whose source isn't public) can't be built to run natively, so it is
  not in FM1EXXL.
- **Not built yet**: 59 of EFM Rack's firmware packages have no native host build in EFM Rack (it runs them by emulating the
  FM-1's chip, too slow for the Force). They are listed in `CHANGELOG.md`. Each needs its own source adapted.

## Build

ARMv7 only: `./build.sh` (plugin), `./build.sh engines` (also the 42 engine files), then `python3 tools/package.py 0.1.0`.
Placement lives in one file, `art/layout.json`; edit it with the panel editor (`panel_editor/FM1EXXL-panel-editor.html`), and
see `docs/overlay/` for every control's id. How the engines are made: `engines_src/SOURCE.md`.

## Licence and credits

FM1EXXL is **GPL-3.0-or-later** (`LICENSE`). It includes or builds on:

- **The FM-1 firmwares**: each keeps its own licence (34 GPL-3.0, 7 MPL-2.0, 1 MIT) and belongs to its author:
  `engines_src/ENGINES.md`, full texts in the engines pack's `LICENSES/`.
- **EFM Rack** by slimtome-svg (GPL-3.0-or-later): the firmwares' host builds and patches, and how a host drives them.
- **Pseudo X/Y pad for akai mpc community plugins, by L'Cronx (https://github.com/sunskiefer/Pseudo-X-Y-pad)**: the overlay
  code that draws the screens (MIT with credit, `third_party/Pseudo-X-Y-pad-LICENSE.txt`).
- **mpc-vst-plugins** by sd88me (MIT): the VST2 wrapper and skin tools (`third_party/mpc-vst-plugins/`).
- **w2c2** by Bastian Mueller (MIT): turns each firmware into C for the Force (`third_party/w2c2-LICENSE.txt`).
- **Titillium Web** (SIL Open Font License 1.1, `third_party/TitilliumWeb-OFL.txt`).

By L'Cronx, Croydon, UK. Tips: [ko-fi.com/lcronx](https://ko-fi.com/lcronx)
