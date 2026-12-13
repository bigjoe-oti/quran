#!/usr/bin/env python3
"""
decode/engine/s3_rhythm.py - stage 3: the sound-shape of an opener against the rhythm of its surah.

Rhyme was tested in wave 3 and is left out. Here: length and weight.
Opener side (facts about the alphabet: the letters' names as recited - alif, lam, mim, sad, ra,
kaf, ha, ya, ayn, ta, sin, ha, qaf, nun - an assumption named as such):
    letters      number of letters
    syllables    letters + 1 where alif is present (a-lif is the one two-syllable name)
    closed       share of names ending on a consonant (lam mim sad kaf ayn sin qaf nun, alif)
Surah side (vowelled text of the morphology file, the letters themselves removed):
    syllables per verse: the first verse after the letters, mean of the first 3, of the first 10,
    of all, and the median; share of heavy syllables in the first verse, the first 10, all;
    number of verses (log).
Cell = one opener measure x one surah measure: |rank correlation| over the 14 slots (a slot's
surahs averaged). 27 cells. Stand-in worlds: the openers dealt again over the slots (20,000).
"""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402
import features  # noqa: E402
from core import OPENERS, SLOT_SURAHS  # noqa: E402

core.banner("stage 3: sound-shape of the opener against the surah's rhythm")
rng = np.random.default_rng(core.SEED)
B = 20_000
F = features.build()
OPEN_NAMES = set("رهيطح")
X = np.array([[len(o), len(o) + ("ا" in o), np.mean([ch not in OPEN_NAMES for ch in o])] for o in OPENERS], float)
xn = ["letters", "syllables", "closed"]


def surah_side(s):
    sy = np.array(F["syl"][s - 1], float)
    n, h = sy[:, 0], sy[:, 1]
    return [n[0], n[:3].mean(), n[:10].mean(), n.mean(), np.median(n),
            h[0] / n[0], h[:10].sum() / n[:10].sum(), h.sum() / n.sum(), np.log(len(n))]


yn = ["syl verse 1", "syl first 3", "syl first 10", "syl all", "syl median", "heavy verse 1", "heavy first 10", "heavy all", "verses"]
Y = np.array([np.mean([surah_side(s) for s in ss], axis=0) for ss in SLOT_SURAHS])      # [14, 9]


def unit(M):
    R = np.apply_along_axis(rankdata, 0, M)
    R = R - R.mean(axis=0)
    return R / np.linalg.norm(R, axis=0)


Xu, Yu = unit(X), unit(Y)
SO = core.slot_openers()
own = np.array([OPENERS.index(o) for o in SO])
perms = np.stack([rng.permutation(14) for _ in range(B)])
cells = [f"{a} x {b}" for a in xn for b in yn]
rho = (Xu[own].T @ Yu).ravel()
null = np.abs(np.einsum("bsx,sy->bxy", Xu[perms], Yu).reshape(B, -1))
p, minp, fw = core.minp_familywise(np.abs(rho), null)
print(f"\nbest cell p = {minp:.5f}; family-wise p = {fw:.4f}  ({len(cells)} cells, {B} worlds)")
for c in np.argsort(p)[:8]:
    print(f"   {cells[c]:<28} rho = {rho[c]:+.2f}   p = {p[c]:.5f}")
core.save("s3_rhythm", {"cells": len(cells), "worlds": B, "best_p": minp, "familywise_p": fw,
                        "top": [{"cell": cells[c], "rho": float(rho[c]), "p": float(p[c])} for c in np.argsort(p)[:12]]}, __file__)
