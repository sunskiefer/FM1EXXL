# FM1EXXL engines pack

These are the firmwares FM1EXXL plays: one file per firmware (`.fm1x`), built for the Force's ARM processor. Pack 0.2.0
has 190, all in one folder (`FM1EXXL/engines/`), so the loader shows one list you scroll with the data wheel. Only
firmwares that make their own sound are in it (no MIDI-only ones), each once.

**Where to put them:** unzip this pack to the top of a USB drive or SD card you keep in the Force, so the drive has a
folder `FM1EXXL/engines/`. FM1EXXL finds it there by itself. You can also put the `engines` folder inside the plugin's own
folder (`fm1exxl/engines`) if you have the space.

**Your own:** any other `.fm1x` engine file can go in the same folders (or a folder of your own on the drive): FM1EXXL's
LOAD / SAVE page lists every folder on your drives.

`ENGINES.md` lists every firmware with its author, licence and source; `LICENSES/` has each licence in full;
`SOURCE.md` says how the engines are built.
