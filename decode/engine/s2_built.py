#!/usr/bin/env python3
"""
decode/engine/s2_built.py - stage 2: the 14 openers as a built set, and where the built ones sit.

A  Are the openers built from one another more than 14 strings on these letters would be?
   Stand-in worlds: the same 38 letter places (same string lengths, same number of uses of each
   letter), letters dealt again; no letter twice in a string, no two strings alike. 50,000 worlds.
   Cells (declared): prefix tree size (fewer = more shared beginnings); suffix tree size; pairs
   where one opener begins another; pairs where one ends another; letter pairs that occur in
   both orders (fewer = one master order fits); the same five with S.42 read as its two verses
   (حم and عسق). This block does not use the surahs, so it has no decoy.
B  Do openers that resemble each other sit on neighbouring surahs?  For every join between two
   letter-surahs that follow each other in the Book and carry different openers (17 joins):
   likeness of the two openers. Cells: shared beginning; shared letters (Jaccard); longest
   common subsequence; one contains the other as written. Stand-in worlds: the 14 openers dealt
   again over the 14 slots (20,000). Same-opener neighbours are not counted: known since wave 1.
"""
import itertools
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402
from core import MUQ, OPENERS, SLOT_SURAHS  # noqa: E402

core.banner("stage 2: the openers as a built set")
rng = np.random.default_rng(core.SEED)


def tree(strs):
    return len({s[:k] for s in strs for k in range(1, len(s) + 1)})


def stats(strs):
    rev = [s[::-1] for s in strs]
    pre = sum(a != b and b.startswith(a) for a in strs for b in strs)
    suf = sum(a != b and b.endswith(a) for a in strs for b in strs)
    fwd = {(a, b) for s in strs for a, b in itertools.combinations(s, 2)}
    conflicts = sum((b, a) in fwd for a, b in fwd) // 2
    return np.array([-tree(strs), -tree(rev), pre, suf, -conflicts], float)     # larger = more built


def worlds(strs, n):
    lens = [len(s) for s in strs]
    pool = np.array(list("".join(strs)))
    cuts = np.cumsum(lens)[:-1]
    out = []
    while len(out) < n:
        w = ["".join(x) for x in np.split(rng.permutation(pool), cuts)]
        if all(len(set(x)) == len(x) for x in w) and len(set(w)) == len(w):
            out.append(stats(w))
    return np.array(out)


names = ["prefix tree", "suffix tree", "begins another", "ends another", "order conflicts"]
A_one = list(OPENERS)
A_two = [o for o in OPENERS if o != "حمعسق"] + ["عسق"]
real = np.concatenate([stats(A_one), stats(A_two)])
null = np.hstack([worlds(A_one, 50_000), worlds(A_two, 50_000)])
cells = [f"{n} | S.42 as one" for n in names] + [f"{n} | S.42 as two verses" for n in names]
p, minp, fw = core.minp_familywise(real, null)
print(f"\nBLOCK A  built set: best cell p = {minp:.6f}; family-wise p = {fw:.5f}  ({len(cells)} cells, 50000 worlds)")
for c in np.argsort(p):
    print(f"   {cells[c]:<38} real {abs(real[c]):>4.0f}   worlds mean {abs(null[:, c].mean()):6.2f}   p = {p[c]:.6f}")

# ------------------------------------------------------------------ B: likeness of neighbours
def lcs(a, b):
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            d[i + 1][j + 1] = d[i][j] + 1 if x == y else max(d[i][j + 1], d[i + 1][j])
    return d[-1][-1]


def likeness(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return [k / max(len(a), len(b)), len(set(a) & set(b)) / len(set(a) | set(b)),
            lcs(a, b) / max(len(a), len(b)), float(a in b or b in a)]


slot_of = {s: k for k, ss in enumerate(SLOT_SURAHS) for s in ss}
joins = [(slot_of[a], slot_of[b]) for a, b in zip(MUQ, MUQ[1:]) if slot_of[a] != slot_of[b]]
L = np.array([[likeness(a, b) for b in OPENERS] for a in OPENERS])          # [14, 14, 4]
ja, jb = np.array(joins).T
SO = core.slot_openers()
own = np.array([OPENERS.index(o) for o in SO])
B = 20_000
perms = np.stack([rng.permutation(14) for _ in range(B)])
realB = L[own[ja], own[jb]].mean(axis=0)
nullB = L[perms[:, ja], perms[:, jb]].mean(axis=1)
cellsB = ["shared beginning", "shared letters", "common subsequence", "one inside the other"]
pB, minpB, fwB = core.minp_familywise(realB, nullB)
print(f"\nBLOCK B  like openers on neighbouring surahs: best cell p = {minpB:.5f}; family-wise p = {fwB:.5f}  ({len(joins)} joins, {B} worlds)")
for c in np.argsort(pB):
    print(f"   {cellsB[c]:<22} real {realB[c]:.3f}   worlds mean {nullB[:, c].mean():.3f}   p = {pB[c]:.5f}")
print("   joins: " + "  ".join(f"{SO[a]}|{SO[b]}" for a, b in joins))

# ------------------------------------------------------------------ the ledger, in bits
lg = lambda n: math.lgamma(n + 1) / math.log(2)                             # noqa: E731
sizes = [len(x) for x in SLOT_SURAHS]
bits_labels = lg(29) - sum(lg(k) for k in sizes)
print(f"\nledger: openers on surahs {bits_labels:.1f} bits; which 29 of 114 {lg(114) - lg(29) - lg(85):.1f}; which 14 of 28 letters {lg(28) - 2 * lg(14):.1f}")
core.save("s2_built", {
    "A": {"familywise_p": fw, "best_p": minp, "cells": [{"cell": cells[c], "real": float(abs(real[c])), "worlds_mean": float(abs(null[:, c].mean())), "p": float(p[c])} for c in range(len(cells))]},
    "B": {"familywise_p": fwB, "best_p": minpB, "joins": len(joins), "cells": [{"cell": cellsB[c], "real": float(realB[c]), "worlds_mean": float(nullB[:, c].mean()), "p": float(pB[c])} for c in range(4)]},
    "ledger_bits": {"labels": bits_labels},
}, __file__)
