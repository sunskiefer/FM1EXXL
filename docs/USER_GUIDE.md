# FM1EXXL user guide

## The idea

Four machines, A B C D. Each runs one FM-1 firmware (a groovebox, a drum machine, a synth...), exactly the program that runs
on the FM-1, compiled for the Force. You play each one on its own MIDI channel, turn its knobs with the Q-Links, press its
buttons on the PARAMETERS page and watch its own screen on the SCREENS page.

## First steps

1. Install the plugin and put the engines pack on a USB drive or SD card (README, "Install").
2. Load FM1EXXL on a track. The four machines start empty: their screens show their letter and EMPTY.
3. Tap **LOAD / SAVE**. The list opens in the drive's `FM1EXXL` folder (or PLACES when no drive has one). Open
   `engines`, then a letter group (A-C, D-G ...).
4. Pick the target (**A**, **B**, **C**, **D** or **ALL**), tap a firmware once to highlight it and again (or **LOAD**) to load
   it. The machine's screen shows LOADING, then the firmware's own screen.
5. **BACK** closes the list. Play notes on the machine's MIDI channel (A = 1 to start).

Or load a ready-made setup: **PLACES** > **FACTORY SETUPS** (switch to **SETUPS**), open a folder, tap a setup twice. A factory
setup loads four firmwares on channels 1-4.

## Pages

The Force's own page change goes SCREENS > PARAMETERS > MIDI > LOADER.

### 1 SCREENS
- **Q-Link strip** (top): the eight Q-Links of the selected machine, name and value.
- **The four screens**, live. Tap a screen, or the tile under it, to select that machine. The selected one is outlined in purple.
- **Machine tiles**: letter and firmware name, version underneath (or EMPTY, LOADING, MISSING, STOPPED).
- **LOAD / SAVE** opens the loader over this page.

### 2 PARAMETERS
- **Q-Link strip**, as on SCREENS.
- **The 14 firmware buttons** of the selected machine: OCT -, OCT +, FX, SELECT, ENV, LFO, EDIT, GLOBAL, HOME, SAVE, ARP,
  SEQ, PLAY, REC. A tap presses and releases the button (a hold isn't possible from a tap).
- **LEVEL**: the selected machine's level (Q-Link 8 turns it).
- **SCREEN**: shows the selected machine's screen over the middle of the buttons (the buttons under it are hidden while it
  is on). Tap again to hide it.

### 3 MIDI
- **Pickers** (top): A / B / C / D with their channels. Tap one to select that machine.
- **1-16**: tap a number to give the selected machine that channel. Two machines may share a channel (both play).
- **Q-Links 1-4** set the channels of A, B, C, D.

### 4 LOADER (and LOAD / SAVE on every other page)
- **The list**: the folder you are in. Folders end with `>`; `..  BACK` goes up. Tap a folder to open it; tap a file to
  highlight it, tap it again to load it. The bar at the right, the **data wheel** (touch the bar first) and **Q-Link 1** move
  through the list one row at a time.
- **A B C D ALL**: where a firmware or machine file goes. Selecting a machine on another page sets it here too.
- **FIRMWARES**: the list shows engines (`.fm1x`) and machine files (`.fm1m`). **SETUPS**: setups (`.fm1s`).
- **PLACES**: the top: FACTORY SETUPS, PLUGIN FOLDER, and every drive the Force has mounted. **UP**: one folder up.
- **LOAD**: loads the highlighted file. A setup always loads all four machines; a firmware or machine file goes to the target.
- **SAVE**: FIRMWARES: saves the target machine (or all four, ALL) as machine files. SETUPS: saves all four machines as a
  setup. Files are named `SETUP 001`, `GHOULBOX 001` and so on, in the folder you are in (from PLACES or FACTORY: in the
  plugin's own folder). There is no limit.
- **NEW FOLDER**: makes `FOLDER 01` ... in the folder you are in.
- **BACK**: closes LOAD / SAVE on pages 1-3.

The top line shows the folder, or for a moment what just happened (LOADING ..., SAVED: SETUP 003, MISSING ...).

## Q-Links

| Q-Link | Does |
|---|---|
| 1-4 | the firmware's four knobs (the four values its screen shows; the names follow the firmware) |
| 5 | the firmware's select knob |
| 6-7 | the firmware's other two knobs |
| 8 | the machine's level |

The FM-1's knobs turn endlessly, so a Q-Link turns the firmware's knob by as much as you turn it; the number on the strip is
the Q-Link's own position (0-127), the firmware's real value is on its screen. On the MIDI page Q-Links 1-4 set the channels,
on the LOADER page Q-Link 1 moves through the list.

## MIDI and tempo

Notes, CCs, pitch bend and aftertouch go to every machine set to that channel. The Force's tempo and transport go to all four
as MIDI clock, start and stop, so firmware sequencers that follow MIDI clock run in time with the Force (whether a firmware
follows the clock is its own setting).

## Saving

- **Projects** keep each machine's firmware, channel, level and Q-Links, and the firmware's own memory (sounds, patterns),
  in `fm1exxl/user/projects/` of the plugin folder.
- **Setups and machine files** keep the same, in the folder you save them to.
- Everything is saved by the firmware's file name. If a firmware isn't found when a project opens (the drive is out), its machine
  shows MISSING and stays quiet; nothing else stops. Put the drive back and load it again.

## Where things are on the Force

- The plugin: `Synths/L'Cronx - VST - FM1EXXL/` (with `fm1exxl/` beside `fm1exxl.so`).
- `fm1exxl/screens.txt`: where the screens are drawn (page pixels). `screens` = the four, `gap` = space between them, `zoom` =
  the single one on PARAMETERS. To move them, copy it to `fm1exxl/user/screens.txt` and edit that one (updates keep it),
  then reload the plugin.
- `fm1exxl/screens.log`: what the screen drawing found (read it if the screens don't show).
- `fm1exxl/screens.off`: create this (empty) file to switch the screens off.
- `fm1exxl/user/`: your saves, projects, and `engine_folders.txt` (where engines were last found).

## If something goes wrong

- **A screen stays black or doesn't show**: send `fm1exxl/screens.log`.
- **A machine shows STOPPED**: that firmware hit a fault and was stopped (the others keep playing). Load it again.
- **NOT STARTED**: the engine file opened but the firmware wouldn't start.
- **MISSING**: the engine file isn't on any drive FM1EXXL can see.
