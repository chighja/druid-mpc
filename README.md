<p align="center"><img src="branding/big1990-logo.png" alt="BIG1990" width="220"></p>

# Druid

A Prophet-5-style polyphonic synthesizer for Akai MPC standalone (MPC OS 3.10.1+, External Plugin Support), by BIG1990. An original design in that tradition, not an emulation of any specific instrument.


## Screens (approximate previews)
These are mock-ups rendered from the real skin graphics with sample values; the plugin runs on the MPC touchscreen (1280x628).

**DELAY**

![Druid DELAY](docs/previews/druid-delay.jpg)

**FILTER**

![Druid FILTER](docs/previews/druid-filter.jpg)

**MOD FX**

![Druid MOD FX](docs/previews/druid-mod-fx.jpg)

**MOD**

![Druid MOD](docs/previews/druid-mod.jpg)

**OSC**

![Druid OSC](docs/previews/druid-osc.jpg)

**PLAY EQ**

![Druid PLAY EQ](docs/previews/druid-play-eq.jpg)


## Sound engine
- 5 voices; **Poly** or **Unison** (one note on all five voices, with glide and optional legato).
- Oscillator A: saw, pulse or both, with pulse width. Oscillator B: saw, triangle, pulse or saw+tri, with semitone/fine tuning, keyboard on/off, and a **Low Freq** mode that turns it into a modulator. **Sync**, noise, and a **Drift** control for the slightly unstable analog feel.
- 24 dB resonant low-pass filter, envelope amount, key follow (Off/Half/Full), velocity; separate filter and amp ADSR.
- **Poly-Mod:** the filter envelope and oscillator B can modulate oscillator A frequency, oscillator A pulse width and the filter cutoff.
- **Wheel-Mod:** LFO (Tri/Saw/Square/Random, with onset delay) scaled by LFO Amount plus the mod wheel, routed to Freq A, Freq B, PW A, PW B and Filter.
- Effects: EQ, Phaser, Chorus, Delay (preset-controlled, off by default).

## Pages (MPC function keys)
OSC, FILTER (filter + both envelopes), MOD (poly-mod and wheel-mod), PLAY EQ (mode, glide, unison, EQ), MOD FX, DELAY.

## Presets (106, 9 banks)
Select with MIDI Program Change (0-105), or CC 3 (value 0-105) as a fallback. Patches lean on Prophet-5 traits: poly-mod, oscillator sync, pulse-width motion, unison solos and thick ensemble pads.
Glide is a 0-10 knob (4 is about 0.2 s); no preset goes above 4. Unison patches use last-note priority.
- **Lead Soft** (0-11, 12): Poly-Mod Whistle, Cheesy Solo, Pulse Width Lead, Hollow Reed, Wheel Mod Solo, Soft Sync Glide, Bowed Lead, Pan Flute, Melancholy Lead, Voice Box, Sine Lead, Slow Attack Solo
- **Lead Bright** (12-23, 12): Sync Scream, Sync Wheel Sweep, Poly-Mod Zap, Bright Unison Solo, Chorus Lead, Square Wave Cut, Fifth Sync, Metal Lead, Octave Pulse Solo, Lead Echo, Stadium Solo, Space Sync
- **Bass** (24-35, 12): Pop Bass 83, Tight Saw Bass, Fat Unison Low, Sync Growl, Pulse Width Bass, Rubber Band, Sub Pulse, Clank Bass, Low Brass Bass, Square Sequence, Hollow Bass, Poly Low Chords
- **Pad** (36-47, 12): Cheese Strings, Pulse Width Strings, Choir Aahs, Poly-Mod Bells Pad, Slow Filter Sweep, Sync Drift Pad, Dark Brass Pad, Glass Sheen, Dream Wash, Haunted Pad, Warm Poly Pad, Eerie Tone Pad
- **Synth** (48-59, 12): Hit & Hold Poly, Poly Saw Stack, Poly Pulse Sweep, Sync Poly Chords, Poly-Mod Gongs, Wheel Poly, Hollow Polysynth, Analog Stab Chord, Unison Beast, Noise Burst Synth, Poly Ensemble, Soft Triangle Poly
- **Keys** (60-71, 12): Electric Piano Mk, Clav Pulse, Pipe Organ, Harpsi Pluck, Tine Bell, Vibe Tremolo, Bright Honky, Poly Marimba, Soft Rhodes-ish, Lofi Keys, Chime Keys, Pad Piano
- **Motion** (72-82, 11): Sample & Hold Arp, Random Pitch Bleeps, Poly-Mod Rise, PWM Shimmer, Wind Chimes Wash, Noise Storm, Filter Wobble Pad, Sync Sweeper, Sci-Fi Computer, Phase Drone, Tremolo Strings Slow
- **Brass** (83-94, 12): Sweep Brass, Pop Horns, Poly Brass Stab, Big Section, Trumpet Solo, Trombone Slide, French Horn Warm, Fall Brass, Pulse Brass Chord, Sync Brass Bite, Slow Swell Horns, Low Brass Stack
- **Pluck** (95-105, 11): Poly Pizz, Gate Pluck, Poly-Mod Pluck, Muted Harp, Hand Drum Pluck, Sync Blip, Dub Stab, Wood Block, Echo Marimba, Thumb Piano, Square Tick

## 1.2.0 - new front panel

Redesigned screens: brushed-silver panel with chicken-head knobs, printed scales and rocker switches. Same sound and parameters as the previous version.

## Install
Copy the `BIG1990 - VST - Druid` folder into a folder named `VST2 Plugins` on your MPC drive (see INSTALL.txt in the zip).

## Notes
Tested in a scripted host on a computer. Not yet tested on MPC hardware: CPU load on 32-bit models (poly-mod to filter updates the filter more often), and whether the preset name label refreshes after a MIDI-driven change.

## Building
This folder is a plugin project for the [MPC Plugin Builder SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk). Copy it to `plugins/Druid` inside a checkout of the SDK, then:

    python3 tools/build.py plugins/Druid
    python3 tools/validate.py plugins/Druid
    python3 tools/package.py plugins/Druid

- `releases/` holds the last packaged build (druid-1.1.1-mpc.zip).
- `presets/` has the preset specs and generator scripts. `gen_presets.py` writes `src/presets.inc`. The measure/sweep scripts in `presets/tests/` normalise and check preset loudness with a scripted host (paths inside are for the original workspace).
- `tools/art2/` and `tools/gen/` generate the skins and page backgrounds. The logo is in `branding/` and the fonts are in `tools/fonts/`; some scripts still point at absolute paths from the original workspace, so adjust those if you re-run them.
