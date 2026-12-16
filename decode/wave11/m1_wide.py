#!/usr/bin/env python3
"""
decode/wave11/m1_wide.py - module 1: the constants sweep on wider numbers. Its grid was written before its real run.

Numbers.
  pooled  the whole system: the letter values and letter counts of wave 10, and from the body text, for each
          of the 14 letters over the 29 surahs: verses that have it, words that have it, words that begin /
          end with it, verses that end with it (each with its total over the 14); for the 14 as a set: words
          made only of them and words with none of them, in the 29 and in the Book.
  local   inside each letter-surah, for each letter of its opener: count, verses / words that have it, words
          that begin / end with it, verses that end with it, place of first use, place of last use from the
          end, longest stretch without it; for the opener as a set: total, number-value, the other letters,
          words made only of its letters, words and verses with all of them, verses with none, the place by
          which all of them have appeared; the surah's number, letters, verses, words. For each of the four
          openers that head several surahs, a shorter group over its surahs together: each letter's count and
          five word and verse counts, the opener's letters counted, its value, the other letters, the number
          of surahs, their letters, verses and words. The mean ratio of two opener letters across the surahs
          whose openers carry both, taken both ways (a to b and b to a).
Search: as wave 10 (one number; ratios; sums, differences, products; the same after digit sum, primes below,
n-th prime), 34 constants and their reciprocals, the decimal point free, tolerances 0.1%, 0.01%, 0.001%.
Worlds: letters (3,000), within (1,500), surahs (1,500).
Figures: one whole-table p per sweep and kind of world (2 x 3 = 6). Module figure: the smallest of the six x 6.

Two things the audit of 16 December 2026 found, left as they are and said here:
  - after the first real run, alignments were made a share of the valid combinations (see w11.constants_table).
    The two other rows of a table, constants reached and tightest, are not shares, so a system with common
    letters, which has more valid combinations, is a little ahead there. The real letters are common, so this
    leans towards finding something, and nothing is found;
  - the surahs world draws from the 61 long surahs but does not match the 29 for length.

Run:  python3 decode/wave11/m1_wide.py            (blind)
      WAVE11_REAL=1 python3 decode/wave11/m1_wide.py
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import BODY_STATS, K14, M14, MUQ, OPENER, OPENERS, OP_SLOTS, POS_OPENER, POS_SLOTS, SLOT_SURAHS, STAT_WORDS  # noqa: E402

WORLDS = (("letters", 3000), ("within", 1500), ("surahs", 1500))
S: dict = {}
FULL = [OPENER[s] for s in MUQ]
MR = [(K14[a], K14[b], [j for j, o in enumerate(FULL) if a in o and b in o]) for a in M14 for b in M14
      if a != b and sum(a in o and b in o for o in FULL) >= 2]
MULTI = [t for t in range(14) if len(SLOT_SURAHS[t]) > 1]
POOL5 = ("vwith", "wwith", "winit", "wfin", "vfin")


def mask_of(lt):
    return np.bitwise_or.reduce(np.left_shift(np.uint32(1), lt.astype(np.uint32)), axis=1)


def set_counts(d, masks, sidx):
    """Per row: words made only of the set, words with all of it, verses with all of it, verses with none of it."""
    out = np.zeros((len(masks), 4), dtype=np.int64)
    for s in np.unique(sidx):
        r = np.flatnonzero(sidx == s)
        mk = masks[r][:, None]
        wm, vm = d.wm[s][None, :], d.vm[s][None, :]
        out[r, 0] = ((wm & ~mk) == 0).sum(1)
        out[r, 1] = ((wm & mk) == mk).sum(1)
        out[r, 2] = ((vm & mk) == mk).sum(1)
        out[r, 3] = ((vm & mk) == 0).sum(1)
    return out


def local_group(d, val, m, a, j):
    sl, s = POS_SLOTS[j], a[:, j]
    n, lt = len(sl), m[:, POS_SLOTS[j]]
    cols, labels = [], []
    for k in range(n):
        cols.append(d.cnt[s, lt[:, k]])
        labels.append(f"{M14[sl[k]]} {STAT_WORDS['cnt']}")
        for key in BODY_STATS:
            cols.append(d.st[key][s, lt[:, k]])
            labels.append(f"{M14[sl[k]]}: {STAT_WORDS[key]}")
    tot = d.cnt[s[:, None], lt].sum(1)
    sc = set_counts(d, mask_of(lt), s)
    if n > 1:
        first = d.st["first"][s[:, None], lt]
        cols += [tot, sc[:, 1], sc[:, 2], np.where((first > 0).all(1), first.max(1), 0)]
        labels += ["its opener's letters counted", "words with all its opener's letters", "verses with all its opener's letters", "place by which all its opener's letters have appeared"]
    cols += [val[lt].sum(1), d.nlet[s] - tot, sc[:, 0], sc[:, 3]]
    labels += ["value of its opener", "its other letters", "words made only of its opener's letters", "verses with none of its opener's letters"]
    nvar = len(cols)
    cols += [s + 1, d.nlet[s], d.nverses[s], d.nwords[s]]
    labels += ["its number in the Book", "its letters", "its verses", "its words"]
    return np.stack(cols, 1).astype(np.int64), np.arange(len(cols)) < nvar, labels


def family_group(d, val, m, a, t):
    js = np.flatnonzero(POS_OPENER == t)
    ss, lt = a[:, js], m[:, OP_SLOTS[t]]
    cols, labels = [], []
    for k in range(lt.shape[1]):
        for key, tab in (("cnt", d.cnt),) + tuple((x, d.st[x]) for x in POOL5):
            cols.append(tab[ss, lt[:, k][:, None]].sum(1))
            labels.append(f"{OPENERS[t][k]}: {STAT_WORDS[key]}")
    tot = d.cnt[ss[:, :, None], lt[:, None, :]].sum((1, 2))
    cols += [tot, val[lt].sum(1), d.nlet[ss].sum(1) - tot]
    labels += ["its opener's letters counted", "value of its opener", "its other letters"]
    nvar = len(cols)
    cols += [np.full(len(m), len(js)), d.nlet[ss].sum(1), d.nverses[ss].sum(1), d.nwords[ss].sum(1)]
    labels += ["how many surahs", "their letters", "their verses", "their words"]
    return np.stack(cols, 1).astype(np.int64), np.arange(len(cols)) < nvar, labels


def mean_ratios(d, m, a):
    cols = []
    with np.errstate(invalid="ignore", divide="ignore"):
        for ka, kb, js in MR:
            cols.append((d.cnt[a[:, js], m[:, ka][:, None]] / d.cnt[a[:, js], m[:, kb][:, None]]).mean(1))
    return np.stack(cols, 1)


def pooled_group(d, val, m, a):
    b, v = len(m), val[m]
    tok = np.stack([v[:, sl].sum(1) for sl in OP_SLOTS], 1)
    nsur = np.array([len(x) for x in SLOT_SURAHS])
    cols = [v.sum(1), tok.sum(1), (tok * nsur).sum(1), w11.digsum(v).sum(1), (np.floor(np.log10(v)).astype(np.int64) + 1).sum(1), w11.digsum(tok).sum(1)]
    labels = ["sum of the 14 letter values", "sum of the 14 opener values", "sum of the opener values over the 29 surahs",
              "digit sum of the 14 letter values", "digits needed to write the 14 letter values", "digit sum of the 14 opener values"]
    cols += list(tok.T)
    labels += [f"value of {o}" for o in OPENERS]
    ownj = np.stack([d.cnt[a[:, j][:, None], m[:, POS_SLOTS[j]]].sum(1) for j in range(29)], 1)
    own = np.stack([ownj[:, POS_OPENER == t].sum(1) for t in range(14)], 1)
    cols += [own.sum(1)] + list(own.T)
    labels += ["every opener's letters counted in its own surahs"] + [f"letters of {o} counted in its own surahs" for o in OPENERS]
    cnt_s, cnt_q = d.cnt[a].sum(1), d.cnt.sum(0)
    in_s, in_q = np.take_along_axis(cnt_s, m, 1), cnt_q[m]
    cols += [in_s.sum(1)] + list(in_s.T) + [in_q.sum(1)] + list(in_q.T)
    labels += ["the 14 letters counted in the 29 surahs"] + [f"{c} counted in the 29 surahs" for c in M14]
    labels += ["the 14 letters counted in the Book"] + [f"{c} counted in the Book" for c in M14]
    ls, lq = d.nlet[a].sum(1), int(d.nlet.sum())
    cols += [in_q.sum(1) - in_s.sum(1), ls - in_s.sum(1), lq - in_q.sum(1)]
    labels += ["the 14 letters counted outside the 29 surahs", "the other 14 letters counted in the 29 surahs", "the other 14 letters counted in the Book"]
    for key in POOL5:
        x = np.take_along_axis(d.st[key][a].sum(1), m, 1)
        cols += [x.sum(1)] + list(x.T)
        labels += [f"the 14 letters, {STAT_WORDS[key]}, in the 29 surahs (summed)"] + [f"{c}: {STAT_WORDS[key]}, in the 29 surahs" for c in M14]
    um, inv = np.unique(mask_of(m), return_inverse=True)
    wo, wn = np.zeros((len(um), 114), dtype=np.int64), np.zeros((len(um), 114), dtype=np.int64)
    for s in range(114):
        w = d.wm[s][None, :]
        wo[:, s] = ((w & ~um[:, None]) == 0).sum(1)
        wn[:, s] = ((w & um[:, None]) == 0).sum(1)
    wo, wn = wo[inv], wn[inv]
    cols += [np.take_along_axis(wo, a, 1).sum(1), wo.sum(1), np.take_along_axis(wn, a, 1).sum(1), wn.sum(1)]
    labels += ["words made only of the 14 letters, in the 29 surahs", "words made only of the 14 letters, in the Book",
               "words with none of the 14 letters, in the 29 surahs", "words with none of the 14 letters, in the Book"]
    nvar = len(cols)
    fixed = [(14, "14, the letters"), (29, "29, the surahs"), (sum(len(o) for o in FULL), "the letters written in the openers"), (114, "114, the surahs of the Book")]
    cols += [np.full(b, x) for x, _ in fixed] + [(a + 1).sum(1), d.nverses[a].sum(1), np.full(b, int(d.nverses.sum())), ls, np.full(b, lq),
                                                 d.nwords[a].sum(1), np.full(b, int(d.nwords.sum()))]
    labels += [lab for _, lab in fixed] + ["sum of the 29 surah numbers", "verses in the 29 surahs", "verses in the Book", "letters in the 29 surahs",
                                           "letters in the Book", "words in the 29 surahs", "words in the Book"]
    return np.stack(cols, 1).astype(np.int64), np.arange(len(cols)) < nvar, labels


def build(m, a):
    d, val = S["d"], S["val"]
    pg = pooled_group(d, val, m, a)
    lg = [local_group(d, val, m, a, j) for j in range(29)] + [family_group(d, val, m, a, t) for t in MULTI]
    return pg, lg, mean_ratios(d, m, a)


def scores(pg, lg, mr, r):
    t = S["targets"]
    return (w11.level_scores([(pg[0][r], pg[1])], t), w11.level_scores([(g[0][r], g[1]) for g in lg], t, extra=mr[r]))


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    if kind == "surahs":
        m, a = np.tile(S["m"], (n, 1)), w11.surah_sets(rng, n, S["d"])
    else:
        m, a = w11.letter_maps(rng, n, kind, S["m"]), np.tile(S["a"], (n, 1))
    pg, lg, mr = build(m, a)
    nc = len(S["targets"].names)
    hits, err, nv = np.zeros((n, 2, 4, 3), dtype=np.int64), np.zeros((n, 2, 4, nc)), np.zeros((n, 2, 4), dtype=np.int64)
    for r in range(n):
        for sw, res in enumerate(scores(pg, lg, mr, r)):
            for lv, (h, e, k) in enumerate(res):
                hits[r, sw, lv], err[r, sw, lv], nv[r, sw, lv] = h, e, k
    return hits, err, nv


def main():
    t0 = time.time()
    w11.banner("module 1: constants on wider numbers")
    d = w11.load()
    S.update(d=d, val=w11.numbering("east"), targets=w11.Targets(w11.CONSTANTS), m=w11.observed_map(), a=w11.MUQ0.copy())
    pg, lg, mr = build(S["m"][None, :], S["a"][None, :])
    real = scores(pg, lg, mr, 0)
    pgroups, lgroups = [(pg[0][0], pg[1])], [(g[0][0], g[1]) for g in lg]
    glabels = [f"S.{s}" for s in MUQ] + [f"the {len(SLOT_SURAHS[t])} surahs of {OPENERS[t]}" for t in MULTI]
    llabels = [[f"{gl}, {x}" for x in g[2]] for gl, g in zip(glabels, lg)]
    nexpr = (w11.count_exprs(pgroups), w11.count_exprs(lgroups, extra=len(MR)))
    print(f"pooled: {pg[0].shape[1]} numbers ({int(pg[1].sum())} depend on the letters) · local: {sum(len(g[1]) for g in lg)} numbers in {len(lg)} groups, {len(MR)} mean ratios")
    out = {"real": w11.REAL, "sweeps": {}}
    figs = []
    for kind, n in WORLDS:
        res = w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 1000, "within": 3000, "surahs": 5000}[kind])])
        dh, de, dn = (np.concatenate([x[k] for x in res]) for k in range(3))
        for sw, name in enumerate(("pooled", "local")):
            print(f"\n--- {name} sweep against {len(dh)} worlds: {kind}")
            tab = w11.constants_table(S["targets"], real[sw], dh[:, sw], de[:, sw], dn[:, sw], nexpr[sw])
            out["sweeps"][f"{name}|{kind}"] = tab
            figs.append((f"{name}|{kind}", tab["whole_table_p"]))
    best = min(figs, key=lambda x: x[1])
    out["module_p"] = min(1.0, best[1] * len(figs))
    print(f"\nMODULE 1: six whole-table figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 6 = {out['module_p']:.3f}")
    out["top_pooled"] = w11.top_exprs(pgroups, [pg[2]], S["targets"], 10)
    out["top_local"] = w11.top_exprs(lgroups, llabels, S["targets"], 10)
    out["top_pooled_all"] = w11.top_exprs(pgroups, [pg[2]], S["targets"], 6, unary=True)
    for key in ("top_pooled", "top_local", "top_pooled_all"):
        print(f"\ntightest, {key}:")
        for h in out[key]:
            print(f"   {h['error_percent']:.6f}% off · {h['expression']} = {h['value']:.6g} ≈ {h['constant']}")
    w11.save("m1_wide", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
