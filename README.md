# Druid

A Prophet-style 8-voice polyphonic synthesizer for Akai MPC standalone (MPC OS 3.10.1+, External Plugin Support), by BIG1990. An original design in that tradition, built on the Profit-08 engine.

## Sound engine
Druid 3 runs on the **Profit-08 engine** by sd88me ([mpc-vst-profit8](https://github.com/sd88me/mpc-vst-profit8), GPL-3), which models the analog behavior of a classic 8-voice two-oscillator polysynth. Druid keeps its own controls, pages, skin and 106 presets; every control is translated into the engine's program on the fly. Druid is not affiliated with, or endorsed by, the makers of any instrument its engine was modelled on.
- 8 voices (a layered or split program shares them between its layers); **Poly** or **Unison** (one note on every voice; Detune picks the engine's unison spread), glide and optional legato. **Note Priority** (Low / High / Last, default Last) decides which held note sounds in Unison; Poly plays every note.
- Oscillator A: saw or pulse (with width). Oscillator B: saw, triangle, pulse or saw+tri, semitone/fine tuning, keyboard on/off. **Sync**, noise, and a **Drift** control (the engine's slop).
- 4-pole resonant low-pass (Band-pass mode selects the 2-pole), envelope amount and invert, key follow, velocity; separate filter and amp ADSR.
- **Poly-Mod:** an envelope routed to Freq A, PW A or the filter. **Wheel-Mod:** LFO (Tri/Saw/Square/Random) scaled by LFO Amount plus the mod wheel, routed to Freq A/B, PW A/B and Filter.
- Effects: Phaser and Chorus (preset-controlled, off by default).
- Druid 2's Osc B Low-Freq mode, PM Osc B and LFO Delay were removed (the engine has no equivalent). Parameter numbering changed, so projects saved with 2.x will not load correctly.

## Pages (MPC function keys)
OSC, FILTER (filter + both envelopes), MOD (poly-mod, LFO and wheel-mod), PLAY (mode, glide, legato, unison, note priority), MOD FX (chorus, phaser).

## Presets (422, 4 banks)
Each preset is a real 384-byte program, loaded into the engine as it is: both layers, split/stack modes, all four LFOs, the mod matrix, envelope 3, the gated sequencer and the arpeggiator (these follow the MPC's tempo and transport). The Druid controls show the closest equivalent of the loaded program, and moving a control changes just that part of the sound.
- **F1 / F2:** the 256-program factory set (Prophet '08 Programs v1.0). **T:** Terris bank 1 (128). **C:** the 38 classic re-creations of the Jonas Sjostrom bank. These programs belong to their authors; this repository ships them only for use with Druid, and they are not covered by the GPL.
- 16 programs that make their sound with a self-oscillating filter and both oscillators off get a tiny noise seed so the engine starts them. Nine still stay silent or nearly so in this engine: F1-016 Aliens, F1-053 Blip, F2-069 Dial Tonez, F2-084 SilentMovie, T-114 Synth Jaw Harp, T-115 High Bell, C-012 Classic ToyPiano, C-033 Classic Alien and C-038 Classic Reso Bells.
- Programs are chosen from the MPC's preset list. MIDI program change and bank select are ignored. Preset volume was balanced per program.
- "Basic Patch" (F1-128) is the engine's init program.

## Install
Copy the `BIG1990 - VST - Druid` folder into a folder named `VST2 Plugins` on your MPC drive (see INSTALL.txt in the zip).

## Notes
Tested in a scripted host on a computer. Not yet tested on MPC hardware: CPU load on 32-bit models (poly-mod to filter updates the filter more often), and whether the preset name label refreshes after a MIDI-driven change.

## License
GPL-3.0-or-later (Druid 3 incorporates the GPL-3 Profit-08 engine). Druid 2.x and earlier were MIT. Source for the engine and the wrapper is in this repository.

## 3.3.0

- New **Note Priority** switch on the PLAY page: Low, High or Last. It applies in Unison mode; Legato still controls retriggering. Default is Last, as before.
