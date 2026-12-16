#!/usr/bin/env python3
"""
decode/wave11/m6_rules.py - module 6: can the opener be worked out from the surah's own numbers?

For each of the 29 surahs, five numbers of the surah: its number in the Book, its verses (as the Book numbers
them), its words and its letters (body text: opening letters and opening Basmala aside), its place among the 29.
And five numbers of its opener: its value (eastern abjad), how many letters it has, the sum of its letters'
places in the abjad order, the value of its first letter, the value of its last letter.
For each of the 25 pairings (surah number N, opener number F):
  rank agreement  |Spearman correlation| of N and F over the 29 surahs                    25 cells
  division        how many surahs have N divisible by F (F above 1)                        25 cells
  remainder       for every modulus q from 2 to 30: how many surahs have N = F modulo q   725 cells
Three tables, because an opener's count of letters does not depend on which letters they are:
  length   the 155 cells of "how many letters it has", against 40,000 free deals (the 14 openers dealt again
           over the 14 groups of surahs);
  deal     the 620 cells of the four other opener numbers, against 40,000 deals that move an opener only to a
           group whose opener has as many letters (3,456 such deals exist);
  letters  the same 620 cells, against 40,000 systems of other letters in the same places.
Module figure: the smallest of the three family-wise figures x 3. Seeds: 55000 (length), 51000 (deal),
53000 (letters), each counted up over 32 jobs.

Changed twice after reviews on 16 December 2026 (the first version was run on the real letters before them):
  - a sixth opener number, "its place among the 14 openers in the order of the Book", is gone. It is a label
    that follows the surah number by construction, so it fixed the deal figure between 0.10 and 0.20 for any
    letters at all;
  - worlds raised from 5,000 and 3,000 to 40,000 each: with 775 cells the first version could not return a
    figure below 0.09 however strong a rule was;
  - the deal table used free deals for every opener number. Longer openers sit on longer surahs in the Book,
    and an opener's value grows with its length whatever its letters are, so under the Book's own arrangement
    that table fell to 0.05 or below for about one random letter set in ten. Length now has a table of its
    own, and the values are tested with length held fixed. The review that found this had measured the length
    cells under the Book's arrangement (about 0.27), so that one figure was known before the final run.
Some cells repeat others (a value and its abjad place agree modulo 3 and 9; a surah's number and its place
among the 29 have the same ranks). Repeats keep the test fair: the same cells are in the observed row and in
every world.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import MUQ0, OPENERS, OP_SLOTS, POS_OPENER  # noqa: E402

QS = np.arange(2, 31)
NNAMES = ("its number in the Book", "its verses", "its words", "its letters", "its place among the 29")
FNAMES = ("opener's value", "opener's letters", "opener's abjad places", "value of first letter", "value of last letter")
WORLDS = (("length", 40000), ("deal", 40000), ("letters", 40000))
NF = len(FNAMES)
FI = np.concatenate([np.repeat(np.arange(NF), 5), np.repeat(np.arange(NF), 5), np.repeat(np.arange(NF), 5 * len(QS))])  # per cell: its opener number
COLS = {"length": np.flatnonzero(FI == 1), "deal": np.flatnonzero(FI != 1), "letters": np.flatnonzero(FI != 1)}
SAME_LENGTH = [np.array([k for k, sl in enumerate(OP_SLOTS) if len(sl) == n]) for n in sorted({len(sl) for sl in OP_SLOTS})]
S: dict = {}


def ranks(x):
    """Average ranks along the last axis."""
    o = np.argsort(x, -1, kind="stable")
    r = np.empty_like(o, dtype=float)
    np.put_along_axis(r, o, np.arange(x.shape[-1], dtype=float)[None, :].repeat(len(x), 0), -1)
    xs = np.take_along_axis(x, o, -1)
    for row in range(len(x)):                       # ties: average
        v, start, cnt = np.unique(xs[row], return_index=True, return_counts=True)
        for s0, c in zip(start[cnt > 1], cnt[cnt > 1]):
            r[row, o[row, s0:s0 + c]] = s0 + (c - 1) / 2
    return r


def features(m, deal):
    """Per world: (n, 5, 29) numbers of each surah's opener. deal[t] = which opener sits on group t."""
    val, order = S["val"][m], S["order"][m]
    tok = np.stack([val[:, sl].sum(1) for sl in OP_SLOTS], 1)
    nlet = np.array([len(sl) for sl in OP_SLOTS])
    orders = np.stack([order[:, sl].sum(1) for sl in OP_SLOTS], 1)
    first = np.stack([val[:, sl[0]] for sl in OP_SLOTS], 1)
    last = np.stack([val[:, sl[-1]] for sl in OP_SLOTS], 1)
    op = deal[:, POS_OPENER]                                                  # (n, 29): the opener on each surah
    rows = np.arange(len(m))[:, None]
    return np.stack([tok[rows, op], nlet[op], orders[rows, op], first[rows, op], last[rows, op]], 1).astype(np.int64)


def cells(F):
    N = S["N"]                                                                # (5, 29)
    n = len(F)
    rN = S["rN"]
    out = []
    for fi in range(NF):
        rf = ranks(F[:, fi].astype(float))
        rf = rf - rf.mean(1, keepdims=True)
        sf = np.sqrt((rf ** 2).sum(1))
        for ni in range(5):
            with np.errstate(invalid="ignore", divide="ignore"):
                rho = (rf * rN[ni][None, :]).sum(1) / (sf * S["sN"][ni])
            out.append(np.abs(np.nan_to_num(rho)))
    for fi in range(NF):
        f = F[:, fi]
        for ni in range(5):
            out.append(((f > 1) & (N[ni][None, :] % np.maximum(f, 1) == 0)).sum(1).astype(float))
    for fi in range(NF):
        for ni in range(5):
            diff = N[ni][None, :] - F[:, fi]
            out += list(((diff[:, None, :] % QS[None, :, None]) == 0).sum(2).astype(float).T)
    return np.stack(out, 1).reshape(n, -1)


def same_length_deals(rng, n):
    """The observed deal with openers changing places only among openers of the same length."""
    sig = np.tile(np.arange(14), (n, 1))
    for cls in SAME_LENGTH:
        sig[:, cls] = rng.permuted(np.tile(cls, (n, 1)), axis=1)
    return sig[:, S["deal"]]


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    if kind == "length":
        full = cells(features(np.tile(S["m"], (n, 1)), w11.deals(rng, n)))
    elif kind == "deal":
        full = cells(features(np.tile(S["m"], (n, 1)), same_length_deals(rng, n)))
    else:
        full = cells(features(w11.letter_maps(rng, n, "letters"), np.tile(S["deal"], (n, 1))))
    return full[:, COLS[kind]]


def main():
    t0 = time.time()
    w11.banner("module 6: the opener from the surah's own numbers")
    d = w11.load()
    N = np.stack([MUQ0 + 1, d.nverses[MUQ0], d.nwords[MUQ0], d.nbody[MUQ0], np.arange(1, 30)]).astype(np.int64)   # verses: Book count; words, letters: body
    rN = ranks(N.astype(float))
    rN = rN - rN.mean(1, keepdims=True)
    S.update(d=d, N=N, rN=rN, sN=np.sqrt((rN ** 2).sum(1)), val=w11.numbering("east"), order=w11.numbering("abjad order"),
             m=w11.observed_map(), deal=w11.observed_deal())
    real_all = cells(features(S["m"][None, :], S["deal"][None, :]))[0]
    pairs = [(f, n) for f in FNAMES for n in NNAMES]
    names_all = [f"rank agreement: {f} with {n}" for f, n in pairs] + [f"division: {n} divisible by {f}" for f, n in pairs]
    names_all += [f"remainder mod {q}: {n} = {f}" for f, n in pairs for q in QS]
    assert len(names_all) == len(real_all) == len(FI)
    out, figs = {"real": w11.REAL, "openers": OPENERS}, []
    for kind, n in WORLDS:
        real, names = real_all[COLS[kind]], [names_all[k] for k in COLS[kind]]
        null = np.concatenate(w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"length": 55000, "deal": 51000, "letters": 53000}[kind])]))
        p, minp, fw = w11.eng.minp_familywise(real, null)
        print(f"\n--- {len(real)} cells against {len(null)} worlds: {kind} · best cell p = {minp:.4f} · worlds whose own best cell does as well: p = {fw:.3f}")
        best = np.argsort(p)[:8]
        for k in best:
            print(f"   {names[k]:<78} real {real[k]:8.3f} · worlds mean {null[:, k].mean():8.3f} · p = {p[k]:.4f}")
        out[kind] = {"familywise_p": fw, "min_p": minp, "best": [{"cell": names[k], "real": float(real[k]), "world_mean": float(null[:, k].mean()), "p": float(p[k])} for k in best]}
        figs.append((kind, fw))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 6: three figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 3 = {out['module_p']:.3f}")
    w11.save("m6_rules", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
