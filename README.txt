ACCESSIBLE JS PLUGINS FOR REAPER - VERSION 5.2
==================================================

Contents (25 files):
  18 audio effects          Accessible_*.jsfx (AutoLeveler, BreathReducer, Compressor, DeEsser, Delay, EnvelopeShaper,
                            EQ, Filter, HissReducer, HumRemover, Limiter, NoiseGate, PlosiveTamer, Reverb, StereoWidener,
                            TransientShaper, VoiceClarity, WarmthSaturator)
  3 music tools             Accessible_LoopChordBuilder.jsfx (drum and chord patterns),
                            Accessible_SwarmandalArp.jsfx (Swarmandal, arpeggiator, sequencer),
                            Accessible_RagaAutoTune.jsfx (pitch correction)
  1 script                  Accessible_LoopChordBuilder_TimeSignature_Sync.lua (sets REAPER's time signature for the
                            Loop and Chord Builder)
  USER_MANUAL.txt           Full user manual (open it in any text editor or with a screen reader)
  PATTERN_LIST.txt          All drum and chord patterns of the Loop and Chord Builder with their numbers
  (LoopChordBuilder_source  Python files that build the Loop and Chord Builder and add presets; not needed in REAPER)

Install:
  1. In REAPER: Options > Show REAPER resource path in explorer/finder.
  2. Copy the folder "AccessibleJSPlugins" into the "Effects" folder.
  3. Restart REAPER (or press F5 in the FX browser). Type "Accessible" in the FX search box: all 21 plugins are listed.
  4. Script: Actions > Show action list > New action > Load ReaScript > choose the .lua file. Run it once to start, again to stop.
  Upgrading: delete these old files from the AccessibleJSPlugins folder if they are still there:
  Indian_Swarmandal_Arp_Sequencer.jsfx, Raga_AutoTune.jsfx, Indian_Beat_Chord_Builder.jsfx,
  Accessible_RealtimeLoopBuilder.jsfx and Accessible_LoopBuilder_TimeSignature_Sync.lua.

Changes in version 5.2:
  - New plugin: Accessible Envelope Shaper. Fades, "the sound goes inside and comes back out", far and near, pan and
    pulses, without drawing an envelope. Choose a preset, and every clip on the track gets the shape. It can also work
    on one marked place, or repeat with the beat. See section 6.21 of the manual.
  - Filter: an envelope on the Low-pass cutoff did nothing while Mode was "High-pass only" (the setting of a new Filter),
    and the same for the High-pass cutoff in "Low-pass only". Now moving a cutoff switches its filter on.
    If an old project has such an envelope, you will hear it now; delete the envelope if you do not want it.
  - Filter: two new sliders for envelopes, Low-pass inside (percent) and High-pass inside (percent). 0 is the normal sound,
    100 is fully inside. They work in every Mode. Two more sliders set how far inside goes, and Inside move time makes the
    movement for you, so the envelope needs no slopes. 5 new presets, "Inside and Out", after Custom.
  - Filter: moving a cutoff is smooth now. Before, it moved in small steps that could be heard.
  - EQ: every band name now begins with Bass, Mid or High. The bands, their order and values are the same.
  - Saved projects and presets keep their settings.

Changes in version 5.1.1:
  - Limiter: the gain now waits for the lookahead time before it starts to rise again. Before this, a short
    loud peak could reach the output while the gain was already rising, so it went past the ceiling and was cut
    hard (a small click or crackle). Now short peaks stay under the ceiling without that hard cut.
  - Every plugin header says version 5.1.1.

Changes in version 5.1:
  - One naming scheme for every plugin: file names begin with "Accessible_", plugin names with "Accessible".
    Indian_Swarmandal_Arp_Sequencer.jsfx is now Accessible_SwarmandalArp.jsfx ("Accessible Swarmandal Arpeggiator") and
    Raga_AutoTune.jsfx is now Accessible_RagaAutoTune.jsfx ("Accessible Raga AutoTune"). A project saved with the old
    file shows that effect as missing: add the new one and set it again.
  - Short slider names in every plugin: a name and a unit, for example "Threshold (dB)" instead of
    "Threshold (dB) - sound louder than this is compressed". Readouts end with "readout". The manual explains every
    slider. Slider order and values are unchanged, so saved projects and presets keep their settings.
  - Every plugin has the same header: author Accessible JS Plugins, version 5.1.
  - The old plugins and the old Loop and Chord Builder versions (2 and 4) are removed.

Changes in version 5.0:
  - Accessible Loop and Chord Builder rebuilt with two pattern lists: Drums (3086 patterns, 43 styles) and Chords
    (2613 patterns, 37 styles), all 75 talas and meters. Short names with the time signature first, for example
    "8/4 Keherwa - Theka" or "7/8 3+2+2 - Rock". Ten short settings: Drums, Chords, Start, Fill, Feel, Swing,
    Humanize, Split key, Drum sounds, Learn sound, plus the Chord now readout.
    Drums use GM notes on channel 10; Learn sound fixes a wrong sound with one key press (also for tabla plugins).
    Chords: one key = major, add the minor third for minor or the seventh for a seventh chord; the chord changes at once.
    The crash on sam plays only at the start and after fills. New styles: Samba, Reggaeton, Afrobeat, Country, Metal,
    Lo-fi, Dhol tasha, Arp 1-5-8, Piano ballad, Reggaeton chords. PATTERN_LIST.txt lists every pattern.
    Tested with sforzando and an Indian drum kit SFZ: the pattern starts at once on the key press, a pad chord sounds
    at once (also in the middle of a cycle), and the velocities are a little lower so loud kits clip less.
    (The version 4 looper was removed in version 5.1.)
  - Accessible_Reverb: more natural - the wall reflections follow the pre-delay and are a little darker, and deep bass
    no longer builds up in the tail. 7 new presets: Bhajan - Temple Hall, Carnatic - Concert Hall, Ghazal - Warm Room,
    Film Song - Lush Plate, Voice Over - Dry Room, Harmonium or Keys - Room, Natural - Small Studio.
  - Accessible_Delay: new Tape feel slider (gentle wobble, warmth, soft saturation); every echo, also the first, gets
    the low cut and high cut. 5 new presets: Bhajan - Hall Echo, Film Song - Lush Stereo Echo, Ghazal - Soft Echo,
    Flute - Airy Echo, Speech - Room Thickener.
  - Accessible_HissReducer: Learn hiss sets the threshold for you; soft knee and a steady detector, so the background
    does not "breathe". 3 new presets: Phone Recording, Laptop Microphone, Natural - Very Gentle.
  - Accessible_NoiseGate: closes with a natural fade (gain moves in dB). 3 new presets: Voice - Natural Soft Close,
    Tabla or Percussion, Harmonium Bleed Reduction.
  - Note: in these four plugins the new presets come before Custom, so Custom has a higher number. An old project saved
    with Custom keeps its own slider values, but its preset list shows a new preset name until you choose again.

Changes in version 4.0:
  - Accessible Loop and Chord Builder made simpler: 5 settings instead of 18 - Tala / time signature, What I am looping
    (Drum beat, Chords, Melody), Loop length, Grid, Undo and clear keys - plus one readout (Notes in the loop).
    "What I am looping" sets the note length and add/replace by itself. Undo and Clear are two keys next to each other
    (default 21 and 22, the lowest keys of an 88-key piano).
  - Fixed: in projects with an x/8 time signature (7/8, 6/8, 12/8) the loop ran at the wrong length, because REAPER
    counts the beat position in eighth notes there. The plugin now converts it to quarter notes.
  - Time signature script: reads the time signature straight from the chosen tala; no extra settings are needed.

Changes in version 3.0:
  - Accessible Loop and Chord Builder rebuilt as a looper: what you play becomes the loop. Your notes (your own drum
    sounds, your own chords) are moved onto the grid and repeat in every cycle; play more to add to the loop, or choose
    Replace for chord changes. Undo key (last cycle) and Clear key. One list of 75 talas and meters with the time
    signature first (or REAPER's own time signature), loop length 1 to 8 cycles, grids from every matra to 16 per matra
    including tisra, khanda, misra and sankeerna. 18 sliders instead of 42. The ready-made pattern lists are removed.

Changes in version 2.0:
  - Removed: Indian_Beat_Chord_Builder and Accessible_RealtimeLoopBuilder (replaced by the Loop and Chord Builder).
  - Time signature script: rewritten for the new plugin. Running it again stops it without REAPER's "already running"
    question, and it checks four times a second instead of on every screen refresh.
  - Accessible_Reverb: the early reflections could read outside their buffer at 352.8 kHz and 384 kHz (large room size).
  - Accessible_Delay: the delay time readout now shows the real time when a long note value is limited to 3.1 seconds.
  - Accessible_StereoWidener: the correlation readout now measures the output, so it follows the width you set.
  - Accessible_HumRemover: now uses true notch filters. The old deep peak cuts also took about 3 dB from notes near the hum
    harmonics (for example A at 220 Hz); now only the hum frequencies are removed.
  - Raga AutoTune: wrong notes in four presets fixed - Puriya Dhanashree (komal Dha), Desh (Dha added),
    Jog (komal Ga added), Malkauns and Hindolam (komal Ni instead of shuddha Ni).
  - Manual updated: section 6.18 is the Loop and Chord Builder (with a Kannada quick start).
