# FM1EXXL user guide

## The idea

Four machines, A B C D. Each runs one FM-1 firmware (a groovebox, a drum machine, a synth...), exactly the program that runs
on the FM-1, compiled for the Force. The Force's pads play the selected machine. Each machine has its own page with the FM-1's
controls, the MIXER puts the four side by side, and SCREENS shows all four firmware screens.

## First steps

1. Install the plugin and put the engines pack on a USB drive, SD card or SSD (README, "Install"). The pack is one folder,
   `FM1EXXL`, holding two folders side by side: `engines` (the firmwares) and `covers` (their pictures and notes). Keep them
   together like that.
2. Load FM1EXXL on a track. The four machines start empty: their screens show their letter and EMPTY.
3. Tap **LOAD / SAVE**. The list opens where you last were (the first time: the drive's `FM1EXXL/engines` folder, or
   PLACES when no drive has one). All the engines are in that one folder: scroll it with the data wheel.
4. Pick the target (**A**, **B**, **C**, **D** or **ALL**), tap a firmware once to highlight it and again (or **LOAD**) to load
   it. The machine's screen shows LOADING, then the firmware's own screen. If it goes back to EMPTY, the engine could not
   be opened: `fm1exxl/load.log` in the plugin's folder says why (for example an engine from the other MPC generation's pack).
5. **BACK** closes the list. Select a machine (tap the tile under its screen) and play the Force's pads.

Or load a ready-made setup: **PLACES** > **FACTORY SETUPS** (switch to **SETUPS**), open a folder, tap a setup twice.

## Pages

The Force's own page change goes SCREENS > A > B > C > D > MIXER > LOADER.

### SCREENS
- **Q-Link strip** (top): the four levels (Q-Links 1-4) and the four pans (5-8).
- **Second Q-Link page, SEL ENGINE** (the Force's next sub-page of SCREENS): the Q-Links play the **selected machine's**
  eight controls (KNOB 1-4, SELECT, MASTER, PRESET, ALGO), the same as on its own page. Select another machine (tap the
  tile under its screen) and the Q-Links follow it. The strip shows each one's name and value (the lit machine tile says which machine); the Q-Link screens show the name with the machine's letter (A CUTOFF).
- **The four screens**, live. Tap the tile under a screen to select that machine: the Force's pads play it. (From 0.1.13 the
  screens themselves aren't buttons: on newer MPC OS a tap's highlight covered the screen.) On an MPC with newer MPC OS,
  MPC's Q-Link panel pops up over the screens while a Q-Link is touched; the screens keep running around it.
- **Machine tiles**: letter and firmware name, its version underneath (or LOADING / MISSING). The lit one is the machine the pads play.
- **LOAD / SAVE** opens the loader over this page (the target is the selected machine).

### A, B, C, D (one page per machine, all alike)
Everything on a machine's page is that machine's own: its own parameters, so automation and MIDI learn stay on it whichever
machine is selected.
- **The machine's screen**, big, always shown while the page is up. It disappears completely when you leave the page, open
  KEYS or LOAD / SAVE.
- **Q-Link strip**: the FM-1's eight controls in the FM-1's order: KNOB 1-4 (named by the firmware when it reports names),
  SELECT, MASTER (the machine's level), PRESET, ALGO.
- **The 14 FM-1 buttons**: OCT + / OCT -, FX, ARP, SEQ, HOME, ENV, LFO, SEL, REC, SAVE, EDIT, GLO, PLAY/STOP. A tap presses
  and releases the button. Most firmwares use OCT + as ENTER / OK and OCT - as BACK.
- **HOLD**: tap HOLD (it shows TAP ONE), then the button or key to hold: it stays pressed and HOLD shows its name. Tap another
  button for a combination (SEL + REC, HOME + a key ...). Tap the held one, or HOLD, to let go.
- **Machine tile**: its firmware name and version; tap it so the Force's pads play this machine (it lights up).
- **LEVEL**: the machine's level (Q-Link 6, MASTER, turns it too).
- **LOAD / SAVE**: opens the loader over this page with this machine as the target.
- **UNLOAD**: unloads this machine's firmware (it stops and its screen shows EMPTY).
- **KEYS**: the FM-1's keyboard. Top: the touch row (OP1 OP2 OP3, OP4 OP5, OP6 PIT GLO, MONO POLY, the long bar), HOLD and
  BACK. Bottom: the 16 keys as big pads. Firmwares that read the FM-1's keys respond (X0X does); some play from MIDI only
  (FMini, Golana, S1Vave). The Q-Link strip stays on top.

### MIXER
One channel per machine: its name (tap to select it), **PAN** with its value and a slider, the **level fader** with the
machine's live meter beside it, **MUTE** and **SOLO** (when any machine is soloed only the soloed ones are heard), and the
**LEVEL** readout. MUTE and SOLO stay on until tapped again. A muted machine keeps running (its sequencer and screen go on); only its sound is left out.
Q-Links: the four levels (1-4) and the four pans (5-8).

### LOADER (and LOAD / SAVE on SCREENS and the machine pages)
- **The list**: the folder you are in. Folders end with `>`; `..  BACK` goes up. Tap a folder to open it; tap a file to
  highlight it, tap it again to load it. The **data wheel** and **Q-Link 1** move through the list one
  row a click (turned right: down the list; left: up). The **bar** at the right follows your finger over the whole list
  (top = first entry, bottom = last). The loader's buttons never take the wheel away from the list.
- **COVERS / LIST** (top, next to the folder): COVERS shows the firmwares as covers (their own start-up screens), the
  highlighted one big with version, author and licence beside it and its name just above FAVOURITE; the wheel and the bar
  slide through them like the list. LIST goes back to the list, on the same entry. **FAVOURITE** stars the highlighted file; **FAV** shows only the starred ones (a `*`
  marks them in the list). Your own cover for an engine: a `.png` or `.jpg` with the engine's name next to its `.fm1x`.
- **A B C D ALL**: where a firmware or machine file goes.
- **FIRMWARES**: the list shows engines (`.fm1x`) and machine files (`.fm1m`). **SETUPS**: setups (`.fm1s`).
- **PLACES**: the top: FACTORY SETUPS, PLUGIN FOLDER, and every drive the Force has mounted. **UP**: one folder up.
- **LOAD**: loads the highlighted file. A setup always loads all four machines; a firmware or machine file goes to the target.
- **SAVE**: FIRMWARES: saves the target machine (or all four, ALL) as machine files. SETUPS: saves all four machines as a
  setup. Files are named `SETUP 001`, `GHOULBOX 001` and so on, in the folder you are in (from PLACES or FACTORY: in the
  plugin's own folder). There is no limit.
- **NEW FOLDER**: makes `FOLDER 01` ... in the folder you are in.
- **BACK**: closes LOAD / SAVE.
- The loader remembers the folder you were last in, also after the Force is switched off. It also closes by itself once a firmware, machine file or setup is loaded.
- LOAD / SAVE opens over the page you pressed it on only; the other pages keep showing their own controls.

The top line shows the folder, or for a moment what just happened (LOADING ..., SAVED: SETUP 003, MISSING ...).

## Q-Links on a machine page

| Q-Link | Does |
|---|---|
| 1-4 | KNOB 1-4: the firmware's four knobs under its screen (names follow the firmware) |
| 5 | SELECT: the firmware's select knob |
| 6 | MASTER: the machine's level |
| 7 | PRESET: the firmware's preset knob |
| 8 | ALGO: the firmware's algorithm knob |

The FM-1's knobs turn endlessly, so a Q-Link turns the firmware's knob by as much as you turn it; the number on the strip is
the Q-Link's own position (0-127), the firmware's real value is on its screen.

## Notes and tempo

The plugin track's notes, CCs, pitch bend and aftertouch go to the selected machine. A note that is held while you select
another machine ends on the machine it started on. The Force's tempo and transport go to all four as MIDI clock, start and
stop, so firmware sequencers that follow MIDI clock run in time with the Force (whether a firmware follows the clock is its
own setting).

## Saving

- **Projects** keep each machine's firmware, level, pan, mute, solo and Q-Links, and the firmware's own memory (sounds, patterns),
  in `fm1exxl/user/projects/` of the plugin folder.
- **Setups and machine files** keep the same, in the folder you save them to.
- Everything is saved by the firmware's file name. If a firmware isn't found when a project opens (the drive is out), its machine
  shows MISSING and stays quiet; nothing else stops. Put the drive back and load it again.

## Where things are on the Force

- The plugin: `Synths/L'Cronx - VST - FM1EXXL/` (with `fm1exxl/` beside `fm1exxl.so`).
- `fm1exxl/screens.txt`: where the screens are drawn (page pixels). `screens` = the four, `gap` = space between them, `zoom` =
  a machine's screen on its own page (written from the layout), `meters` / `meter_w` = the MIXER meters. To move them, copy it to `fm1exxl/user/screens.txt` and edit that one (updates keep it),
  then reload the plugin.
- `fm1exxl/screens.log`: what the screen drawing found (read it if the screens don't show).
- `fm1exxl/screens.off`: create this (empty) file to switch the screens off.
- `fm1exxl/user/`: your saves, projects, and `engine_folders.txt` (where engines were last found).

## If something goes wrong

- **A screen stays black or doesn't show**: send `fm1exxl/screens.log`.
- **A machine shows STOPPED**: that firmware hit a fault and was stopped (the others keep playing). Load it again.
- **NOT STARTED**: the engine file opened but the firmware wouldn't start.
- **MISSING**: the engine file isn't on any drive FM1EXXL can see.
