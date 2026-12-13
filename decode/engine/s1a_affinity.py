#!/usr/bin/env python3
"""
decode/engine/s1a_affinity.py - stage 1a: does a surah's TEXT answer to its own opener?

Question: why does this opener sit on this surah. Here: through the opener's letters as they
occur in the surah's text (singly, as a set, in pairs, in order, as an acrostic, in roots).
The opening letters themselves are not part of the text (core.load_text).

Grid (declared before the real run; built on decoy labels):
  measure (per surah s and opener o, letter set S, sequence q)
    set       share of the surah's letters that are in S
    zmean     mean over the letters of S of that letter's standardised share
    zmin      the least of those (all the opener's letters high together)
    init      share of words beginning with a letter of S       (+ zinit: per letter, standardised)
    final     share of words ending with a letter of S          (+ zfinal)
    only      share of words made only of letters of S
    all       share of words containing every letter of S
    subseq    share of words containing q in order (not necessarily adjacent)
    substr    share of words containing q as written
    pair      share of adjacent letter pairs inside words with both letters in S
    bigram    share of adjacent pairs that are consecutive letters of q
    acro      runs of consecutive words whose first letters spell q, per 1000 words
    acrofin   the same with last letters
    vinit / vfinal   share of verses beginning / ending with a letter of S        (whole surah)
    vacro / vacrofin consecutive verses whose first / last letters spell q        (whole surah)
    r_only / r_all / r_init / r_subseq   roots made only of S / containing all of S /
                                         beginning with a letter of S / containing q in order
    l_all     share of distinct lemmas containing every letter of S              (whole surah)
  scope     ALL, HEAD (first tenth, at least 40 words), TAIL (last tenth), VFIRST (first word of
            each verse), VLAST (last word of each verse); root measures: ALL, HEAD, TAIL
  reference the 61 long surahs, or the 29 letter-surahs (what "high" is measured against)
  (Taking out a surah's own level across the 14 openers changes nothing here: it shifts the
   real Book and every stand-in world by the same amount.)

Statistic of a cell: mean over the 14 slots of the rank-standardised affinity of the slot's surahs
to the slot's own opener (an opener counts once, however many surahs carry it).
Stand-in worlds: the 14 openers dealt out again over the 14 slots (20,000 deals).
One test: best cell of the real Book against the best cell of each world (min-p).
Second block, per letter: is a letter high in the surahs that carry it; worlds = the 14 letters
dealt out again over the 14 carrier groups.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402
from core import LETTERS, LIDX, MUQ, MUQ_LETTERS, OPENERS, SLOT_SURAHS, bw_to_rasm  # noqa: E402

core.banner("stage 1a: text against opener")
rng = np.random.default_rng(core.SEED)
B = 20_000
text, morph = core.load_text(), core.load_morph()
S_ALL = list(range(1, 115))
nlet = {s: sum(len(w) for v in text[s] for w in v) for s in S_ALL}
LONG = [s for s in S_ALL if nlet[s] >= min(nlet[m] for m in MUQ)]
print(f"long surahs: {len(LONG)} (letter-surahs {len(MUQ)})")
OSET = [set(o) for o in OPENERS]


def is_subseq(q, w):
    it = iter(w)
    return all(ch in it for ch in q)


def scopes(verses):
    flat = [w for v in verses for w in v]
    n = max(40, round(0.1 * len(flat)))
    return {"ALL": flat, "HEAD": flat[:n], "TAIL": flat[-n:],
            "VFIRST": [v[0] for v in verses], "VLAST": [v[-1] for v in verses]}


def word_measures(words):
    """All letter and word measures of one word list, for the 14 openers. -> dict name -> [14], plus per-letter shares."""
    nL = sum(len(w) for w in words) or 1
    nW = len(words) or 1
    let = np.zeros(28)
    ini = np.zeros(28)
    fin = np.zeros(28)
    pairs = Counter()
    for w in words:
        for ch in w:
            let[LIDX[ch]] += 1
        ini[LIDX[w[0]]] += 1
        fin[LIDX[w[-1]]] += 1
        for a, b in zip(w, w[1:]):
            pairs[a + b] += 1
    nP = sum(pairs.values()) or 1
    out = {k: np.zeros(14) for k in ("set", "init", "final", "only", "all", "subseq", "substr", "pair", "bigram", "acro", "acrofin")}
    inits = "".join(w[0] for w in words)
    fins = "".join(w[-1] for w in words)
    wsets = [set(w) for w in words]
    for j, (q, S) in enumerate(zip(OPENERS, OSET)):
        idx = [LIDX[ch] for ch in S]
        out["set"][j] = let[idx].sum() / nL
        out["init"][j] = ini[idx].sum() / nW
        out["final"][j] = fin[idx].sum() / nW
        out["only"][j] = sum(ws <= S for ws in wsets) / nW
        out["all"][j] = sum(S <= ws for ws in wsets) / nW
        out["subseq"][j] = sum(is_subseq(q, w) for w in words) / nW
        out["substr"][j] = sum(q in w for w in words) / nW
        out["pair"][j] = sum(n for p, n in pairs.items() if p[0] in S and p[1] in S) / nP
        out["bigram"][j] = sum(pairs[a + b] for a, b in zip(q, q[1:])) / nP if len(q) > 1 else np.nan
        out["acro"][j] = 1000 * inits.count(q) / nW
        out["acrofin"][j] = 1000 * fins.count(q) / nW
    return out, let / nL, ini / nW, fin / nW


def root_measures(mwords):
    roots = [bw_to_rasm(w["root"]) for w in mwords if w["root"]]
    roots = [r for r in roots if r]
    n = len(roots) or 1
    out = {k: np.zeros(14) for k in ("r_only", "r_all", "r_init", "r_subseq")}
    rsets = [set(r) for r in roots]
    has = np.zeros(28)
    for rs in rsets:
        for ch in rs:
            has[LIDX[ch]] += 1
    for j, (q, S) in enumerate(zip(OPENERS, OSET)):
        out["r_only"][j] = sum(rs <= S for rs in rsets) / n
        out["r_all"][j] = sum(S <= rs for rs in rsets) / n
        out["r_init"][j] = sum(r[0] in S for r in roots) / n
        out["r_subseq"][j] = sum(is_subseq(q, r) for r in roots) / n
    return out, has / n


# ------------------------------------------------------------------ build the affinity tables
A = {}        # cell name (measure|scope) -> [114, 14]
PL = {}       # per-letter tables: name -> [114, 28]
for name in ("set", "init", "final", "only", "all", "subseq", "substr", "pair", "bigram", "acro", "acrofin"):
    for sc in ("ALL", "HEAD", "TAIL", "VFIRST", "VLAST"):
        A[f"{name}|{sc}"] = np.zeros((114, 14))
for sc in ("ALL", "HEAD", "TAIL", "VFIRST", "VLAST"):
    for k in ("let", "ini", "fin"):
        PL[f"{k}|{sc}"] = np.zeros((114, 28))
for name in ("vinit", "vfinal", "vacro", "vacrofin", "l_all"):
    A[f"{name}|ALL"] = np.zeros((114, 14))
for name in ("r_only", "r_all", "r_init", "r_subseq"):
    for sc in ("ALL", "HEAD", "TAIL"):
        A[f"{name}|{sc}"] = np.zeros((114, 14))
for sc in ("ALL", "HEAD", "TAIL"):
    PL[f"roothas|{sc}"] = np.zeros((114, 28))
PL["vini|ALL"] = np.zeros((114, 28))
PL["vfin|ALL"] = np.zeros((114, 28))

for s in S_ALL:
    i = s - 1
    verses = text[s]
    for sc, words in scopes(verses).items():
        out, let, ini, fin = word_measures(words)
        for name, v in out.items():
            A[f"{name}|{sc}"][i] = v
        PL[f"let|{sc}"][i], PL[f"ini|{sc}"][i], PL[f"fin|{sc}"][i] = let, ini, fin
    vi = "".join(v[0][0] for v in verses)
    vf = "".join(v[-1][-1] for v in verses)
    nV = len(verses)
    for j, (q, S) in enumerate(zip(OPENERS, OSET)):
        A["vinit|ALL"][i, j] = sum(ch in S for ch in vi) / nV
        A["vfinal|ALL"][i, j] = sum(ch in S for ch in vf) / nV
        A["vacro|ALL"][i, j] = 100 * vi.count(q) / nV
        A["vacrofin|ALL"][i, j] = 100 * vf.count(q) / nV
    for ch in vi:
        PL["vini|ALL"][i, LIDX[ch]] += 1 / nV
    for ch in vf:
        PL["vfin|ALL"][i, LIDX[ch]] += 1 / nV
    mflat = [w for v in morph[s] for w in v]
    n = max(40, round(0.1 * len(mflat)))
    for sc, mw in (("ALL", mflat), ("HEAD", mflat[:n]), ("TAIL", mflat[-n:])):
        out, has = root_measures(mw)
        for name, v in out.items():
            A[f"{name}|{sc}"][i] = v
        PL[f"roothas|{sc}"][i] = has
    lems = {bw_to_rasm(w["lem"]) for w in mflat if w["lem"]}
    lems = [set(x) for x in lems if x]
    for j, S in enumerate(OSET):
        A["l_all|ALL"][i, j] = sum(S <= ls for ls in lems) / (len(lems) or 1)


def zcols(M, ref):
    """
    Standardise each column against the reference surahs by rank: where a value stands among
    the reference values (ties share a place), as a normal score. One freak value cannot carry
    a cell. Columns with no spread, or not defined, become 0.
    """
    r = np.array([s - 1 for s in ref])
    Z = np.zeros_like(M, dtype=float)
    n = len(r)
    for j in range(M.shape[1]):
        col = M[r, j]
        if np.isnan(col).all() or np.nanstd(col) == 0:
            continue
        col = np.sort(col[~np.isnan(col)])
        x = np.nan_to_num(M[:, j], nan=np.nanmedian(col))
        f = (np.searchsorted(col, x, side="left") + np.searchsorted(col, x, side="right")) / (2 * len(col))
        Z[:, j] = norm.ppf(np.clip(f, 0.5 / n, 1 - 0.5 / n))
    return Z


REFS = {"R61": LONG, "R29": MUQ}
OL = [[LIDX[ch] for ch in S] for S in OSET]
cells, G = [], []                       # G[c] = [14 slots, 14 openers]: mean standardised affinity of the slot's surahs to opener j
slot_idx = [np.array([s - 1 for s in ss]) for ss in SLOT_SURAHS]


def add_cell(name, Z):
    g = np.stack([Z[ix].mean(axis=0) for ix in slot_idx])
    if g.std() > 0:
        cells.append(name)
        G.append(g)


for rname, ref in REFS.items():
    for name, M in A.items():
        add_cell(f"{name}|{rname}", zcols(M, ref))
    for sc in ("ALL", "HEAD", "TAIL", "VFIRST", "VLAST"):
        for k, label in (("let", "zmean"), ("ini", "zinit"), ("fin", "zfinal")):
            Zl = zcols(PL[f"{k}|{sc}"], ref)
            add_cell(f"{label}|{sc}|{rname}", np.stack([Zl[:, ix].mean(axis=1) for ix in OL], axis=1))
            if k == "let":
                add_cell(f"zmin|{sc}|{rname}", np.stack([Zl[:, ix].min(axis=1) for ix in OL], axis=1))
G = np.stack(G)                          # [cells, 14, 14]
print(f"cells: {len(cells)}")

# ------------------------------------------------------------------ the sweep
SO = core.slot_openers()
own = np.array([OPENERS.index(o) for o in SO])           # opener index on each slot (identity when real)
ar = np.arange(14)
T_real = G[:, ar, own].mean(axis=1)
perms = np.stack([rng.permutation(14) for _ in range(B)])
T_null = G[:, ar[None, :], perms].mean(axis=2).T          # [B, cells]
p_cell, minp, fw = core.minp_familywise(T_real, T_null)
order = np.argsort(p_cell)
print(f"\nBLOCK 1  opener against its surahs: best cell p = {minp:.5f}; family-wise p = {fw:.4f}  ({len(cells)} cells, {B} worlds)")
for c in order[:12]:
    print(f"   {cells[c]:<28} T = {T_real[c]:+.3f}   p = {p_cell[c]:.5f}")
best = order[0]
print("   best cell, slot by slot (own affinity, in standard deviations):")
print("   " + "  ".join(f"{SO[k]}:{G[best, k, own[k]]:+.2f}" for k in range(14)))
# what the sweep could have seen: the own-affinity level that would reach family-wise 0.05
null_minp = np.sort(np.array([core.perm_p(T_null[b], np.delete(T_null, b, axis=0)).min() for b in rng.choice(B, 300, replace=False)]))
p_star = float(np.quantile(null_minp, 0.05))
c0 = cells.index("zmean|ALL|R61")
t_crit = float(np.quantile(T_null[:, c0], 1 - p_star))
print(f"   detectable: a cell needs p <= {p_star:.5f}; for zmean|ALL|R61 that is T >= {t_crit:+.2f} sd (real {T_real[c0]:+.2f})")

# ------------------------------------------------------------------ per letter
CARR = [np.array([s - 1 for s in MUQ if ch in core.OPENER[s]]) for ch in MUQ_LETTERS]
ML = [LIDX[ch] for ch in MUQ_LETTERS]
lcells, GL = [], []
for rname, ref in REFS.items():
    for name, M in PL.items():
        Z = zcols(M, ref)[:, ML]
        g = np.stack([Z[ix].mean(axis=0) for ix in CARR])            # [carrier group, letter]
        if g.std() > 0:
            lcells.append(f"{name}|{rname}")
            GL.append(g)
GL = np.stack(GL)
if core.REAL:
    lown = ar.copy()
else:
    lown = core.decoy_slot_perm()
TL_real = GL[:, ar, lown].mean(axis=1)
TL_null = GL[:, ar[None, :], perms].mean(axis=2).T
pl_cell, lminp, lfw = core.minp_familywise(TL_real, TL_null)
lo = np.argsort(pl_cell)
print(f"\nBLOCK 2  letter against its carrier surahs: best cell p = {lminp:.5f}; family-wise p = {lfw:.4f}  ({len(lcells)} cells)")
for c in lo[:8]:
    print(f"   {lcells[c]:<22} T = {TL_real[c]:+.3f}   p = {pl_cell[c]:.5f}")
bl = lo[0]
print("   best cell, letter by letter: " + "  ".join(f"{MUQ_LETTERS[k]}:{GL[bl, k, lown[k]]:+.2f}" for k in range(14)))

core.save("s1a_affinity", {
    "cells": len(cells), "worlds": B, "best_p": minp, "familywise_p": fw,
    "top": [{"cell": cells[c], "T": float(T_real[c]), "p": float(p_cell[c])} for c in order[:25]],
    "best_by_slot": {SO[k]: float(G[best, k, own[k]]) for k in range(14)},
    "detectable": {"cell_p_needed": p_star, "zmean_ALL_R61_T_needed": t_crit, "real": float(T_real[c0])},
    "letters": {"cells": len(lcells), "best_p": lminp, "familywise_p": lfw,
                "top": [{"cell": lcells[c], "T": float(TL_real[c]), "p": float(pl_cell[c])} for c in lo[:15]],
                "best_by_letter": {MUQ_LETTERS[k]: float(GL[bl, k, lown[k]]) for k in range(14)}},
}, __file__)
