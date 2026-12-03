---
id: gemini/game-components-design/2026-10-12-spec-audio-spectrum-conductor
stream: game-components-design
runner: gemini-spark
title: Component Specification - Audio Spectrum Conductor - 2026-10-12
date: 2026-10-12
drive: https://docs.google.com/document/d/1wFJ56JdRAxmiSzVXQ0_BJSHovr7lpGjssG3NigMSJ3E
brief: unknown
status: summarized
links:
- gemini/game-components-design/2026-10-09-master-document | builds-on | INFERRED
- components/utility/BeatClock.component.json | covers | EXTRACTED
- components/ui/NoteHighway.component.json | covers | EXTRACTED
- genres/rhythm.genre.json | covers | EXTRACTED
---
## Summary
A design spec for a presentation-only component, the Audio Spectrum Conductor, that listens to the master audio output and turns it into four smoothed loudness levels (sub-bass, bass, midrange, treble) for stage lights, equalizer pillars, particles and bloom. It lays out the signal path in our terms: split the spectrum into four log-spaced bands, average each band, convert to decibels, smooth with a fast rise and slow fall, then normalize against a rolling average so quiet and loud tracks both fill the visual range. It insists the component is a passive read-only tap that never affects playback, timing truth, hit testing or scoring. It ties in to the rhythm pack (beat clock, note highway, rhythm genre), describes how stage assets should be named and driven, and sketches Roblox, Unity and Godot versions. The library has no descriptor for it yet, so it is a planned component.

## Key points
- Status: planned, no descriptor in the library; no id is given in the spec, so it is filed as presentation.audio_spectrum_conductor.
- Proposed inputs: a read-only tap on the master or a sub-mix audio bus; beat phase and tempo from the beat clock; a genre profile from the rhythm genre (band weights, gain curves); tuning values for attack time (10 ms default), decay time (180 ms default), rolling window length, gain multiplier, FFT size and sample rate.
- Proposed outputs: four normalized band levels from 0 to 1 (about 20 to 60 Hz, 60 to 250 Hz, 250 Hz to 4 kHz, 4 to 20 kHz), offered as one four-value vector for shaders, plus derived drives for a 32-pillar equalizer rail, a subwoofer pulse scale and a bass-driven emission intensity.
- Proposed events: none named; the levels are read every frame rather than announced.
- Proposed dependencies: the engine's spectrum analyzer on the audio bus, utility.beat_clock, and the rhythm genre profile; ui.note_highway is named as a consumer of the band levels.
- Boundary: presentation only, with no dependency on game timing truth, physics or score, so dropped analysis frames cannot change gameplay.
- Asset conventions: a stage root with a subwoofer socket and a rail system of 32 pillars whose height follows the band levels.

## Unverified or open
- No file in the library mentions a spectrum conductor at commit 1ad6991, so none of the proposed contract exists yet; another helper's notes record this component as removed from the 2026-10-13 report, which this note treats as planned instead.
- The spec says the pipeline has four stages but lists six steps.
- The three engine sketches do not match the stated math or each other: the Roblox one skips the decibel step and normalizes by a rolling average of the summed bands with a fixed factor; the Unity and Godot ones skip the rolling normalization and map decibels into 0 to 1 over 80 dB and 60 dB ranges respectively. Outputs would differ by engine.
- It claims no dependency on timing truth yet wants beat phase and tempo from the beat clock to change its smoothing; that is fine as a read-only cue but should be stated as such.
- Claims about the rhythm pack are not reflected in today's descriptors: ui.note_highway takes no band levels, and the rhythm genre file has no per-style audio presets (for example electronic versus acoustic).
- The asset section is labeled as Blender but its shader binding uses a Unity-style material property call; the named stage image and node hierarchy were not checked.
- The doc's export is partly garbled (broken code blocks and a diagram split across lines).
