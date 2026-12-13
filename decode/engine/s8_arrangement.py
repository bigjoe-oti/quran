#!/usr/bin/env python3
"""
decode/engine/s8_arrangement.py - stage 8: do the opener groups cut across the Book's length order?

The only places the engine found signal are in the ARRANGEMENT of the letter-surahs (same opener
kept together, wave 1; like openers next to each other, stage 2). The Book runs roughly from long
surahs to short. If the opener groups were kept together as units when the Book was put in order,
they should disturb that order in a recognisable way. Never tested in this project. Declared
before running; real groups only (no decoy: the worlds below are the comparison).

Groups: runs of consecutive surahs whose openers begin with the same letter, two or more:
        2-3, 10-15, 26-28, 29-32, 40-46.
Cells (direction declared):
    tails out      keep only the first surah of each group: the rest of the Book is MORE regular
                   (position against length, Kendall tau) than with the tails of stand-in runs out
    units total / units mean / units longest
                   each group as one unit of that length: the Book is more regular
    inside         within the groups, length falls with position more than inside stand-in runs
    exit step      the surah after a group is longer than the group's last one (log ratio, mean)
    entry step     size of the step into a group (absolute mean log ratio)
Stand-in worlds: five runs of the same sizes (2, 6, 3, 4, 7), not overlapping, placed at random
within surahs 2-68 (20,000).
"""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402

assert core.REAL, "real labels only"
rng = np.random.default_rng(core.SEED)
text = core.load_text()
L = np.array([0.0] + [sum(len(w) for v in text[s] for w in v) for s in range(1, 115)])     # L[s], 1-based
GROUPS = [(2, 3), (10, 15), (26, 28), (29, 32), (40, 46)]
SIZES = [b - a + 1 for a, b in GROUPS]


def regular(keep_len):
    """keep_len: list of lengths in Book order -> minus Kendall tau of position against length"""
    return -kendalltau(np.arange(len(keep_len)), keep_len).statistic


def cells(groups):
    inside = set(s for a, b in groups for s in range(a + 1, b + 1))
    first = {a: (a, b) for a, b in groups}
    out = [regular([L[s] for s in range(1, 115) if s not in inside])]
    for f in (np.sum, np.mean, np.max):
        out.append(regular([f(L[first[s][0]:first[s][1] + 1]) if s in first else L[s] for s in range(1, 115) if s not in inside]))
    out.append(float(np.mean([-kendalltau(np.arange(b - a + 1), L[a:b + 1]).statistic for a, b in groups])))
    out.append(float(np.mean([np.log(L[b + 1] / L[b]) for a, b in groups])))
    out.append(abs(float(np.mean([np.log(L[a] / L[a - 1]) for a, b in groups]))))
    return out


def world():
    while True:
        starts = [int(rng.integers(2, 69 - n + 1)) for n in SIZES]
        g = sorted((a, a + n - 1) for a, n in zip(starts, SIZES))
        if all(g[k][1] < g[k + 1][0] for k in range(len(g) - 1)):
            return g


names = ["tails out", "units total", "units mean", "units longest", "inside", "exit step", "entry step"]
real = np.array(cells(GROUPS))
B = 20_000
null = np.array([cells(world()) for _ in range(B)])
p, minp, fw = core.minp_familywise(real, null)
print(f"whole Book, position against length: Kendall tau {-regular(list(L[1:])):+.3f}")
print(f"best cell p = {minp:.5f}; family-wise p = {fw:.4f}  ({len(names)} cells, {B} worlds)")
for c in np.argsort(p):
    print(f"   {names[c]:<14} real {real[c]:+.3f}   worlds mean {null[:, c].mean():+.3f}   p = {p[c]:.5f}")
print("   groups: " + "  ".join(f"{a}-{b}: lengths " + ",".join(str(int(L[s])) for s in range(a, b + 1)) + f" | before {int(L[a - 1])}, after {int(L[b + 1])}" for a, b in GROUPS))
core.save("s8_arrangement", {"worlds": B, "familywise_p": fw, "best_p": minp,
                             "cells": [{"cell": names[c], "real": float(real[c]), "worlds_mean": float(null[:, c].mean()), "p": float(p[c])} for c in range(len(names))]}, __file__)
