# Adding your own firmwares to FM1EXXL

FM1EXXL does not load an FM-1 firmware file as it comes. It loads **engine files** (`.fm1x`): a firmware's own program,
compiled for the MPC's processor. This page shows how to turn an open-source FM-1 firmware you find into an engine file and
put it in the firmwares folder, so the loader shows it next to the 190 that come in the engines pack.

You do this once per firmware on a computer (Linux, macOS, or Windows with WSL), not on the MPC.

## 1. What you need from the firmware

FM1EXXL starts from a firmware's **host build**: the firmware compiled to a WebAssembly module with the `rfm1_*`
functions, file extension **`.rfm1`**. This is the format EFM Rack (the FM-1 player for VCV Rack) runs natively.

Where to find one:
- **EFM Rack** ([slimtome-svg/efm-rack](https://github.com/slimtome-svg/efm-rack)): its `res/` folder holds the `.rfm1` of every
  firmware it runs natively.
- **Community mirrors of FM-1 firmwares** that publish "fast" / host builds as `.rfm1` files (the engines pack 0.2.0 was made
  from one of these).
- **The firmware's own release**, when its author publishes a host build.

What can't be converted:
- **`.fwsc` packages** (the files you flash onto a real FM-1) are programs for the FM-1's own chip. EFM Rack plays those
  by emulating the chip, which is far too slow for an MPC. Ask the author for a host build, or make one (section 5).
- **Firmwares with no public source** (for example Baud Girl FM-1+VA). They can't be built for the MPC.
- **MIDI-only firmwares** (sequencers that make no sound of their own) convert fine but stay silent in FM1EXXL, because
  the plugin can't send MIDI out of the track.

Before you share an engine file, check the firmware's licence: most are GPL-3.0, MPL-2.0 or MIT, and each one says what has
to go with a copy (at least its licence text and where the source is).

## 2. Set up the tools (once)

```
git clone https://github.com/sunskiefer/FM1EXXL
cd FM1EXXL
pip install ziglang                       # the compiler for the MPC's processor

# w2c2 turns WebAssembly into C (MIT). The engines pack was made with commit bc3fd9a.
git clone https://github.com/turbolent/w2c2 ../w2c2
cmake -S ../w2c2 -B ../w2c2/b && cmake --build ../w2c2/b
export W2C2=$PWD/../w2c2/b/w2c2/w2c2  W2C2_INC=$PWD/../w2c2/w2c2
```

## 3. Convert

Put the `.rfm1` files in a folder, named **`NAME-VERSION.rfm1`** (for example `my-synth-1.2.rfm1`). The file name becomes
the engine's name in the loader (`MY SYNTH 1.2`).

```
# Force and Gen1 MPCs (32-bit ARM)
python3 tools/make_engines.py /path/to/my-rfm1-folder out/armv7

# Gen2 MPCs: MPC Live III, XL, One G2, Key 37 G2 (64-bit ARM)
ENGINE_ARCH=aarch64 python3 tools/make_engines.py /path/to/my-rfm1-folder out/aarch64
```

Each firmware takes about half a minute. Each line says `OK` or `FAIL` with the reason. You get one `.fm1x` per firmware.
An engine file only runs on the processor it was built for, so build for the MPC you have (or both).

## 4. Put it on the MPC

Copy the `.fm1x` files into the **`FM1EXXL/engines/`** folder, the same folder the engines pack unzips to:
- on the USB drive, SD card or SSD that stays in the MPC (`FM1EXXL/engines/` at the top of the drive), or
- on a Gen2 MPC's internal drive (`/nvme/FM1EXXL/engines` on a Live III / XL, `/storage/FM1EXXL/engines` on a One G2 /
  Key 37 G2), or
- in the plugin's own folder (`fm1exxl/engines/`).

A cover is optional: put `<engine name>.png` and a `<engine name>.txt` (lines `name=`, `version=`, `author=`, `licence=`)
in the **`covers`** folder next to `engines` (one `FM1EXXL` folder holding both `engines` and `covers`).

Open LOAD / SAVE: the new engines are in the list with the others, in name order. Load one into a machine like any other.
If a firmware fails while running, only that machine goes quiet. The MPC and the other machines carry on.

Keep the firmware's licence file next to the engine file (the engines pack keeps them in `FM1EXXL/LICENSES/`).

## 5. No host build? Making one from source (advanced)

A host build is the firmware's source with a small **host patch**: its hardware layer swapped for the `rfm1_*` functions
(audio, screen, knobs, buttons, keys, MIDI, flash memory), compiled to WebAssembly. EFM Rack's patches for many firmwares
are in this repo's `engines_src/patches/` (from EFM Rack, GPL-3.0-or-later): read one for a firmware close to yours to see
what has to change, and see EFM Rack's `BUILD.md`. Once you have the `.rfm1`, go back to step 3.

How FM1EXXL's own engines were made, with the exact versions: `engines_src/SOURCE.md`.
