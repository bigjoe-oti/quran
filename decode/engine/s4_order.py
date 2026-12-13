#!/usr/bin/env python3
"""
decode/engine/s4_order.py - stage 4: do surahs under one opener share an ORDER of content?

Never tested before: every content test so far treated a surah as a bag of words.
For every pair of the 61 long surahs (1,830 pairs), measures that only order can move:
    align verses    best in-order matching of verses (verses alike by shared roots, rare roots
                    weighing more), as a z-score against the same pair with one surah's verses
                    in random order (200 orders). Bag-of-words likeness cancels out.
    align tenths    the same with each surah cut into 10 equal stretches.
    where roots     for roots both surahs use: does a root that comes early in one come early in
                    the other? weighted rank correlation of mean positions.
    where rare      the same, roots found in at most 50 verses of the Book only.
    contour         verse-length profile along the surah (20 steps): correlation.
    The first three again on the BODY only: the first and last tenth of every surah cut off
    (at least 3 verses each end), so the known opening formula and closing return cannot carry it.
Nearness in the Book is taken out first: every pair's value is read against the mean of pairs
the same number of surahs apart.

Block F (families): mean remainder over same-family pairs; baseline = letter-surah pairs only.
    Stand-in worlds: block worlds (families stay unbroken runs of the same sizes among the
    letter-surahs, dealt out in a new order: 20,000). Valid but blunt: a block world shares on
    average 23.5 of its 60 same-family pairs with the real families.
Block M (membership): pairs where both surahs carry letters against all other pairs of long
    surahs. NOT blind: the gap was seen in a development printout (stage 4 never scrambled which
    surahs carry letters) before this block was written. The measures were fixed before that.
    Stand-in worlds: 29 of the 61 long surahs drawn within strata (Meccan / Medinan x thirds by
    length), 20,000.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402
from core import MUQ  # noqa: E402

core.banner("stage 4: order of content")
rng = np.random.default_rng(core.SEED)
morph = core.load_morph()
B, NSH = 20_000, 200

df = Counter()
nverses = 0
for s in range(1, 115):
    for v in morph[s]:
        nverses += 1
        df.update({w["root"] for w in v if w["root"]})
roots = sorted(df)
RI = {r: i for i, r in enumerate(roots)}
idf = np.array([np.log(nverses / df[r]) for r in roots])
rare = np.array([df[r] <= 50 for r in roots])


def body(s, trim):
    vs = morph[s]
    if not trim:
        return vs
    k = max(3, round(0.1 * len(vs)))
    return vs[k:len(vs) - k]


def verse_matrix(s, parts=None, trim=False):
    vs = [[RI[w["root"]] for w in v if w["root"]] for v in body(s, trim)]
    if parts:
        cut = np.linspace(0, len(vs), parts + 1).round().astype(int)
        vs = [[r for v in vs[a:b] for r in v] for a, b in zip(cut, cut[1:])]
    M = np.zeros((len(vs), len(roots)))
    for i, v in enumerate(vs):
        for r, n in Counter(v).items():
            M[i, r] = (1 + np.log(n)) * idf[r]
    return M / np.linalg.norm(M, axis=1, keepdims=True).clip(min=1e-12)


def align_z(Ma, Mb):
    if len(Ma) > len(Mb):
        Ma, Mb = Mb, Ma
    sim = Ma @ Mb.T                                             # [rows, cols]
    cols = sim.shape[1]
    perm = np.vstack([np.arange(cols)] + [rng.permutation(cols) for _ in range(NSH)])
    H = np.zeros((NSH + 1, cols))
    for i in range(sim.shape[0]):
        row = sim[i][perm]
        diag = np.hstack([np.zeros((NSH + 1, 1)), H[:, :-1]]) + row
        H = np.maximum.accumulate(np.maximum(H, diag), axis=1)
    sc = H[:, -1]
    return (sc[0] - sc[1:].mean()) / sc[1:].std()


def positions(s, trim=False):
    pos = defaultdict(list)
    vs = body(s, trim)
    n = len(vs)
    for i, v in enumerate(vs):
        for w in v:
            if w["root"]:
                pos[RI[w["root"]]].append((i + 0.5) / n)
    return {r: float(np.mean(x)) for r, x in pos.items()}


def wcorr(x, y, w):
    x, y = rankdata(x), rankdata(y)
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    c = np.average((x - mx) * (y - my), weights=w)
    return c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w))


def contour(s, k=20):
    L = np.array([len(v) for v in morph[s]], float)
    x = (np.arange(len(L)) + 0.5) / len(L)
    c = np.interp((np.arange(k) + 0.5) / k, x, L)
    return (c - c.mean()) / (c.std() or 1)


text = core.load_text()
size = {s: sum(len(w) for v in text[s] for w in v) for s in text}
LONG = [s for s in range(1, 115) if size[s] >= min(size[m] for m in MUQ)]
NL = len(LONG)
VM = {s: verse_matrix(s) for s in LONG}
TM = {s: verse_matrix(s, 10) for s in LONG}
POS = {s: positions(s) for s in LONG}
CON = {s: contour(s) for s in LONG}
VMb = {s: verse_matrix(s, trim=True) for s in LONG}
TMb = {s: verse_matrix(s, 10, trim=True) for s in LONG}
POSb = {s: positions(s, trim=True) for s in LONG}
pairs = [(i, j) for i in range(NL) for j in range(i + 1, NL)]
cells = ["align verses", "align tenths", "where roots", "where rare", "contour",
         "align verses | body", "align tenths | body", "where roots | body"]
M = np.zeros((len(pairs), len(cells)))
for k, (i, j) in enumerate(pairs):
    a, b = LONG[i], LONG[j]
    M[k, 0] = align_z(VM[a], VM[b])
    M[k, 1] = align_z(TM[a], TM[b])
    sh = np.array(sorted(set(POS[a]) & set(POS[b])))
    xa, xb = np.array([POS[a][r] for r in sh]), np.array([POS[b][r] for r in sh])
    M[k, 2] = wcorr(xa, xb, idf[sh])
    rr = rare[sh]
    M[k, 3] = wcorr(xa[rr], xb[rr], idf[sh][rr]) if rr.sum() > 5 else 0.0
    M[k, 4] = float(CON[a] @ CON[b]) / 20
    M[k, 5] = align_z(VMb[a], VMb[b])
    M[k, 6] = align_z(TMb[a], TMb[b])
    shb = np.array(sorted(set(POSb[a]) & set(POSb[b])))
    M[k, 7] = wcorr(np.array([POSb[a][r] for r in shb]), np.array([POSb[b][r] for r in shb]), idf[shb])
pi, pj = np.array(pairs).T
gap = np.abs(np.array(LONG)[pi] - np.array(LONG)[pj])
EDGES = [2, 3, 5, 7, 13, 25]                                     # surahs apart: 1, 2, 3-4, 5-6, 7-12, 13-24, 25+
bins = np.searchsorted(EDGES, gap, side="right")
muq_pos = np.array([LONG.index(s) for s in MUQ])
size_l = {s: size[s] for s in LONG}
st = core.strata(LONG, size_l, core.load_meta())


def remainder(mask):
    """Each pair's value minus the mean of the masked pairs equally far apart in the Book."""
    bm = np.array([M[mask & (bins == b)].mean(axis=0) for b in range(len(EDGES) + 1)])
    return M - bm[bins]


# ---------------------------------------------------------------- block M: membership
mem = core.members(LONG, st)
Rall = remainder(np.ones(len(pairs), bool))


def Tm(member):
    """member: [worlds, 61] bool -> [worlds, cells]: both-carry pairs minus all other pairs"""
    both = (member[:, pi] & member[:, pj]).astype(float)
    nb = both.sum(axis=1, keepdims=True)
    return both @ Rall / nb - (1 - both) @ Rall / (len(pairs) - nb)


realM = Tm(mem[None, :])[0]
nullM = Tm(core.member_worlds(rng, B, st, mem))
pM, minpM, fwM = core.minp_familywise(realM, nullM)
kind = mem[pi].astype(int) + mem[pj].astype(int)
print(f"\nBLOCK M  both carry letters against other pairs: best cell p = {minpM:.5f}; family-wise p = {fwM:.5f}  ({len(cells)} cells, {B} worlds)")
for c in np.argsort(pM):
    print(f"   {cells[c]:<22} both {M[kind == 2, c].mean():+.3f}  one {M[kind == 1, c].mean():+.3f}  neither {M[kind == 0, c].mean():+.3f}   gap, nearness out {realM[c]:+.3f}   p = {pM[c]:.5f}")

# ---------------------------------------------------------------- block F: families
lab = core.family_labels()
real_mem = np.zeros(NL, bool)
real_mem[muq_pos] = True
mm = real_mem[pi] & real_mem[pj]
Rf = remainder(mm)


def on61(lab29):
    out = np.full((lab29.shape[0], NL), -1)
    out[:, muq_pos] = lab29
    return out


def Tf(lab61):
    same = ((lab61[:, pi] == lab61[:, pj]) & (lab61[:, pi] >= 0)).astype(float)
    return same @ Rf / same.sum(axis=1, keepdims=True)


l61 = on61(lab[None, :])
realF = Tf(l61)[0]
nullF = Tf(on61(core.block_worlds(rng, B)))
pF, minpF, fwF = core.minp_familywise(realF, nullF)
same = (l61[0][pi] == l61[0][pj]) & (l61[0][pi] >= 0)
near = mm & (gap <= 6)
print(f"\nBLOCK F  same family, nearness out: best cell p = {minpF:.5f}; family-wise p = {fwF:.4f}  ({len(cells)} cells, {B} block worlds)")
for c in np.argsort(pF):
    print(f"   {cells[c]:<22} remainder {realF[c]:+.3f}   p = {pF[c]:.5f}   | letter-surah pairs up to 6 apart: same family {M[near & same, c].mean():+.3f} (n={int((near & same).sum())}), different {M[near & ~same, c].mean():+.3f} (n={int((near & ~same).sum())})")
fam_rows = {}
for f in np.unique(lab):
    m = same & (l61[0][pi] == f)
    if m.sum():
        fam_rows[core.FAMS[f]] = {"pairs": int(m.sum()), "align_verses": float(M[m, 0].mean()), "align_verses_body": float(M[m, 5].mean())}
print("   per family (align verses, whole / body): " + "  ".join(f"{k}: {v['align_verses']:+.2f} / {v['align_verses_body']:+.2f} ({v['pairs']} pairs)" for k, v in fam_rows.items()))
core.save("s4_order", {
    "pairs": len(pairs), "worlds": B,
    "M": {"familywise_p": fwM, "best_p": minpM, "blind": False,
          "cells": [{"cell": cells[c], "both": float(M[kind == 2, c].mean()), "one": float(M[kind == 1, c].mean()), "neither": float(M[kind == 0, c].mean()), "gap": float(realM[c]), "p": float(pM[c])} for c in range(len(cells))]},
    "F": {"familywise_p": fwF, "best_p": minpF, "per_family": fam_rows,
          "cells": [{"cell": cells[c], "remainder": float(realF[c]), "p_block": float(pF[c]), "near_same": float(M[near & same, c].mean()), "near_diff": float(M[near & ~same, c].mean())} for c in range(len(cells))]},
}, __file__)
np.save(core.RES / "s4_pair_matrix.npy", M)
