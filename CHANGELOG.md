# Changelog

## 0.1.0 (2026-12-05), first build, not yet tested on a Force

- Four FM-1 firmwares at once (machines A-D), each running natively on the Force from an engine file (`.fm1x`).
- 42 engines (the engines pack): every FM-1 firmware that EFM Rack has as a native host build, translated for ARMv7.
- Pages SCREENS, PARAMETERS, MIDI, LOADER (VARIANT look, purple accent); LOAD / SAVE from every page.
- Q-Links 1-7 = the firmware's seven knobs (names live from the firmware), 8 = level; MIDI channel per machine (1-16);
  the Force's tempo and transport as MIDI clock, start, stop.
- The four firmware screens drawn over the SCREENS page (and the selected one over PARAMETERS with SCREEN on).
- Loader for any folder on the Force, USB drives and SD cards; machine files, setups, 190 factory setups; no save limit.
- Projects keep each firmware's own memory (sounds, patterns).
- Panel editor (`panel_editor/`), one placement file (`art/layout.json`), numbered overlays (`docs/overlay/`).

### Not included in 0.1.0

Closed source (cannot be built natively): Baud Girl FM-1+VA 102.

Open source, but EFM Rack has no native host build of them (it runs them by emulating the FM-1's chip), so there is no
engine yet; each needs its source adapted to run outside the FM-1 hardware:
April OS Beta 1.1, Felucca 1.8.3, JIANT FM V10.8.42, Jangada 1.0.1, Nebula 0.5, OberVave 3.5.4, Prism 0.5, Protector 0.3.5,
Skiff 2.7.1, Wave Eight 0.6, adrift 0.4.0, aisling 1.7, arctic 2.2.0, artihive 2.0.7, atek303 1.4, bgirl-fm1 0.0.2,
bigorna 2026.11.26, blop 1.1.0, bubba-machine 0.10.0-beta, chipbox 1.7.0, choppah 1.6, chord 0.3, clatter-pocket 1.0.0,
coqui 1.1.2, cord 1.0.3, cs1 2026.10.22, dark1 1.0.7, demake 0.4.25, echofield 0.2.15, fm1-amy 0.1.0, fm106, frodhes 0.9.16,
fumi 1.1.1, grainpiano 1.4, hera 1.1, hyp1 1.5.70, jamtrack 0.2.3, kawa 0.9, kitten 2.8, kwasub 1.2.8b, loafbreaker 0.9.104,
maku 1.0, manifold 1.0.7, mini-grain, mini-ju08 1.00, monk 0.10, noizdemons 666, opn1 2.0.1, orbit 1.0.1B, penumbra 1.14,
satie1 0.1.3-beta, shineon 3.5.2, sloopDX 4.0.2, smileyface 1.3.0, tonitor 2026.11.10, tribe 0.3-beta, tuna 1.2, zp12 3.0.
