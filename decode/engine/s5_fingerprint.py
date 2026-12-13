#!/usr/bin/env python3
"""
decode/engine/s5_fingerprint.py - stage 5: fingerprints, with length, period and place held equal.

Block M (which surahs carry letters). The unchecked item from May: the "fingerprint" methods
    (letter profile, function words, word classes, vocabulary, classifier) were never re-run
    against comparable surahs. Pool: the 61 long surahs. From every feature, length (log letters),
    Meccan / Medinan and traditional order are taken out first (straight-line fit on the 61).
    Cells: every single feature (23, plus the control); every pair of features (253: two-feature
    rules); six blocks (letters, function words, word classes, vocabulary, rhyme, all together).
    Statistic of a cell: how well a straight-line rule built on the other 60 surahs ranks the
    left-out surah (leave-one-out AUC). Worlds: 29 of the 61 drawn within strata (5,000).
    Control that must be found: Book words (roots ktb, nzl, qrA, Ayy) among the first 15 words.
Block F (which family). Two-feature rules for the labels, never searched: for every feature and
    every pair (351 cells), how many of the 23 surahs in the four repeated families are put in
    their own family by the nearest family centre built without them. Worlds: block worlds
    (5,000): valid but blunt (a block world shares 23.5 of 60 same-family pairs with the real one).
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402
import features  # noqa: E402
from core import MUQ  # noqa: E402

core.banner("stage 5: fingerprints")
rng = np.random.default_rng(core.SEED)
B = 5_000
F = features.build()
size = {s: F["nlet"][s - 1] for s in F["S"]}
LONG = [s for s in F["S"] if size[s] >= min(size[m] for m in MUQ)]
li = np.array([s - 1 for s in LONG])
X, names = features.table(F, li)
BOOK = {"ktb", "nzl", "qrA", "Ayy"}
bookhead = np.array([sum(w["root"] in BOOK for w in [w for v in F["morph"][s] for w in v][:15]) for s in F["S"]], float)

# ------------------------------------------------------------------ block M
XL = X[li]
ctrl = [names.index(k) for k in ("loglet", "meccan", "order")]
D0 = np.column_stack([np.ones(len(LONG)), XL[:, ctrl]])
keep = [j for j in range(len(names)) if j not in ctrl]
fn = [names[j] for j in keep] + ["bookhead"]
R = np.column_stack([XL[:, keep], bookhead[li]])
R = R - D0 @ np.linalg.lstsq(D0, R, rcond=None)[0]
R = (R - R.mean(0)) / R.std(0)
nf = len(fn) - 1                                                    # the control is not paired
designs, cells = [], []
for j in range(len(fn)):
    designs.append([j]); cells.append(fn[j])                        # noqa: E702
for a, b in itertools.combinations(range(nf), 2):
    designs.append([a, b]); cells.append(f"{fn[a]} + {fn[b]}")      # noqa: E702
for blk in ("let", "fw", "pos", "root", "rhy"):
    designs.append([j for j in range(nf) if fn[j].startswith(blk)]); cells.append(f"block {blk}")   # noqa: E702
designs.append([j for j in range(nf) if fn[j][:-1] in ("let", "fw", "pos", "root", "rhy")]); cells.append("block all")   # noqa: E702
st = core.strata(LONG, {s: size[s] for s in LONG}, F["meta"])
mem = core.members(LONG, st)
Y = np.vstack([mem[None, :], core.member_worlds(rng, B, st, mem)]).astype(float)        # row 0 = the Book
n1 = Y.sum(axis=1)
n0 = Y.shape[1] - n1
A = np.zeros((Y.shape[0], len(cells)))
for c, cols in enumerate(designs):
    D = np.column_stack([np.ones(len(LONG)), R[:, cols]])
    H = D @ np.linalg.pinv(D)
    h = np.diag(H)
    loo = (Y @ H - Y * h) / (1 - h)
    ranks = np.argsort(np.argsort(loo, axis=1), axis=1) + 1
    A[:, c] = ((ranks * Y).sum(axis=1) - n1 * (n1 + 1) / 2) / (n1 * n0)
pM, minpM, fwM = core.minp_familywise(A[0], A[1:])
oM = np.argsort(pM)
print(f"\nBLOCK M  which surahs carry letters: best cell p = {minpM:.5f}; family-wise p = {fwM:.4f}  ({len(cells)} cells, {B} worlds)")
for c in oM[:10]:
    print(f"   {cells[c]:<22} AUC {A[0, c]:.3f}   worlds mean {A[1:, c].mean():.3f}   p = {pM[c]:.5f}")
for name in ("bookhead", "block let", "block fw", "block pos", "block root", "block rhy", "block all"):
    c = cells.index(name)
    print(f"   [{name:<10}] AUC {A[0, c]:.3f}   worlds mean {A[1:, c].mean():.3f}   p = {pM[c]:.5f}")

# ------------------------------------------------------------------ block F
mi = np.array([s - 1 for s in MUQ])
Z = X[mi]
Z = (Z - Z.mean(0)) / Z.std(0)
fcells = [(j,) for j in range(len(names))] + list(itertools.combinations(range(len(names)), 2))
XC = np.zeros((len(fcells), 29, 2))
for c, js in enumerate(fcells):
    for d, j in enumerate(js):
        XC[c, :, d] = Z[:, j]
lab = core.family_labels()
big = [f for f in range(len(core.FAMS)) if (core.FAM_REAL == f).sum() > 1]


def correct(lab):
    L = np.stack([lab == f for f in big], axis=1).astype(float)                # [29, G]
    sums = np.einsum("cnd,ng->cgd", XC, L)
    cnt = L.sum(axis=0)
    cent = (sums[:, None, :, :] - XC[:, :, None, :] * L[None, :, :, None]) / (cnt[None, None, :, None] - L[None, :, :, None])
    d2 = ((XC[:, :, None, :] - cent) ** 2).sum(axis=-1)                         # [C, 29, G]
    inbig = L.sum(axis=1) > 0
    return ((d2.argmin(axis=2) == L.argmax(axis=1)[None, :]) & inbig[None, :]).sum(axis=1).astype(float)


realF = correct(lab)
W = core.block_worlds(rng, B)
nullF = np.stack([correct(w) for w in W])
pF, minpF, fwF = core.minp_familywise(realF, nullF)
oF = np.argsort(pF)
fname = lambda js: " + ".join(names[j] for j in js)                             # noqa: E731
print(f"\nBLOCK F  which family, by one or two features: best cell p = {minpF:.5f}; family-wise p = {fwF:.4f}  ({len(fcells)} cells, {B} block worlds)")
for c in oF[:8]:
    print(f"   {fname(fcells[c]):<22} right {int(realF[c])} of 23   worlds mean {nullF[:, c].mean():.1f}   p = {pF[c]:.5f}")
core.save("s5_fingerprint", {
    "M": {"cells": len(cells), "worlds": B, "familywise_p": fwM, "best_p": minpM,
          "top": [{"cell": cells[c], "auc": float(A[0, c]), "worlds_mean": float(A[1:, c].mean()), "p": float(pM[c])} for c in oM[:20]],
          "named": {n: {"auc": float(A[0, cells.index(n)]), "p": float(pM[cells.index(n)])} for n in ("bookhead", "block let", "block fw", "block pos", "block root", "block rhy", "block all")}},
    "F": {"cells": len(fcells), "worlds": B, "familywise_p": fwF, "best_p": minpF,
          "top": [{"cell": fname(fcells[c]), "right": int(realF[c]), "worlds_mean": float(nullF[:, c].mean()), "p": float(pF[c])} for c in oF[:20]]},
}, __file__)
