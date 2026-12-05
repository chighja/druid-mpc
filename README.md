# Druid

A Prophet-style 8-voice polyphonic synthesizer for Akai MPC standalone (MPC OS 3.10.1+, External Plugin Support), by BIG1990. An original design in that tradition, built on the Profit-08 engine.

## Sound engine
Druid 3 runs on the **Profit-08 engine** by sd88me ([mpc-vst-profit8](https://github.com/sd88me/mpc-vst-profit8), GPL-3), which models the analog behavior of a classic 8-voice two-oscillator polysynth. Druid keeps its own controls, pages, skin and 106 presets; every control is translated into the engine's program on the fly. Druid is not affiliated with, or endorsed by, the makers of any instrument its engine was modelled on.
- 8 voices; **Poly** or **Unison** (one note on every voice; Detune picks the engine's unison spread), glide and optional legato. Mono sounds use last-note priority.
- Oscillator A: saw or pulse (with width). Oscillator B: saw, triangle, pulse or saw+tri, semitone/fine tuning, keyboard on/off. **Sync**, noise, and a **Drift** control (the engine's slop).
- 4-pole resonant low-pass (Band-pass mode selects the 2-pole), envelope amount and invert, key follow, velocity; separate filter and amp ADSR.
- **Poly-Mod:** an envelope routed to Freq A, PW A or the filter. **Wheel-Mod:** LFO (Tri/Saw/Square/Random) scaled by LFO Amount plus the mod wheel, routed to Freq A/B, PW A/B and Filter.
- Effects: Phaser and Chorus (preset-controlled, off by default).
- Druid 2's Osc B Low-Freq mode, PM Osc B and LFO Delay were removed (the engine has no equivalent). Parameter numbering changed, so projects saved with 2.x will not load correctly.

## Pages (MPC function keys)
OSC, FILTER (filter + both envelopes), MOD (poly-mod, LFO and wheel-mod), PLAY (mode, glide, unison), MOD FX (chorus, phaser).

## Presets (422, 4 banks)
Patch names follow the 256-program factory list of the instrument the Profit-08 engine models (banks F1 and F2) plus two community banks (T = a 128-name bank, C = classic re-creations); the sounds themselves are original Druid patches written for each name by type (bass, lead, sync, pad, strings, brass, keys, organ, bell, pluck, percussion, fx), then level-balanced. No program data from any of those banks is used or shipped. Select from the MPC's preset list.
- Patches that relied on the original's step sequencer, arpeggiator or second layer (names like "Seq", "Arp", "A&B") are single-layer sounds without the sequence: Druid has neither.
- Glide never exceeds 4 on any patch. Mono and unison sounds use last-note priority.
- "Basic Patch" (F1-128) is the engine's init program.

## Install
Copy the `BIG1990 - VST - Druid` folder into a folder named `VST2 Plugins` on your MPC drive (see INSTALL.txt in the zip).

## Notes
Tested in a scripted host on a computer. Not yet tested on MPC hardware: CPU load on 32-bit models (poly-mod to filter updates the filter more often), and whether the preset name label refreshes after a MIDI-driven change.

## License
GPL-3.0-or-later (Druid 3 incorporates the GPL-3 Profit-08 engine). Druid 2.x and earlier were MIT. Source for the engine and the wrapper is in this repository.
