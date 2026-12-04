# Adds presets (and optionally a new preset column) to the Accessible audio plugins.
# Each plugin has: slider1 enum {...,Custom}, a "prs[i] = v;" table, load_preset with "i = m*K;",
# and "slider1 < N ? load_preset(slider1);" in @slider.  Run: python -I presets_tool.py
import os
import re

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def edit(fname, new_presets, new_col=None):
    """new_presets: [(name, [values...])]; new_col: dict(index->value, 'default'->value) appended to old rows."""
    p = os.path.join(DIR, fname)
    t = open(p, encoding="utf-8").read()
    m = re.search(r"^slider1:0<0,(\d+),1\{([^}]*)\}>", t, re.M)
    names = m.group(2).split(",")
    assert names[-1] == "Custom" and int(m.group(1)) == len(names) - 1, fname
    k = int(re.search(r"i = m\*(\d+);", t).group(1))
    vals = [float(x) for x in re.findall(r"^prs\[\d+\] = ([-0-9.]+);", t, re.M)]
    n_old = len(names) - 1
    assert len(vals) == n_old * k, (fname, len(vals), n_old, k)
    rows = [vals[i * k:(i + 1) * k] for i in range(n_old)]
    if new_col is not None:
        rows = [r + [new_col.get(i, new_col["default"])] for i, r in enumerate(rows)]
        k += 1
    for nm, v in new_presets:
        assert len(v) == k, (fname, nm, len(v), k)
        assert nm not in names
        rows.append([float(x) for x in v])
        names.insert(len(names) - 1, nm)
    n_new = len(names) - 1

    def fmt(x):
        return str(int(x)) if x == int(x) else repr(x)

    flat = [x for r in rows for x in r]
    table = "\n".join("prs[%d] = %s;" % (i, fmt(x)) for i, x in enumerate(flat))
    first = re.search(r"^prs\[0\] = .*$", t, re.M).start()
    last = list(re.finditer(r"^prs\[\d+\] = .*$", t, re.M))[-1].end()
    t = t[:first] + table + t[last:]
    t = t[:m.start()] + "slider1:0<0,%d,1{%s}>" % (n_new, ",".join(names)) + t[m.end():]
    t = re.sub(r"i = m\*\d+;", "i = m*%d;" % k, t)
    t, c = re.subn(r"slider1 < %d \? load_preset" % n_old, "slider1 < %d ? load_preset" % n_new, t)
    assert c == 1, fname
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("%-32s presets %d -> %d, values per preset %d" % (fname, n_old, n_new, k))


# Reverb: size, sustain, ambience, stereo, bass, mid, high, damping, pre-delay, mix, movement, smoothness
edit("Accessible_Reverb.jsfx", [
    ("Bhajan - Temple Hall", [75, 70, 45, 120, -2, 0, -1, 50, 25, 24, 30, 75]),
    ("Carnatic - Concert Hall", [70, 55, 40, 110, -2, 0, 0, 45, 20, 18, 25, 70]),
    ("Ghazal - Warm Room", [45, 40, 40, 100, -1, 0, -2, 60, 12, 18, 25, 65]),
    ("Film Song - Lush Plate", [55, 60, 20, 130, -3, 0, 1, 35, 30, 22, 35, 85]),
    ("Voice Over - Dry Room", [20, 15, 30, 80, -4, 0, -1, 55, 2, 8, 15, 55]),
    ("Harmonium or Keys - Room", [40, 35, 35, 110, -3, 0, -1, 50, 8, 16, 25, 65]),
    ("Natural - Small Studio", [30, 25, 40, 100, -2, 0, -1, 50, 5, 12, 20, 60]),
])

# Delay: mode, ms, note, ping-pong, feedback, right extra, low cut, high cut, mix, ducking, + new: tape feel
edit("Accessible_Delay.jsfx", [
    ("Bhajan - Hall Echo", [1, 350, 6, 0, 30, 0, 200, 4500, 16, 45, 30]),
    ("Film Song - Lush Stereo Echo", [1, 350, 5, 1, 35, 0, 180, 5000, 18, 50, 25]),
    ("Ghazal - Soft Echo", [1, 350, 6, 0, 22, 8, 220, 3800, 14, 55, 35]),
    ("Flute - Airy Echo", [1, 350, 4, 1, 30, 0, 300, 6500, 16, 40, 15]),
    ("Speech - Room Thickener", [0, 22, 3, 0, 0, 40, 200, 8000, 10, 0, 0]),
], new_col={"default": 0, 8: 25, 9: 60, 14: 20, 16: 70})

# Hiss reducer: hiss band start, threshold, maximum reduction, release
edit("Accessible_HissReducer.jsfx", [
    ("Phone Recording", [5000, -50, 12, 120]),
    ("Laptop Microphone", [4500, -48, 14, 110]),
    ("Natural - Very Gentle", [7000, -62, 5, 200]),
])

# Noise gate: threshold, hysteresis, attack, hold, release, range, detector low cut, lookahead
edit("Accessible_NoiseGate.jsfx", [
    ("Voice - Natural Soft Close", [-48, 5, 2, 150, 300, 15, 100, 2]),
    ("Tabla or Percussion", [-36, 6, 0.5, 60, 150, 35, 80, 2]),
    ("Harmonium Bleed Reduction", [-40, 5, 2, 120, 250, 20, 100, 1]),
])
