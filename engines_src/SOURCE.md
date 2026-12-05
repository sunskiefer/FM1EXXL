# Where the engines come from (corresponding source)

Each FM1EXXL engine file (`.fm1x`) is one FM-1 firmware. Nothing in it is emulated: it is the firmware's own program,
compiled from its author's open source and translated for the Force's ARM processor.

How each engine is made:

1. **The firmware's source**, at the release listed in `ENGINES.md` (author's repository and tag).
2. **The host patch** that lets the firmware run outside the FM-1 hardware (a small change to its hardware layer). These are
   EFM Rack's patches, `patches/` here, copied unchanged from
   [slimtome-svg/efm-rack](https://github.com/slimtome-svg/efm-rack) (GPL-3.0-or-later), branch `vcv-library-candidate`,
   commit `ff2295d8f00c660e5fd4c74d0880c24df6915793`. EFM Rack compiles the patched firmware to a WebAssembly
   module, its native "host build" (`.rfm1`). Those modules are in `rfm1/`, unchanged, so the engines can be rebuilt
   without fetching anything.
3. **Translation for the Force**: `tools/make_engines.py` turns each `.rfm1` into C with
   [w2c2](https://github.com/turbolent/w2c2) (commit `bc3fd9ac23ea176555e2530503fffed13de48228`, MIT), adds a small shim
   (one entry point, `fm1x_engine()`; a firmware fault stops that machine instead of MPC) and compiles it with Zig for
   armv7-a hard-float, glibc 2.31. No interpreter and no JIT run on the Force.

Rebuild all engines: `./build.sh engines` (with `RFM1_DIR=engines_src/rfm1`).

Licences: every firmware keeps its own (34 GPL-3.0, 7 MPL-2.0, 1 MIT); the full text from each author's repository is in
`LICENSES/<engine>.txt` in the engines pack. Firmwares with closed source are not included: see the release notes.
