# Builds Accessible_LoopChordBuilder.jsfx (REAPER JSFX, MIDI effect).
#
# Every beat pattern and chord pattern is made from three choices:
#   beat cycle (3 ... 24 matras)  x  accent grouping of that cycle  x  style
# The patterns are worked out here and stored in the plugin as packed data
# (2 bits per step: 0 = rest, 1 = soft, 2 = medium, 3 = accent; 26 steps per number).
#
# Run:  python -I build_patterns.py
# It writes ../Accessible_LoopChordBuilder.jsfx (the plugin folder is the parent of this source folder) and prints the pattern counts.

import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Accessible_LoopChordBuilder.jsfx")
LIST_OUT = os.path.join(HERE, "..", "PATTERN_LIST.txt")

DIGITS = 26  # base-4 digits per stored number (4^26 < 2^53, exact in a double)

# ---------------------------------------------------------------- beat cycles and groupings
# (cycle label, [(grouping label, parts, denominator), ...])
CYCLES = [
    (3, "3 beats (Tisra / waltz)", [
        ("3 - Tisra Eka, waltz 3/4", [3], 4),
        ("1+2 - Tisra Eka with drutam", [1, 2], 4),
        ("2+1", [2, 1], 4),
        ("3 over 8 - quick 3/8", [3], 8),
    ]),
    (4, "4 beats (Chatusra / 4/4)", [
        ("4 - Chatusra Eka, 4/4", [4], 4),
        ("2+2 - two feel", [2, 2], 4),
        ("1+1+2", [1, 1, 2], 4),
        ("3+1", [3, 1], 4),
    ]),
    (5, "5 beats (Khanda / 5/4)", [
        ("5 - Khanda Eka, 5/4", [5], 4),
        ("2+3 - Khanda Chapu", [2, 3], 4),
        ("3+2 - Take Five feel", [3, 2], 4),
        ("2+3 over 8 - quick 5/8", [2, 3], 8),
        ("3+2 over 8 - quick 5/8", [3, 2], 8),
    ]),
    (6, "6 beats (Dadra / 6/8)", [
        ("3+3 over 8 - Dadra, 6/8", [3, 3], 8),
        ("3+3 - slow Dadra, 6/4", [3, 3], 4),
        ("2+2+2 - 6/4", [2, 2, 2], 4),
        ("2+4 - Rupaka", [2, 4], 4),
        ("4+2", [4, 2], 4),
    ]),
    (7, "7 beats (Rupak / Misra Chapu)", [
        ("3+2+2 - Rupak", [3, 2, 2], 4),
        ("3+4 - Misra Chapu", [3, 4], 4),
        ("4+3", [4, 3], 4),
        ("2+2+3 over 8 - 7/8", [2, 2, 3], 8),
        ("2+3+2 over 8 - 7/8", [2, 3, 2], 8),
        ("3+2+2 over 8 - 7/8", [3, 2, 2], 8),
    ]),
    (8, "8 beats (Keherwa / Adi)", [
        ("4+4 - Keherwa", [4, 4], 4),
        ("4+2+2 - Adi Tala", [4, 2, 2], 4),
        ("3+3+2 - tresillo", [3, 3, 2], 4),
        ("2+2+2+2", [2, 2, 2, 2], 4),
        ("4+4 over 8 - quick Keherwa", [4, 4], 8),
        ("3+3+2 over 8 - quick 8/8", [3, 3, 2], 8),
    ]),
    (9, "9 beats (Sankeerna / 9/8)", [
        ("3+3+3 over 8 - 9/8", [3, 3, 3], 8),
        ("2+2+2+3 over 8 - Blue Rondo", [2, 2, 2, 3], 8),
        ("4+5 - Sankeerna Chapu", [4, 5], 4),
        ("5+2+2 - Khanda Triputa", [5, 2, 2], 4),
        ("3+3+3 - Matta feel", [3, 3, 3], 4),
    ]),
    (10, "10 beats (Jhaptal)", [
        ("2+3+2+3 - Jhaptal", [2, 3, 2, 3], 4),
        ("5+5", [5, 5], 4),
        ("2+2+2+2+2 - Sooltal", [2, 2, 2, 2, 2], 4),
        ("4+2+4 - Chatusra Matya", [4, 2, 4], 4),
        ("3+2+3+2 over 8 - 10/8", [3, 2, 3, 2], 8),
    ]),
    (11, "11 beats (Misra Triputa)", [
        ("7+2+2 - Misra Triputa", [7, 2, 2], 4),
        ("4+4+3", [4, 4, 3], 4),
        ("2+2+3+2+2 over 8 - Kopanitsa", [2, 2, 3, 2, 2], 8),
        ("3+3+3+2 over 8", [3, 3, 3, 2], 8),
    ]),
    (12, "12 beats (Ektaal / 12/8)", [
        ("2+2+2+2+2+2 - Ektaal, Chautal", [2, 2, 2, 2, 2, 2], 4),
        ("4+4+4", [4, 4, 4], 4),
        ("6+6", [6, 6], 4),
        ("4+4+2+2 - Chatusra Ata", [4, 4, 2, 2], 4),
        ("3+3+3+3 over 8 - 12/8", [3, 3, 3, 3], 8),
    ]),
    (13, "13 beats (Sankeerna Triputa)", [
        ("9+2+2 - Sankeerna Triputa", [9, 2, 2], 4),
        ("4+4+5", [4, 4, 5], 4),
        ("3+3+3+2+2 over 8 - 13/8", [3, 3, 3, 2, 2], 8),
    ]),
    (14, "14 beats (Deepchandi / Dhamar)", [
        ("3+4+3+4 - Deepchandi", [3, 4, 3, 4], 4),
        ("5+2+3+4 - Dhamar", [5, 2, 3, 4], 4),
        ("7+7 - Ada Chautal feel", [7, 7], 4),
        ("4+2+4+4 - Chatusra Dhruva", [4, 2, 4, 4], 4),
        ("5+5+2+2 - Khanda Ata", [5, 5, 2, 2], 4),
    ]),
    (15, "15 beats (Pancham Sawari)", [
        ("3+4+4+4 - Pancham Sawari", [3, 4, 4, 4], 4),
        ("5+5+5", [5, 5, 5], 4),
        ("3+3+3+3+3 over 8 - 15/8", [3, 3, 3, 3, 3], 8),
    ]),
    (16, "16 beats (Teentaal)", [
        ("4+4+4+4 - Teentaal, Tilwada", [4, 4, 4, 4], 4),
        ("8+8", [8, 8], 4),
        ("7+2+7 - Misra Matya", [7, 2, 7], 4),
        ("3+3+2+3+3+2 over 8", [3, 3, 2, 3, 3, 2], 8),
        ("4+4+4+4 over 8 - quick Teentaal", [4, 4, 4, 4], 8),
    ]),
    (18, "18 beats", [
        ("7+7+2+2 - Misra Ata", [7, 7, 2, 2], 4),
        ("6+6+6 over 8", [6, 6, 6], 8),
        ("3+3+3+3+3+3 over 8 - 18/8", [3, 3, 3, 3, 3, 3], 8),
    ]),
    (20, "20 beats", [
        ("5+5+5+5", [5, 5, 5, 5], 4),
        ("4+4+4+4+4", [4, 4, 4, 4, 4], 4),
        ("9+2+9 - Sankeerna Matya", [9, 2, 9], 4),
    ]),
    (24, "24 beats", [
        ("8+8+8 - three bars of 8", [8, 8, 8], 4),
        ("4+4+4+4+4+4", [4, 4, 4, 4, 4, 4], 4),
        ("6+6+6+6 over 8 - two bars of twelve-eight", [6, 6, 6, 6], 8),
        ("12+12 over 8", [12, 12], 8),
    ]),
]


class Grid:
    """Helper for one cycle + grouping + steps per beat."""

    def __init__(self, parts, sub):
        self.parts = parts
        self.sub = sub
        self.num = sum(parts)
        self.n = self.num * sub
        self.lanes = [[0] * self.n for _ in range(6)]
        self.gstart = []          # first beat of every group
        self.beat_group = []
        self.beat_pos = []
        b = 0
        for gi, p in enumerate(parts):
            self.gstart.append(b)
            for k in range(p):
                self.beat_group.append(gi)
                self.beat_pos.append(k)
            b += p
        self.ng = len(parts)
        self.khali = self.ng // 2 if self.ng >= 2 else -1

    def glen(self, b):
        return self.parts[self.beat_group[b]]

    def put(self, lane, step, lev):
        if 0 <= step < self.n and lev > 0:
            row = self.lanes[lane - 1]
            row[step] = max(row[step], min(3, lev))

    def acc(self, b):
        """Accent level of a beat: 3 on sam (first beat), 2 on a group start, 1 elsewhere."""
        if b == 0:
            return 3
        return 2 if self.beat_pos[b] == 0 else 1

    def step(self, b, frac=0.0):
        s = b * self.sub + int(round(frac * self.sub))
        return s

    def mids(self):
        """Middle beat of every group that has 2 or more beats."""
        out = []
        for gi, p in enumerate(self.parts):
            if p >= 2:
                out.append(self.gstart[gi] + p // 2)
        return out

    def groups(self):
        for gi, p in enumerate(self.parts):
            yield gi, self.gstart[gi], p


# ---------------------------------------------------------------- beat styles
# lanes: 1 kick/bayan, 2 snare/dayan, 3 closed hat/chanti, 4 open hat/open bayan, 5 clap/rim/tali, 6 crash/bell

def b_basic(g):
    for b in range(g.num):
        g.put(3, g.step(b), g.acc(b))
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    g.put(6, 0, 2)


def b_rock(g, push=False):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if push:
            g.put(1, (g.step(s0) - 1) % g.n, 1)
    for m in g.mids():
        g.put(2, g.step(m), 2)
    for s in range(g.n):
        g.put(3, s, 2 if s % g.sub == 0 else 1)
    g.put(6, 0, 2)
    if push:
        g.put(4, g.n - 1, 1)


def b_pop_sync(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(1, g.step(s0, 1.5), 1)
        if p >= 4:
            g.put(1, g.step(s0, 2.75), 1)
    for m in g.mids():
        g.put(2, g.step(m), 2)
    for s in range(0, g.n, 2):
        g.put(3, s, 2 if s % g.sub == 0 else 1)


def b_four_floor(g):
    for b in range(g.num):
        g.put(1, g.step(b), max(2, g.acc(b)))
        g.put(4, g.step(b, 0.5), 1)
    for m in g.mids():
        g.put(5, g.step(m), 2)
    g.put(6, 0, 1)


def b_funk(g):
    for s in range(g.n):
        g.put(3, s, 2 if s % 2 == 0 else 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(1, g.step(s0, 0.75), 1)
        if p >= 3:
            g.put(1, g.step(s0, 2.5), 1)
    for m in g.mids():
        g.put(2, g.step(m), 2)
        if g.beat_pos[m] + 1 < g.glen(m):
            g.put(2, g.step(m, 0.75), 1)


def b_boombap(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 3:
            g.put(1, g.step(s0, 1.75), 1)
        if p >= 4:
            g.put(1, g.step(s0, 2.5), 1)
        g.put(4, g.step(s0 + p - 1, 0.5), 1)
    for m in g.mids():
        g.put(2, g.step(m), 3)
    for s in range(0, g.n, 2):
        g.put(3, s, 2 if s % g.sub == 0 else 1)


def b_trap(g):
    g.put(1, 0, 3)
    g.put(1, g.step(0, 0.75), 1)
    for gi, s0, p in g.groups():
        if s0 > 0:
            g.put(1, g.step(s0), 2)
    g.put(2, g.step(g.num // 2), 3)
    for s in range(0, g.n, 2):
        g.put(3, s, 1)
    for gi, s0, p in g.groups():
        last = s0 + p - 1
        for k in range(g.sub):
            g.put(3, g.step(last) + k, 1 if k else 2)
    g.put(6, 0, 1)


def b_one_drop(g):
    for gi, s0, p in g.groups():
        tgt = s0 + p // 2 if p >= 2 else s0
        g.put(1, g.step(tgt), 2 if tgt else 3)
        g.put(5, g.step(tgt), 2)
    for s in range(g.n):
        g.put(3, s, 1)


def b_shuffle(g, kick_pairs=False):
    for b in range(g.num):
        g.put(3, g.step(b), 2 if g.beat_pos[b] == 0 else 1)
        g.put(3, g.step(b) + 2, 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    for m in g.mids():
        g.put(2, g.step(m), 2)
        if kick_pairs:
            g.put(1, g.step(m) - 1, 1)


def b_jazz(g):
    for b in range(g.num):
        g.put(3, g.step(b), 3 if b == 0 else 2)
        if g.beat_pos[b] % 2 == 1:
            g.put(3, g.step(b) + 2, 1)
        g.put(1, g.step(b), 1)
    for m in g.mids():
        g.put(4, g.step(m), 1)


def b_half_time(g):
    g.put(1, 0, 3)
    half = g.num // 2
    if half >= 1:
        g.put(1, g.step(half) - 1, 1)
        g.put(2, g.step(half), 3)
    for s in range(g.n):
        g.put(3, s, 2 if s % g.sub == 0 else 1)
    g.put(6, 0, 1)


def b_double_hats(g):
    for s in range(g.n):
        g.put(3, s, 2 if s % g.sub == 0 else 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    for m in g.mids():
        g.put(2, g.step(m), 2)


def b_offbeat_open(g):
    for b in range(g.num):
        g.put(4, g.step(b, 0.5), 2)
        g.put(3, g.step(b), 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    for m in g.mids():
        g.put(2, g.step(m), 2)


def tresillo_positions(p):
    """Eighth-note positions 0, 3, 6 ... inside a group of p beats (3+3+2 feel)."""
    out, e = [], 0
    total = 2 * p
    while e < total:
        if e == 0 or total - e >= 2:
            out.append(e)
        e += 3
    return out


def b_tresillo(g):
    for gi, s0, p in g.groups():
        for i, e in enumerate(tresillo_positions(p)):
            g.put(1, g.step(s0) + e, g.acc(s0) if i == 0 else 2)
    for m in g.mids():
        g.put(2, g.step(m), 1)
    for b in range(g.num):
        g.put(3, g.step(b), 1)


def b_clave(g):
    for gi, s0, p in g.groups():
        g.put(5, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(5, g.step(s0, 1.5), 2)
            g.put(1, g.step(s0, 1.5), 1)
        if p >= 3:
            g.put(5, g.step(s0 + p - 1), 2)
            g.put(1, g.step(s0 + p - 1), 1)
    for s in range(g.n):
        g.put(3, s, 1)


def b_bossa(g):
    for b in range(g.num):
        if g.beat_pos[b] % 2 == 0:
            g.put(1, g.step(b), 2 if g.beat_pos[b] == 0 else 1)
        else:
            g.put(1, g.step(b, 0.5), 1)
    for gi, s0, p in g.groups():
        for e in (0, 3, 6, 10, 12):
            if e < 2 * p:
                g.put(5, g.step(s0) + e, 2 if e == 0 else 1)
    for s in range(g.n):
        g.put(3, s, 1)


def b_ballad_rim(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    for m in g.mids():
        g.put(5, g.step(m), 2)
    for b in range(g.num):
        g.put(3, g.step(b), 1)
    g.put(6, 0, 1)


def b_breakbeat(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        g.put(1, g.step(s0, 0.5), 1)
        if p >= 3:
            g.put(1, g.step(s0, 2.5), 1)
    for m in g.mids():
        g.put(2, g.step(m), 2)
        if g.beat_pos[m] + 1 < g.glen(m):
            g.put(2, g.step(m, 0.75), 1)
    for s in range(0, g.n, 2):
        g.put(3, s, 1)


def b_dance16(g):
    for b in range(g.num):
        g.put(1, g.step(b), 3 if b == 0 else 2)
        g.put(4, g.step(b) + 2, 2)
        g.put(3, g.step(b) + 1, 1)
        g.put(3, g.step(b) + 3, 1)
    for m in g.mids():
        g.put(5, g.step(m), 2)
    g.put(6, 0, 1)


def b_theka(g, tirakita=False):
    for gi, s0, p in g.groups():
        if gi != g.khali:
            g.put(1, g.step(s0), g.acc(s0))                 # Dha (bayan + dayan)
            if p >= 2:
                g.put(4, g.step(s0 + 1, 0.5), 1)            # Ghe (open bayan)
        g.put(2, g.step(s0), 2)
        if tirakita:
            last = s0 + p - 1
            for k in range(g.sub):
                g.put(3, g.step(last) + k, 1)                # Ti Ra Ki Ta
    for b in range(g.num):
        g.put(2, g.step(b), 1)
        g.put(3, g.step(b, 0.5), 1)


def b_dholak(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(1, g.step(s0 + 1, 0.5), 1)
        if p >= 3:
            g.put(4, g.step(s0 + 2), 2)
        for b in range(s0 + 1, s0 + p):
            g.put(2, g.step(b), 1)
    for b in range(g.num):
        g.put(3, g.step(b, 0.5), 1)


def b_bhangra(g):
    for b in range(g.num):
        if b % 2 == 0:
            g.put(1, g.step(b), 3 if b == 0 else 2)
            g.put(1, g.step(b) + 3, 1)
        else:
            g.put(2, g.step(b), 2)
            g.put(2, g.step(b) + 3, 1)
            g.put(5, g.step(b), 1)


def b_garba(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        last = s0 + p - 1
        if last > s0:
            g.put(5, g.step(last), 2)
            g.put(5, g.step(last) - 1, 1)
        else:
            g.put(5, g.step(s0, 0.5), 1)
    for s in range(g.n):
        g.put(3, s, 1)


def b_bhajan(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    for m in g.mids():
        g.put(1, g.step(m), 1)
    for b in range(g.num):
        g.put(2, g.step(b, 0.5), 1)
        g.put(5, g.step(b), 3 if b == 0 else 2)


def b_qawwali(g):
    for gi, s0, p in g.groups():
        g.put(5, g.step(s0), 3 if s0 == 0 else 2)
        g.put(1, g.step(s0), 2)
    for m in g.mids():
        g.put(5, g.step(m, 0.5), 2)
        g.put(1, g.step(m), 1)
    for b in range(g.num):
        g.put(2, g.step(b), 1)


def b_hand_counts(g):
    for b in range(g.num):
        gi = g.beat_group[b]
        if g.beat_pos[b] == 0:
            if gi == g.khali:
                g.put(4, g.step(b), 2)          # wave (khali / visarjitam)
            else:
                g.put(5, g.step(b), g.acc(b))   # clap (tali)
        else:
            g.put(3, g.step(b), 1)              # finger count
    g.put(6, 0, 1)


def b_nadai(g):
    for s in range(g.n):
        g.put(2, s, 2 if s % g.sub == 0 else 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        g.put(5, g.step(s0), 1)
    g.put(6, 0, 1)


def b_mridangam(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        g.put(1, g.step(s0 + p - 1, 0.5), 1)
    for b in range(g.num):
        g.put(2, g.step(b), 2)
        g.put(3, g.step(b) + 2, 1)
        g.put(3, g.step(b) + 3, 1)
    for m in g.mids():
        g.put(4, g.step(m), 2)


def b_sparse(g):
    g.put(1, 0, 3)
    for gi, s0, p in g.groups():
        if s0 > 0:
            g.put(5, g.step(s0), 1)


def b_perc_only(g):
    for s in range(g.n):
        g.put(3, s, 2 if s % g.sub == 0 else 1)
    for gi, s0, p in g.groups():
        g.put(5, g.step(s0), g.acc(s0))
    for b in range(g.num):
        g.put(4, g.step(b, 0.5), 1)


def b_samba(g):
    for b in range(g.num):
        g.put(1, g.step(b), 3 if b == 0 else (2 if g.beat_pos[b] % 2 == 1 else 1))   # surdo: second beat strong
        g.put(1, g.step(b) + 3, 1)
    for s in range(g.n):
        g.put(3, s, 2 if s % 4 in (0, 3) else 1)
    for gi, s0, p in g.groups():
        for e in (0, 3, 6, 10, 12):                  # partido alto on the rim
            if e < 4 * p:
                g.put(5, g.step(s0) + e, 2 if e == 0 else 1)


def b_dembow(g):
    for b in range(g.num):
        g.put(1, g.step(b), g.acc(b) if b == 0 else 2)
        g.put(2, g.step(b) + (3 if b % 2 == 0 else 2), 2)
    for s in range(0, g.n, 2):
        g.put(3, s, 1)


def b_afrobeat(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(1, g.step(s0, 1.5), 1)
        g.put(4, g.step(s0 + p - 1, 0.5), 1)
    for m in g.mids():
        g.put(5, g.step(m), 2)
        g.put(2, g.step(m) + 3, 1)
    for s in range(g.n):
        g.put(3, s, 2 if s % 4 == 2 else 1)


def b_country(g):
    for s in range(g.n):
        g.put(2, s, 1)                               # train beat brushes
    for m in g.mids():
        g.put(2, g.step(m), 3)
    for b in range(g.num):
        if g.beat_pos[b] % 2 == 0:
            g.put(1, g.step(b), g.acc(b))


def b_metal(g):
    for s in range(g.n):
        g.put(1, s, 2 if s % g.sub == 0 else 1)      # double kick
    for m in g.mids():
        g.put(2, g.step(m), 3)
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), 2)
    for b in range(g.num):
        g.put(3, g.step(b), 1)


def b_lofi(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 3:
            g.put(1, g.step(s0, 2.5), 1)
    for m in g.mids():
        g.put(2, g.step(m), 2)
    for s in range(0, g.n, 2):
        if s % 8 != 6:
            g.put(3, s, 1)


def b_dhol_tasha(g):
    for b in range(g.num):
        g.put(1, g.step(b), g.acc(b) if g.beat_pos[b] == 0 else 2)
    for s in range(g.n):
        g.put(2, s, 2 if s % g.sub == 0 else 1)      # tasha rolls
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), 1)


# (name, steps per beat, function) - short names, they are read after the time signature
BEAT_STYLES = [
    ("Pulse", 1, b_basic),
    ("Rock", 2, lambda g: b_rock(g)),
    ("Rock push", 2, lambda g: b_rock(g, True)),
    ("Pop", 4, b_pop_sync),
    ("Disco", 2, b_four_floor),
    ("Funk", 4, b_funk),
    ("Hip-hop", 4, b_boombap),
    ("Trap", 4, b_trap),
    ("Reggae", 2, b_one_drop),
    ("Shuffle", 3, lambda g: b_shuffle(g)),
    ("Blues", 3, lambda g: b_shuffle(g, True)),
    ("Jazz", 3, b_jazz),
    ("Half time", 2, b_half_time),
    ("Fast hats", 4, b_double_hats),
    ("Open hats", 2, b_offbeat_open),
    ("Tresillo", 2, b_tresillo),
    ("Clave", 2, b_clave),
    ("Bossa", 2, b_bossa),
    ("Ballad", 2, b_ballad_rim),
    ("Breakbeat", 4, b_breakbeat),
    ("Dance", 4, b_dance16),
    ("Samba", 4, b_samba),
    ("Reggaeton", 4, b_dembow),
    ("Afrobeat", 4, b_afrobeat),
    ("Country", 4, b_country),
    ("Metal", 4, b_metal),
    ("Lo-fi", 4, b_lofi),
    ("Theka", 2, lambda g: b_theka(g)),
    ("Theka fast", 4, lambda g: b_theka(g, True)),
    ("Dholak", 2, b_dholak),
    ("Bhangra", 4, b_bhangra),
    ("Dhol tasha", 4, b_dhol_tasha),
    ("Garba", 2, b_garba),
    ("Bhajan", 2, b_bhajan),
    ("Qawwali", 2, b_qawwali),
    ("Tala claps", 1, b_hand_counts),
    ("Tisra nadai", 3, b_nadai),
    ("Chatusra nadai", 4, b_nadai),
    ("Khanda nadai", 5, b_nadai),
    ("Misra nadai", 7, b_nadai),
    ("Mridangam", 4, b_mridangam),
    ("Sparse", 1, b_sparse),
    ("Percussion", 4, b_perc_only),
]

# ---------------------------------------------------------------- chord styles
# lanes: 1 bass, 2 chord note 1 (lowest), 3 chord note 2, 4 chord note 3, 5 chord note 4 (or top octave), 6 whole chord
LEGATO = 1
STRUM = 2


def lane_cycle(g, seq, per_beat=False):
    """Plays the lanes in seq one after another on every step, starting again at every group (or beat)."""
    for gi, s0, p in g.groups():
        for r in range(p * g.sub):
            s = g.step(s0) + r
            rr = (r % g.sub) if per_beat else r
            b = s0 + r // g.sub
            lev = g.acc(b) if r % g.sub == 0 else 1
            if r == 0:
                lev = g.acc(s0)
            g.put(seq[rr % len(seq)], s, lev)
        g.put(1, g.step(s0), g.acc(s0))


def c_pad_cycle(g):
    g.put(6, 0, 3)
    g.put(1, 0, 3)


def c_pad_group(g):
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), g.acc(s0))
        g.put(1, g.step(s0), g.acc(s0))


def c_harmonium(g):
    c_pad_group(g)
    for m in g.mids():
        g.put(6, g.step(m), 1)


def c_every_beat(g):
    for b in range(g.num):
        g.put(6, g.step(b), g.acc(b))
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))


def c_oompah(g):
    for b in range(g.num):
        if g.beat_pos[b] == 0:
            g.put(1, g.step(b), g.acc(b))
        else:
            g.put(6, g.step(b), 1)
    if all(p == 1 for p in g.parts):
        for b in range(g.num):
            g.put(6, g.step(b, 0.5), 1)


def c_pulse8(g):
    for s in range(g.n):
        b = s // g.sub
        g.put(6, s, g.acc(b) if s % g.sub == 0 else 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))


def c_pump(g):
    for b in range(g.num):
        g.put(1, g.step(b), g.acc(b))
        g.put(6, g.step(b, 0.5), 2)


def c_skank(g):
    for b in range(g.num):
        g.put(6, g.step(b, 0.5), 2)
    for gi, s0, p in g.groups():
        tgt = s0 + p // 2 if p >= 2 else s0
        g.put(1, g.step(tgt), 2)


def c_strum_starts(g):
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), g.acc(s0))
    if all(p == 1 for p in g.parts) or g.ng == 1:
        for b in range(g.num):
            g.put(6, g.step(b), g.acc(b))


def c_strum_ddu(g):
    for b in range(g.num):
        g.put(6, g.step(b), g.acc(b))
        if g.beat_pos[b] >= 1:
            g.put(6, g.step(b, 0.5), 1)


def c_folk_strum(g):
    base = [0, 2, 3, 5, 6]
    for gi, s0, p in g.groups():
        for e in range(2 * p):
            if e % 8 in base:
                g.put(6, g.step(s0) + e, g.acc(s0) if e == 0 else (2 if e % 2 == 0 else 1))
        g.put(1, g.step(s0), g.acc(s0))


def c_tanpura(g):
    seen = []
    lanes = [4, 5, 5, 1]
    for i in range(4):
        b = int(round(i * g.num / 4.0))
        if b >= g.num or b in seen:
            continue
        seen.append(b)
        g.put(lanes[i], g.step(b), 2 if i else 3)


def c_root_fifth(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        for b in range(s0 + 1, s0 + p):
            if b == s0 + p // 2:
                g.put(4, g.step(b), 2)
            else:
                g.put(6, g.step(b), 1)
        if p == 1:
            g.put(6, g.step(s0, 0.0), 1)


def c_gospel(g):
    for s in range(g.n):
        b = s // g.sub
        g.put(6, s, g.acc(b) if s % g.sub == 0 else 1)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))


def c_funk_stabs(g):
    for b in range(g.num):
        if g.beat_pos[b] % 2 == 0:
            g.put(6, g.step(b), g.acc(b))
            g.put(6, g.step(b) + 3, 1)
        else:
            g.put(6, g.step(b) + 2, 2)
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))


def c_ballad_arp(g):
    seq = [4, 5, 3]
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        g.put(2, g.step(s0), 1)
        for r in range(1, p * g.sub):
            g.put(seq[(r - 1) % 3], g.step(s0) + r, 1)


def c_bossa(g):
    for gi, s0, p in g.groups():
        for e in range(2 * p):
            if e % 4 in (0, 3):
                g.put(6, g.step(s0) + e, g.acc(s0) if e == 0 else 1)
        g.put(1, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(4, g.step(s0, 1.5), 1)


def c_charleston(g):
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), g.acc(s0))
        if p >= 2:
            g.put(6, g.step(s0, 1.5), 2)
        g.put(1, g.step(s0), g.acc(s0))


def c_tresillo(g):
    for gi, s0, p in g.groups():
        for i, e in enumerate(tresillo_positions(p)):
            g.put(6, g.step(s0) + e, g.acc(s0) if i == 0 else 2)
        g.put(1, g.step(s0), g.acc(s0))


def c_bass_roots(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
    for m in g.mids():
        g.put(1, g.step(m), 1)


def c_octave_bass(g):
    for b in range(g.num):
        g.put(1, g.step(b), g.acc(b))
        g.put(2, g.step(b, 0.5), 1)


def c_sparkle(g):
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), g.acc(s0))
        g.put(1, g.step(s0), g.acc(s0))
    for b in range(g.num):
        g.put(5, g.step(b, 0.5), 1)


def c_veena(g):
    for gi, s0, p in g.groups():
        g.put(5, g.step(s0), g.acc(s0))
        for b in range(s0 + 1, s0 + p):
            g.put(2, g.step(b), 1)
    for b in range(g.num):
        g.put(4, g.step(b, 0.5), 1)
    g.put(1, 0, 2)


def c_sync_pop(g):
    for gi, s0, p in g.groups():
        for e, lev in ((0, g.acc(s0)), (3, 2), (6, 1)):
            if e < 2 * p:
                g.put(6, g.step(s0) + e, lev)
        g.put(1, g.step(s0), g.acc(s0))


def c_pedal(g):
    for gi, s0, p in g.groups():
        g.put(6, g.step(s0), g.acc(s0))
    for b in range(g.num):
        g.put(1, g.step(b), g.acc(b) if g.beat_pos[b] == 0 else 1)


def c_dembow(g):
    for b in range(g.num):
        g.put(6, g.step(b) + (3 if b % 2 == 0 else 2), 2)
        if b % 2 == 0:
            g.put(1, g.step(b), g.acc(b))


def c_piano_ballad(g):
    for gi, s0, p in g.groups():
        g.put(1, g.step(s0), g.acc(s0))
        for b in range(s0, s0 + p):
            g.put(6, g.step(b, 0.5), 1)


# (name, steps per beat, flags, function) - short names, they are read after the time signature
CHORD_STYLES = [
    ("Pad", 1, LEGATO, c_pad_cycle),
    ("Pad groups", 1, LEGATO, c_pad_group),
    ("Harmonium", 1, LEGATO, c_harmonium),
    ("Block", 1, 0, c_every_beat),
    ("Oom-pah", 1, 0, c_oompah),
    ("Pulse", 2, 0, c_pulse8),
    ("Pump", 2, 0, c_pump),
    ("Skank", 2, 0, c_skank),
    ("Arp up", 2, 0, lambda g: lane_cycle(g, [2, 3, 4, 5])),
    ("Arp down", 2, 0, lambda g: lane_cycle(g, [5, 4, 3, 2])),
    ("Arp up-down", 2, 0, lambda g: lane_cycle(g, [2, 3, 4, 5, 4, 3])),
    ("Arp 1-5-8", 2, 0, lambda g: lane_cycle(g, [2, 4, 5])),
    ("Arp fast", 4, 0, lambda g: lane_cycle(g, [2, 3, 4, 5])),
    ("Arp fast up-down", 4, 0, lambda g: lane_cycle(g, [2, 3, 4, 5, 4, 3])),
    ("Arp triplet", 3, 0, lambda g: lane_cycle(g, [2, 3, 4], per_beat=True)),
    ("Alberti", 2, 0, lambda g: lane_cycle(g, [2, 4, 3, 4])),
    ("Alberti fast", 4, 0, lambda g: lane_cycle(g, [2, 4, 3, 4])),
    ("Rolling", 4, 0, lambda g: lane_cycle(g, [1, 2, 3, 4, 5, 4, 3, 2])),
    ("Strum", 1, STRUM, c_strum_starts),
    ("Strum DDU", 2, STRUM, c_strum_ddu),
    ("Folk strum", 2, STRUM, c_folk_strum),
    ("Tanpura", 1, LEGATO, c_tanpura),
    ("Veena", 2, 0, c_veena),
    ("Root-fifth", 1, 0, c_root_fifth),
    ("Gospel", 3, 0, c_gospel),
    ("Funk stabs", 4, 0, c_funk_stabs),
    ("Ballad arp", 2, 0, c_ballad_arp),
    ("Piano ballad", 2, 0, c_piano_ballad),
    ("Bossa", 2, 0, c_bossa),
    ("Charleston", 2, 0, c_charleston),
    ("Tresillo", 2, 0, c_tresillo),
    ("Reggaeton", 4, 0, c_dembow),
    ("Sync pop", 2, 0, c_sync_pop),
    ("Sparkle", 2, 0, c_sparkle),
    ("Pedal", 1, LEGATO, c_pedal),
    ("Bass only", 1, 0, c_bass_roots),
    ("Octave bass", 2, 0, c_octave_bass),
]

# ---------------------------------------------------------------- build the data
GROUPINGS = []  # (cycle index, label, parts, den)
for ci, (num, clabel, glist) in enumerate(CYCLES):
    for (gl, parts, den) in glist:
        assert sum(parts) == num, (num, gl)
        GROUPINGS.append((ci, gl, parts, den))
NG = len(GROUPINGS)
NBS = len(BEAT_STYLES)
NCS = len(CHORD_STYLES)


def pack(row):
    words = []
    for w in range(math.ceil(len(row) / DIGITS)):
        v = 0
        for d in range(DIGITS):
            s = w * DIGITS + d
            if s < len(row):
                v += row[s] * (4 ** d)
        assert v < 2 ** 53
        words.append(v)
    return words


# short names: tala name if it has one, else the grouping digits (only when there are 2 or more groups)
NAME_OVERRIDE = {
    "Tisra Eka, waltz 3/4": "", "Tisra Eka with drutam": "", "Chatusra Eka, 4/4": "", "two feel": "",
    "Khanda Eka, 5/4": "", "Take Five feel": "", "three bars of 8": "", "two bars of twelve-eight": "",
    "Matta feel": "Matta", "Ada Chautal feel": "Ada Chautal", "tresillo": "",
}


def grouping_title(gi):
    """'8/4 Keherwa', '7/8 3+2+2', '4/4' - time signature first."""
    ci, gl, parts, den = GROUPINGS[gi]
    name = gl.split(" - ", 1)[1] if " - " in gl else ""
    name = NAME_OVERRIDE.get(name, name)
    name = re.sub(r"\b\d+/\d+\b", "", name)
    name = re.sub(r"\bquick\b", "", name)
    name = re.sub(r"\s*,\s*", " / ", name)
    name = re.sub(r"\s+", " ", name).strip(" /")
    if name:
        name = name[0].upper() + name[1:]
    ts = "%d/%d" % (sum(parts), den)
    if name:
        return "%s %s" % (ts, name)
    if len(parts) > 1:
        return "%s %s" % (ts, "+".join(str(p) for p in parts))
    return ts


titles = [grouping_title(gi) for gi in range(NG)]
assert len(set(titles)) == NG, sorted(t for t in titles if titles.count(t) > 1)


def build(styles, chord):
    """Packs every grouping x style (with drums, a chord style follows the drum grouping, so all are stored).
    Returns the data and the list entries: unique patterns, sorted by time signature."""
    data = []
    seen = {}
    for gi, (ci, gl, parts, den) in enumerate(GROUPINGS):
        for si, st in enumerate(styles):
            sub = st[1]
            fn = st[3] if chord else st[2]
            g = Grid(parts, sub)
            fn(g)
            assert any(any(r) for r in g.lanes), (gl, st[0])
            key = (den, sum(parts), sub, tuple(tuple(r) for r in g.lanes))
            if key not in seen:
                seen[key] = (gi, si)
            for row in g.lanes:
                w = pack(row)
                assert len(w) == math.ceil(g.n / DIGITS)
                data.extend(w)
    first = set(seen.values())
    order = sorted(range(NG), key=lambda gi: (sum(GROUPINGS[gi][2]), GROUPINGS[gi][3], gi))
    entries = []
    for gi in order:
        for si in range(len(styles)):
            if (gi, si) in first:
                entries.append((gi, si, "%s - %s" % (titles[gi], styles[si][0])))
    return data, entries


bdata, b_entries = build(BEAT_STYLES, False)
cdata, c_entries = build(CHORD_STYLES, True)
NB, NC = len(b_entries), len(c_entries)
assert NB < 4000 and NC < 4000
assert len(set(e[2] for e in b_entries)) == NB and len(set(e[2] for e in c_entries)) == NC
DEFAULT_DRUM = 1 + next(i for i, e in enumerate(b_entries) if e[2] == "4/4 - Rock")

BDATA_ADDR = 27000
CDATA_ADDR = BDATA_ADDR + len(bdata) + 16
assert CDATA_ADDR + len(cdata) < 400000, "pattern data too large for the memory map"
assert NG * NBS < 4000 and NG * NCS < 3000 and NG <= 200


def mem_lines(addr_expr, values, per=60):
    out = []
    for i in range(0, len(values), per):
        chunk = ", ".join(str(int(v)) for v in values[i:i + per])
        out.append("  mem_set_values(%s+%d, %s);" % (addr_expr, i, chunk))
    return "\n".join(out)


def enum(names):
    for n in names:
        assert "," not in n and "{" not in n and "}" not in n and ">" not in n, n
    return "{" + ",".join(names) + "}"


# ---------------------------------------------------------------- sliders (short names)
S = []


def sl(num, text):
    S.append("slider%d:%s" % (num, text))


ROOTS = ["C", "C sharp", "D", "E flat", "E", "F", "F sharp", "G", "A flat", "A", "B flat", "B"]
TYPES = ["", " minor", " 7", " major 7", " minor 7", " sus4", " sus2", " 5", " add9", " 6", " minor 6",
         " dim", " aug", " half dim", " dim 7", " 9"]           # same order as tmask in the template
CHORD_NAMES = ["None"] + [r + t for r in ROOTS for t in TYPES] + ["Other"]

sl(1, "%d<0,%d,1%s>Drums" % (DEFAULT_DRUM, NB, enum(["Off"] + [e[2] for e in b_entries])))
sl(2, "0<0,%d,1%s>Chords" % (NC, enum(["Off"] + [e[2] for e in c_entries])))
sl(3, "0<0,1,1{On key,With play}>Start")
sl(4, "0<0,3,1{Off,Every 2,Every 4,Every 8}>Fill")
sl(5, "1<0,2,1{Soft,Normal,Strong}>Feel")
sl(6, "0<0,60,1>Swing")
sl(7, "20<0,100,1>Humanize")
sl(8, "0<0,127,1>Split key")
sl(9, "0<0,1,1{GM kit,My sounds}>Drum sounds")
sl(10, "0<0,6,1{Off,Kick or bayan,Snare or dayan,Hi-hat,Open hat,Clap,Crash}>Learn sound")
sl(11, "0<0,%d,1%s>Chord now" % (len(CHORD_NAMES) - 1, enum(CHORD_NAMES)))
for n, (nm, dv) in enumerate([("kick", 36), ("snare", 38), ("hi-hat", 42), ("open hat", 46), ("clap", 39), ("crash", 49)]):
    sl(12 + n, "%d<0,127,1>-My %s note" % (dv, nm))
SLIDERS = "\n".join(S)

grp_num = [sum(g[2]) for g in GROUPINGS]
grp_den = [g[3] for g in GROUPINGS]
grp_np = [len(g[2]) for g in GROUPINGS]
grp_parts = []
for g in GROUPINGS:
    p = list(g[2]) + [0] * (8 - len(g[2]))
    assert len(p) == 8
    grp_parts.extend(p)

TABLES = "\n".join([
    mem_lines("grp_num", grp_num), mem_lines("grp_den", grp_den), mem_lines("grp_np", grp_np),
    mem_lines("grp_parts", grp_parts),
    mem_lines("bs_sub", [s[1] for s in BEAT_STYLES]),
    mem_lines("cs_sub", [s[1] for s in CHORD_STYLES]),
    mem_lines("cs_flag", [s[2] for s in CHORD_STYLES]),
    mem_lines("bl_g", [e[0] for e in b_entries]), mem_lines("bl_s", [e[1] for e in b_entries]),
    mem_lines("cl_g", [e[0] for e in c_entries]), mem_lines("cl_s", [e[1] for e in c_entries]),
])
DATA = mem_lines("bdata", bdata) + "\n" + mem_lines("cdata", cdata)

with open(os.path.join(HERE, "template.jsfx"), "r", encoding="utf-8") as f:
    tpl = f.read()
out = (tpl.replace("%%SLIDERS%%", SLIDERS).replace("%%TABLES%%", TABLES).replace("%%DATA%%", DATA)
          .replace("%%NBS%%", str(NBS)).replace("%%NCS%%", str(NCS)).replace("%%NG%%", str(NG))
          .replace("%%BDATA%%", str(BDATA_ADDR)).replace("%%CDATA%%", str(CDATA_ADDR))
          .replace("%%NB%%", str(NB)).replace("%%NC%%", str(NC)))
assert "%%" not in out
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(out)

# ---------------------------------------------------------------- checks
code = out.split("@init", 1)[1]
code = re.sub(r"//[^\n]*", "", code)
for sec in re.split(r"\n@\w+", code):
    depth = 0
    for ch in sec:
        depth += (ch == "(") - (ch == ")")
        assert depth >= 0, "unbalanced )"
    assert depth == 0, ("unbalanced section", sec[:60])
defined = set(int(x) for x in re.findall(r"^slider(\d+):", out, re.M))
used = set(int(x) for x in re.findall(r"\bslider(\d+)\b", code))
assert used <= defined, used - defined
names = dict((m.group(1), int(m.group(2))) for m in re.finditer(r"\b([a-z_0-9]+)=(\d+);", out.split("%%", 1)[0]))
regions = [("grp_num", 200), ("grp_den", 200), ("grp_np", 200), ("grp_parts", 1600), ("bs_sub", 100), ("cs_sub", 100),
           ("cs_flag", 100), ("p4", 26), ("tmask", 17), ("b_off", NG * NBS), ("c_off", NG * NCS),
           ("bl_g", NB), ("bl_s", NB), ("cl_g", NC), ("cl_s", NC), ("bdata", len(bdata)), ("cdata", len(cdata)),
           ("inset", 128), ("kvel", 128), ("phys", 128), ("cons", 128), ("kn", 24), ("cn", 32), ("vtab", 12), ("snd", 256),
           ("snd_g", 256), ("last_on", 256), ("fixed", 6), ("gm", 6)]
regions += [(n, 10) for n in ("e_sub", "e_n", "e_sq", "e_last", "e_off", "e_w", "e_on", "e_k")]
regions += [(n, 2048) for n in ("q_t", "q_ty", "q_n", "q_ch", "q_v", "q_e", "q_g")]
src = out.replace("%%", "")
addr = {}
for n, size in regions:
    m = re.search(r"\b%s=(\d+);" % n, src)
    assert m, n
    addr[n] = (int(m.group(1)), size)
spans = sorted((a, a + s, n) for n, (a, s) in addr.items())
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ("memory overlap", a, b)

# readable pattern list
L = ["LOOP AND CHORD BUILDER - PATTERN LIST", "",
     "Drums: %d patterns. Chords: %d patterns. Each list starts with Off (number 0)." % (NB, NC),
     "Each name is: time signature, tala or grouping, then the style. Example: 8/4 Keherwa - Theka.", "",
     "DRUMS"]
L += ["  %d. %s" % (i + 1, e[2]) for i, e in enumerate(b_entries)]
L += ["", "CHORDS"]
L += ["  %d. %s" % (i + 1, e[2]) for i, e in enumerate(c_entries)]
with open(LIST_OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(L) + "\n")

print("groupings %d, drum styles %d, chord styles %d" % (NG, NBS, NCS))
print("drum patterns %d, chord patterns %d, default drum %d, file %d bytes" % (NB, NC, DEFAULT_DRUM, os.path.getsize(OUT)))
