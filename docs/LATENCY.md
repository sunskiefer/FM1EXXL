# FM1EXXL latency (measured 2026-12-06, offline)

How long after a note reaches FM1EXXL its sound starts, for each of the 190 firmwares in engines pack 0.2.1.

**How it was measured** (`tools/latency.js`): each firmware's own code (the `.rfm1` the `.fm1x` engines are built from) is booted twice the way the plugin boots it and run in step in 128-frame blocks at 44.1 kHz, the plugin's block size, ticking 1 ms at a time like `Fw::block()`. One copy gets a note (channel 1, note 60, or 36 if 60 does nothing) at the start of a block, where the plugin hands the track's MIDI to the firmware. The firmwares are deterministic, so the first sample where the two copies differ is the moment the note is heard; this also works for firmwares that drone or play on their own. Four tries per firmware, each at a different point of the firmware's 1 ms tick: the table gives the best and worst.

This is the time inside FM1EXXL: from the note arriving to the sound leaving the plugin. MPC adds its own audio buffer on top, the same for every plugin.

## Summary

| Group | Firmwares | Note to sound |
|---|---|---|
| Fast | 89 | 5 ms or less (median worst case 2.9 ms) |
| Within 50 ms | 46 | 5 to 48 ms: these firmwares read MIDI in their slower loops (median worst case 8 ms) |
| Waits for its own step or beat | 7 | the note starts on the firmware's next step (arpeggiators, sequencers): a musical delay, by design |
| Slow | 6 | over 50 ms |
| No response to a note | 42 | ignore notes 60 and 36 on channel 1 (sequencers and drum machines that play their own patterns, or need another channel / note) |

**MIDI path in the plugin:** the plugin adds no buffering. A note is handed to its firmware at the start of the 128-frame block it arrives in (2.9 ms; MIDI is not sample-accurate, so a note can sound up to 2.9 ms *early*, never late, against its exact place in the block), and the firmware reads it at its next 1 ms tick. Everything above that is the firmware itself (its own MIDI reading, audio buffers, envelopes or step timing), the same as in EFM Rack.

**Four machines at once:** each machine runs its own firmware in the same block, one after the other, so the note-to-sound time of a firmware is the same alone or with three others. What four together change is the CPU load: if the four firmwares together need more than the block's time, MPC drops audio (clicks), which can feel like lag. CPU per firmware was measured here only on a desktop (not on a Force), as a relative guide: median 44 µs per block, heaviest deep-field 302, hortator 270, astra 258, ruido 187.

## Every firmware

| Firmware | Best ms | Worst ms | Group | CPU µs/block (desktop, relative) |
|---|---|---|---|---|
| 386dx-2.0 | 4.4 | 7.3 | within 50 ms | 61 |
| a22-0.1.0 | 3.7 | 6.6 | within 50 ms | 76 |
| aether-fm1-2.0.4 | 0.1 | 3.0 | fast | 56 |
| after-images-3.1 | 0.2 | 3.1 | fast | 72 |
| amb-1.3.2-rack | 121.8 | 131.9 | slow | 46 |
| amb-pond-0.1.2 | 164.7 | 179.8 | slow | 41 |
| amenity-2.1.1 | - | - | no note response | 29 |
| arctic-scream-2.1.4 | 30.6 | 33.5 | within 50 ms | 123 |
| arcturus-s6-1.7 | - | - | no note response | 58 |
| arp-wav-09-1.0.7 | - | - | no note response | 60 |
| artihive-2.0.6 | - | - | no note response | 48 |
| ass-id-1.0 | 0.2 | 3.1 | fast | 9 |
| astra-0.1 | 0.0 | 2.9 | fast | 258 |
| atek303-1.4 | 0.2 | 3.1 | fast | 26 |
| aurora-0.8.0 | 1.2 | 4.1 | fast | 61 |
| b3-organ-0.7 | 0.4 | 3.4 | fast | 51 |
| baile-0.3 | 0.0 | 2.9 | fast | 60 |
| blues-box-2.3.0 | 0.2 | 3.1 | fast | 48 |
| bytemania-1.3.2 | 0.1 | 3.0 | fast | 39 |
| caravel-1.1.0 | 0.0 | 0.0 | fast | 46 |
| carnac-os-0.9.6 | 3.4 | 6.3 | within 50 ms | 69 |
| castletunia-1.4.1 | - | - | no note response | 55 |
| chipbox-1.5.5 | - | - | no note response | 44 |
| choralroot-0.46-clean | 1.4 | 1.4 | fast | 39 |
| clair-piano-1.0.1 | 0.0 | 2.9 | fast | 19 |
| clavioline-1.3 | 8.5 | 11.4 | within 50 ms | 48 |
| clipper-1.3.1 | 0.8 | 3.7 | fast | 49 |
| collapse-0.3.2 | 0.1 | 0.1 | fast | 50 |
| conductor-1.0 | 2.8 | 5.7 | within 50 ms | 41 |
| coralflower-0.7.1 | 3.6 | 3.6 | fast | 138 |
| cs-1-2026.10.22 | 2.0 | 4.9 | fast | 57 |
| ctl-1-1.0.3 | 0.4 | 3.3 | fast | 6 |
| cultbox-1.2 | 0.4 | 3.3 | fast | 96 |
| dabke-0.18 | 2.9 | 5.9 | within 50 ms | 27 |
| deep-field-1.11 | 4.0 | 6.9 | within 50 ms | 302 |
| del-rio-1.0.1 | - | - | no note response | 10 |
| dog-5-0.5.1 | - | - | no note response | 166 |
| drift-0.9.6 | 0.8 | 0.8 | fast | 14 |
| drumlab-0.1.3-beta | 0.0 | 2.9 | fast | 131 |
| drumtonic-0.9.7 | 1.5 | 4.4 | fast | 95 |
| dub-1.5.0 | 143.4 | 204.4 | waits for its own step / beat | 58 |
| duell-1.3.6 | 0.0 | 0.0 | fast | 34 |
| dungeontracker-1.5 | 0.0 | 0.0 | fast | 38 |
| dx747-0.1 | 3.5 | 3.5 | fast | 34 |
| echofield-0.2.15 | - | - | no note response | 43 |
| elixir-1.5.4 | 1.5 | 1.5 | fast | 36 |
| estampie-0.4.0 | 3.2 | 3.2 | fast | 17 |
| evil-genius-0.1.4 | 0.7 | 0.7 | fast | 143 |
| felucca-1.8.2 | 0.0 | 0.0 | fast | 24 |
| fimba-0.7.0 | 2.9 | 5.8 | within 50 ms | 20 |
| fizz-0.13.0 | 0.8 | 0.8 | fast | 67 |
| flat-20-0.3.2 | 11.5 | 14.5 | within 50 ms | 151 |
| fm-1-again-1.0.4 | 5.6 | 8.5 | within 50 ms | 14 |
| fm-1-chimera-vocal-0.9.0 | 15.0 | 17.9 | within 50 ms | 6 |
| fm-1-sid-0.3 | - | - | no note response | 57 |
| fm1-800-0.12.5 | 0.0 | 0.0 | fast | 39 |
| fm1-trax-0.9.5 | - | - | no note response | 88 |
| fm1-yoga-1.0 | - | - | no note response | 23 |
| fmav-1-0.6.4 | 0.6 | 3.8 | fast | 82 |
| fmel-1-1.3 | 6.5 | 9.7 | within 50 ms | 100 |
| fmini-2.6.0 | 0.0 | 0.0 | fast | 37 |
| fmkick-0.5.1 | 2.9 | 5.8 | within 50 ms | 16 |
| fmlarynx-0.4.2 | 0.9 | 3.8 | fast | 6 |
| fmy262-0.8.3 | - | - | no note response | 19 |
| fomni-0.5 | 2.9 | 5.8 | within 50 ms | 9 |
| frasil-3.4.1 | 75.4 | 109.2 | slow | 42 |
| freitakt-1.0.1 | - | - | no note response | 117 |
| frodhes-0.9.14 | 0.8 | 3.7 | fast | 59 |
| gabberkix-1.1.0 | 0.0 | 2.9 | fast | 13 |
| ghoulbox-2.4 | 3.2 | 3.2 | fast | 17 |
| gio-1-0.3.1-beta | - | - | no note response | 21 |
| glitch-2.0.2 | 0.1 | 3.0 | fast | 60 |
| golana-1.3 | 0.0 | 0.0 | fast | 13 |
| golf-1.0 | 2.9 | 5.8 | within 50 ms | 15 |
| grain-piano-1.4 | 2.9 | 11.6 | within 50 ms | 16 |
| grimm-2.0.2 | 0.1 | 3.0 | fast | 55 |
| guitchordi-0.1.0-beta.1 | - | - | no note response | 11 |
| gwaan-1-0.4.3 | 0.1 | 3.0 | fast | 68 |
| h1-0.4.0 | 3.7 | 6.6 | within 50 ms | 77 |
| hadal-1-1.0.1 | 5.1 | 8.0 | within 50 ms | 85 |
| hawk-chua-2.1.7 | 21.6 | 21.6 | within 50 ms | 21 |
| hera-1.1 | 0.6 | 3.5 | fast | 43 |
| hortator-1.0.1 | - | - | no note response | 270 |
| hyp-1-1.5.54 | - | - | no note response | 14 |
| insert-coin-0.9 | - | - | no note response | 38 |
| j6-1.4.0 | 0.3 | 3.2 | fast | 8 |
| jamtrack-0.2.3 | 7.9 | 16.6 | within 50 ms | 28 |
| jiant-fm-10.26 | 0.0 | 0.0 | fast | 123 |
| juicy-0.1 | - | - | no note response | 74 |
| k-wasub-1.1.03 | 171.2 | 232.2 | waits for its own step / beat | 69 |
| karma-3.1.5 | 1.2 | 4.1 | fast | 11 |
| kawa-0.9 | 0.0 | 2.9 | fast | 74 |
| kris-jangle-0.15 | - | - | no note response | 37 |
| kurzhaar-der-basshund-1.1 | - | - | no note response | 181 |
| loaf-breaker-0.9.73 | 4.4 | 7.3 | within 50 ms | 26 |
| loom-0.20.3 | - | - | no note response | 33 |
| loopheads-0.1.2 | 11.2 | 14.1 | within 50 ms | 110 |
| m-vance-2.7.1 | 4.0 | 47.5 | within 50 ms | 43 |
| m-vsynth2-1.5.2 | 3.3 | 46.8 | within 50 ms | 91 |
| makohai-1.4 | 0.2 | 3.1 | fast | 50 |
| manifold-1.0.7 | 1.9 | 4.8 | fast | 31 |
| matryoshka-1.24.1 | 2.9 | 3.0 | fast | 66 |
| mb-1-0.25.1 | 0.2 | 0.2 | fast | 34 |
| melodee-1.6.1 | 0.2 | 1.6 | fast | 47 |
| metronome-0.4 | - | - | no note response | 6 |
| mighty-arcade-1.0 | - | - | no note response | 44 |
| mighty-arp-1.5 | 338.1 | 651.1 | slow | 33 |
| mini-ju08-08-1.00 | 0.1 | 0.1 | fast | 37 |
| minitone-1.0.5 | 0.1 | 0.1 | fast | 38 |
| mnm1-1.0.1 | - | - | no note response | 121 |
| modular-koi-0.1 | 0.1 | 0.1 | fast | 14 |
| mono2k-1.13 | 0.4 | 0.4 | fast | 24 |
| monohull-0.2.0 | 0.3 | 3.2 | fast | 40 |
| mope-1-0.5.0 | 4.1 | 7.1 | within 50 ms | 50 |
| morpheus-1.0.0 | 2.1 | 5.0 | fast | 54 |
| morse-0.8 | 3.0 | 5.9 | within 50 ms | 5 |
| moss-1-1.0 | 0.0 | 3.0 | fast | 52 |
| mpyre-1.0.3 | - | - | no note response | 13 |
| mumble-0.1.1 | - | - | no note response | 7 |
| mutabledreams-2.4 | 17.3 | 20.2 | within 50 ms | 59 |
| mvane-yard-0.15 | 0.1 | 3.0 | fast | 16 |
| nachtfahrt-1.0.2 | 3.1 | 6.0 | within 50 ms | 31 |
| niagaradrift-0.3.1 | - | - | no note response | 10 |
| obervave-3.5.2 | 339.7 | 400.6 | waits for its own step / beat | 67 |
| obscura-line-1.0 | - | - | no note response | 53 |
| obssynth-fm-1-0.2.0 | 2.9 | 5.8 | within 50 ms | 116 |
| offworld-0.5.0 | 11.6 | 26.1 | within 50 ms | 47 |
| opn-1-2.0.1 | - | - | no note response | 67 |
| orbit-1.0.0 | 0.7 | 3.7 | fast | 23 |
| orgigs-1.1 | 0.2 | 3.1 | fast | 44 |
| p-vox-1.1-7869-fm1 | 0.0 | 2.9 | fast | 43 |
| paperlagoon-1.1 | - | - | no note response | 25 |
| patchwerk-1.0.3 | 4.9 | 7.8 | within 50 ms | 38 |
| penumbra-1.9 | 7.5 | 10.5 | within 50 ms | 162 |
| perf1-1.1.0 | 11.0 | 13.9 | within 50 ms | 89 |
| ping-os-1-1.0.1 | 5.1 | 8.0 | within 50 ms | 165 |
| plissken-0.31 | 5.9 | 8.8 | within 50 ms | 15 |
| polly-0.6.4-rack | 0.4 | 3.3 | fast | 7 |
| prophet-67-1.4 | 0.7 | 0.7 | fast | 18 |
| pulhra-1.5.1 | 0.0 | 0.0 | fast | 24 |
| purplemonkey-0.12 | 0.6 | 0.6 | fast | 15 |
| quantum-gammawave-4.1.0 | 0.0 | 0.0 | fast | 46 |
| quartet-3.1 | 0.0 | 2.9 | fast | 67 |
| quartz-0.10 | - | - | no note response | 23 |
| rainbow-mode-1.1.5-rb | 0.1 | 0.1 | fast | 108 |
| rand-1.0.1 | 0.0 | 0.0 | fast | 55 |
| ravel-1.48.0 | 3.0 | 5.9 | within 50 ms | 60 |
| remotefm1-0.4.0 | 3.2 | 6.1 | within 50 ms | 23 |
| rhinotiger-1.1 | 334.6 | 395.5 | waits for its own step / beat | 40 |
| rhythmer-0.1.0-beta.2 | 0.0 | 8.8 | within 50 ms | 64 |
| ruido-0.7.2 | - | - | no note response | 187 |
| rupture-2.0.14 | - | - | no note response | 9 |
| s1vave-2.0.1 | 340.3 | 401.2 | waits for its own step / beat | 152 |
| samsara-1.0.0 | - | - | no note response | 26 |
| scintilla-0.3.3 | 7.3 | 10.2 | within 50 ms | 38 |
| sid-1-1.0.1 | 0.0 | 2.9 | fast | 77 |
| sidj-1.5.1 | - | - | no note response | 19 |
| sidou-2.0.0 | 482.2 | 543.1 | waits for its own step / beat | 55 |
| sill-1.0.4-c5cfe9e | 0.0 | 0.0 | fast | 59 |
| sillage-2.2.2 | 0.0 | 0.0 | fast | 28 |
| six-machines-0.1.6 | - | - | no note response | 26 |
| skiff-2.7 | 0.0 | 0.0 | fast | 51 |
| skiff-atlatl-1.2.5 | 0.1 | 0.1 | fast | 15 |
| sloop-2.8.5 | 0.8 | 3.7 | fast | 27 |
| smileyface-1.1.5 | 0.0 | 2.9 | fast | 94 |
| spellbox-0.3 | - | - | no note response | 7 |
| splitmilk-1.0 | 136.4 | 197.4 | waits for its own step / beat | 45 |
| sq-80-128-test | 14.8 | 25.7 | within 50 ms | 9 |
| stack-4.01-beta | 1.2 | 4.1 | fast | 9 |
| stallion-1.1 | 0.8 | 3.7 | fast | 33 |
| stranger-synth-0.8.0 | 9.3 | 18.0 | within 50 ms | 30 |
| sy1-1.0.0 | 2.9 | 5.9 | within 50 ms | 13 |
| tack-0.15.0 | 0.0 | 2.9 | fast | 44 |
| tastywaves-1.0.1 | 1.0 | 3.9 | fast | 108 |
| tekstuur-2.0 | 23.6 | 32.1 | within 50 ms | 14 |
| tessera-3.7.6 | 0.6 | 2.0 | fast | 51 |
| textura-0.3.1 | - | - | no note response | 52 |
| tonitor-0.55 | 0.1 | 3.0 | fast | 16 |
| trapstation-os-1.1.0.2 | 0.1 | 0.1 | fast | 26 |
| vector37-0.3.2 | 959.1 | 999.7 | slow | 47 |
| vesper-2.0.2 | 3.5 | 6.4 | within 50 ms | 15 |
| viber-1.2 | 0.0 | 0.0 | fast | 47 |
| vnl-1-0.9.2 | - | - | no note response | 43 |
| volna-1.1 | 0.1 | 3.0 | fast | 44 |
| wanderer-1.4.0 | 0.2 | 3.1 | fast | 49 |
| x0x-1.3 | - | - | no note response | 102 |
| yehnah-0.2.0 | 1.1 | 1.1 | fast | 131 |
| zen1-1.2 | 3.0 | 5.9 | within 50 ms | 171 |
| zenith-1-1.0 | 143.3 | 167.1 | slow | 82 |
| zodiac-1.0.0 | 0.1 | 2.9 | fast | 85 |
