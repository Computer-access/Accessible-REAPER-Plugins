# One naming scheme for the whole pack (version 5.1).
#   file:    Accessible_<Name>.jsfx
#   header:  desc:Accessible <Name> ... / tags / author:Accessible JS Plugins / version:5.1.1
#   sliders: short name plus unit, for example "Threshold (dB)". The explanation lives in USER_MANUAL.txt.
# Run once:  python -I finalize_names.py   (safe to run again: it only rewrites names)
import os, re, sys

PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "5.1"

RENAME = {"Indian_Swarmandal_Arp_Sequencer.jsfx": "Accessible_SwarmandalArp.jsfx",
          "Raga_AutoTune.jsfx": "Accessible_RagaAutoTune.jsfx"}

DESC = {"Accessible_SwarmandalArp.jsfx": "Accessible Swarmandal Arpeggiator (MIDI FX)",
        "Accessible_RagaAutoTune.jsfx": "Accessible Raga AutoTune (pitch correction)",
        "Accessible_LoopChordBuilder.jsfx": "Accessible Loop and Chord Builder (MIDI FX)"}
TAGS = {"Accessible_SwarmandalArp.jsfx": "accessible midi arpeggiator swarmandal raga sequencer indian",
        "Accessible_RagaAutoTune.jsfx": "accessible pitch correction autotune raga indian carnatic hindustani vocal"}

# Audio plugins: the name is the text before " - "; these get a shorter name by hand.
OVERRIDE = {
    "Accessible_AutoLeveler.jsfx": {6: "Hold below (dB)", 7: "Gain change readout (dB)"},
    "Accessible_BreathReducer.jsfx": {4: "Airy sound from (Hz)"},
    "Accessible_DeEsser.jsfx": {2: "Sibilance frequency (Hz)", 5: "Band width (Q)"},
    "Accessible_Delay.jsfx": {7: "Right extra delay (percent)", 12: "Delay time readout (ms)"},
    "Accessible_EQ.jsfx": {9: "Band width (Q)"},
    "Accessible_Filter.jsfx": {6: "Resonance (dB)"},
    "Accessible_HissReducer.jsfx": {2: "Hiss band from (Hz)"},
    "Accessible_HumRemover.jsfx": {4: "Harmonics"},
    "Accessible_Reverb.jsfx": {9: "Damping (percent)"},
    "Accessible_StereoWidener.jsfx": {3: "Mid level (dB)", 4: "Side level (dB)", 5: "Mono bass below (Hz)",
                                      6: "Balance (percent)"},
}

SWARMANDAL = {1: "Mode", 2: "Jathi (steps per beat)", 3: "Speed", 4: "Tempo", 5: "Own BPM", 6: "Gate (percent)",
              7: "Velocity (percent)", 8: "Transpose (semitones)", 9: "Arp direction", 10: "Arp cycle (steps)",
              11: "Arp fill", 12: "Arp octaves", 13: "Arp latch", 14: "Arp accent", 15: "Raga",
              16: "Swarmandal octaves", 17: "Swarmandal direction", 18: "Swarmandal tempo", 19: "Swarmandal BPM",
              20: "Swarmandal speed"}
for i in range(8):
    SWARMANDAL[21 + i] = "Custom note %d" % (i + 1)

RAGA = {1: "Preset", 2: "Sa (root note)", 3: "Sa fine tune (cents)", 4: "Reference A4 (Hz)", 5: "Tuning",
        6: "Strength (percent)", 7: "Retune speed (ms)", 8: "Tolerance (cents)", 9: "Keep gamaka (percent)",
        10: "Hysteresis (cents)", 11: "Meend protection", 12: "Meend speed (semitones per second)",
        25: "Vocal range", 26: "Lowest pitch (Hz)", 27: "Highest pitch (Hz)", 28: "Detect sensitivity (percent)",
        29: "Noise gate (dB)", 30: "Formant preserve (percent)", 31: "Throat length", 32: "Vibrato",
        33: "Vibrato rate (Hz)", 34: "Vibrato depth (cents)", 35: "Vibrato delay (ms)", 36: "Vibrato fade-in (ms)",
        37: "Vibrato variation (percent)", 38: "Tempo sync", 39: "Laya", 40: "Tala", 41: "Vibrato cycles per matra",
        42: "Retune time (matra)", 43: "MIDI mode", 44: "Clear MIDI notes", 45: "Melody octave", 46: "No key held",
        47: "Melody transpose (semitones)", 48: "Glide time (ms)", 49: "Pitch bend range (semitones)",
        50: "Correction style", 51: "Mix (percent)", 52: "Output gain (dB)", 53: "Bypass"}
for i, n in enumerate(["Sa (S)", "komal Re (r)", "Re (R)", "komal Ga (g)", "Ga (G)", "Ma (m)", "tivra Ma (M)",
                       "Pa (P)", "komal Dha (d)", "Dha (D)", "komal Ni (n)", "Ni (N)"]):
    RAGA[13 + i] = "Note " + n

SL = re.compile(r"^(slider(\d+):[^>\n]*>)(.*)$", re.M)


def short_name(fname, num, label):
    if fname == "Accessible_SwarmandalArp.jsfx":
        return SWARMANDAL[num]
    if fname == "Accessible_RagaAutoTune.jsfx":
        return RAGA[num]
    if num in OVERRIDE.get(fname, {}):
        return OVERRIDE[fname][num]
    return label.split(" - ")[0].strip()


def set_header(text, fname):
    lines = text.split("\n")
    head, i = {}, 0
    while i < len(lines) and re.match(r"^(desc|tags|author|version):", lines[i]):
        k, v = lines[i].split(":", 1)
        head[k] = v
        i += 1
    desc = DESC.get(fname, head.get("desc", ""))
    tags = TAGS.get(fname, head.get("tags", "accessible"))
    new = ["desc:" + desc, "tags:" + tags, "author:Accessible JS Plugins", "version:" + VERSION]
    return "\n".join(new + lines[i:])


def process(path, fname, names=True):
    t = open(path, encoding="utf-8", newline="").read()
    crlf = "\r\n" in t
    t = t.replace("\r\n", "\n")
    t = set_header(t, fname)
    if names:
        t = SL.sub(lambda m: m.group(1) + short_name(fname, int(m.group(2)), m.group(3)), t)
    if crlf:
        t = t.replace("\n", "\r\n")
    open(path, "w", encoding="utf-8", newline="").write(t)


def main():
    for old, new in RENAME.items():
        if os.path.exists(os.path.join(PACK, old)):
            os.replace(os.path.join(PACK, old), os.path.join(PACK, new))
    for fname in sorted(os.listdir(PACK)):
        if fname.startswith("Accessible_") and fname.endswith(".jsfx"):
            # the Loop and Chord Builder already has short names (made by build_patterns.py)
            process(os.path.join(PACK, fname), fname, names=(fname != "Accessible_LoopChordBuilder.jsfx"))
            print("ok", fname)
    tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.jsfx")
    process(tpl, "Accessible_LoopChordBuilder.jsfx", names=False)
    print("ok template.jsfx")


if __name__ == "__main__":
    sys.exit(main())
