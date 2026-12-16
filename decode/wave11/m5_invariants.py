#!/usr/bin/env python3
"""
decode/wave11/m5_invariants.py - module 5: what the surahs of one opener hold constant.

WITHDRAWN on 16 December 2026. No figure from this module is used anywhere, and in this form it was never run
on the real letters. It is kept so that the record is whole. Two reviews found it unsound, in two different
ways. After the rebuild described below, the second review measured that it still cannot be fair to common
letters: with stand-in systems that put other common letters in the family places (none of them one of the
seven family letters) the module figure was at or below 0.05 for 19 of 150 systems, and with rare letters
there the letters table never went below 0.08. The real family letters ا ل م ر ح ط س make up 45% of the Book's
letters; no seven other letters reach 39%. So a fair comparison does not exist. Two more
faults were found: a proportion held exactly scores worse than one held nearly (0.52 against 0.002), and a
cell that too few surahs can fill ranks a system by whether it fills the cell at all. The first version (see
the end of this text) was run on the real letters and showed nothing (1.000); that figure is not used either.

Question: across the surahs that share an opener, is some proportion between the opener's own letters steadier
there than the same proportion is elsewhere in the Book?
Families: الم (S.2, 3, 29, 30, 31, 32), الر (10, 11, 12, 14, 15), حم (40 to 46), طس (26, 27, 28) and the 13
surahs whose opener begins with ال.
Counts, per surah, of each of the family's letters, on the body text (opening letters and opening Basmala
aside): times written; words that begin with it; words that end with it; verses that end with it.
Dispersion of a proportion (a against b, or a against all else) over a set of surahs = chi-square of
homogeneity divided by its degrees of freedom: 1 when the surahs differ only as coin-tossing would, larger when
they differ more. It is taken only where every surah's expected counts are 5 or more, the usual condition for
that chi-square; elsewhere the pair is left out. Common letters show larger dispersions than rare ones, so a
dispersion is never read alone:
  contrast = log dispersion in the family's own surahs
             - mean log dispersion of the same proportion over the reference sets,
the reference sets being every run of as many neighbouring long surahs (the 61 surahs at least as long as the
shortest letter-surah), the family's own set aside. Negative = steadier at home than elsewhere.
Cells (40): for each family and count, the most special pair (smallest contrast) and the general contrast
(mean over the pairs).
Worlds: letters (20,000: other letters, same surahs, same reference sets) and within (10,000).
Module figure: the smaller of the two x 2.

Rebuilt after the audit of 16 December 2026 (the first version was run on the real letters before it):
  - the first version had a third kind of world, "runs", that moved each family to a run of neighbouring
    surahs. Only 49 to 59 different runs exist and three of the real families are not runs, so about half of
    random letter sets scored 0.0007 there. The runs are now the reference sets, used for every world alike;
  - the first version read the dispersion alone, which is larger for common letters, so common letters could
    not look steady; the contrast removes that;
  - pairs with expected counts below 5 gave dispersions near zero by smallness alone; they are now left out.
"""
import itertools
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import K14, M14  # noqa: E402

FAMS = {"الم": [2, 3, 29, 30, 31, 32], "الر": [10, 11, 12, 14, 15], "حم": [40, 41, 42, 43, 44, 45, 46], "طس": [26, 27, 28],
        "ال": [2, 3, 7, 10, 11, 12, 13, 14, 15, 29, 30, 31, 32]}
KINDS = ("times written", "words that begin with it", "words that end with it", "verses that end with it")
WORLDS = (("letters", 20000), ("within", 10000))
S: dict = {}


def disp(x, y):
    """Chi-square of homogeneity / degrees of freedom along the last axis; nan where an expected count is below 5."""
    n = x + y
    X, N = x.sum(-1), n.sum(-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = X / N
        e = n * p[..., None]
        chi = ((x - e) ** 2 / (n * (p * (1 - p))[..., None])).sum(-1)
        small = (np.minimum(e, n - e) < 5).any(-1)
    return np.where(small | (N == 0), np.nan, chi / (x.shape[-1] - 1))


def table(tab, tot, ss, lt):
    """ss: (n, R, k) surahs; lt: (n, L) letters. Returns (n, R, pairs) dispersions: a against b, then a against all else."""
    x = tab[ss[:, :, :, None], lt[:, None, None, :]].astype(float)
    rest = tot[ss][..., None] - x
    L = lt.shape[1]
    cols = [disp(x[..., i], x[..., j]) for i, j in itertools.combinations(range(L), 2)] + [disp(x[..., i], rest[..., i]) for i in range(L)]
    return np.stack(cols, -1)


def contrasts(m):
    """m: (n, 14) letters. Per family and count: (n, pairs) contrast, own dispersion, reference mean log dispersion."""
    out = {}
    for fam, slots in S["slots"].items():
        lt = m[:, slots]
        own, refs = S["own"][fam], S["refs"][fam]
        for ki, (tab, tot) in enumerate(S["tabs"]):
            with np.errstate(invalid="ignore", divide="ignore"):
                d_own = table(tab, tot, np.broadcast_to(own, (len(m),) + own.shape), lt)[:, 0]
                d_ref = np.log(table(tab, tot, np.broadcast_to(refs, (len(m),) + refs.shape), lt))
                ok = np.isfinite(d_ref)
                ref = np.where(ok.any(1), np.where(ok, d_ref, 0).sum(1) / np.maximum(ok.sum(1), 1), np.nan)
                out[(fam, ki)] = (np.log(d_own) - ref, d_own, ref)
    return out


def cells(m):
    out = []
    for c, _, _ in contrasts(m).values():
        ok = ~np.isnan(c)
        lo = np.where(ok, c, np.inf).min(1)
        mean = np.where(ok.any(1), np.where(ok, c, 0).sum(1) / np.maximum(ok.sum(1), 1), np.inf)
        out += [-lo, -mean]
    return np.stack(out, 1)


def work(job):
    seed, n, kind = job
    return cells(w11.letter_maps(np.random.default_rng(seed), n, kind, S["m"]))


def main():
    t0 = time.time()
    w11.banner("module 5: what the surahs of one opener hold constant")
    d = w11.load()
    body = np.stack([np.bincount(q, minlength=28) for q in d.seq]).astype(np.int64)
    own = {fam: np.array(ss)[None, :] - 1 for fam, ss in FAMS.items()}
    refs = {}
    for fam, ss in FAMS.items():
        runs = [d.long[k:k + len(ss)] for k in range(len(d.long) - len(ss) + 1)]
        refs[fam] = np.stack([r for r in runs if set(r.tolist()) != set(own[fam][0].tolist())])
    S.update(d=d, m=w11.observed_map(), slots={fam: np.array([K14[c] for c in fam]) for fam in FAMS}, own=own, refs=refs,
             tabs=[(body, d.nbody), (d.st["winit"], d.nwords), (d.st["wfin"], d.nwords), (d.st["vfin"], np.array([len(v) for v in d.verses]))])
    print("reference sets per family:", {fam: len(r) for fam, r in refs.items()})
    real = cells(S["m"][None, :])[0]
    names = [f"{fam}, {kind}: {what}" for fam in FAMS for kind in KINDS for what in ("most special pair", "general contrast")]
    out, figs = {"real": w11.REAL}, []
    for kind, n in WORLDS:
        null = np.concatenate(w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, per=250, seed={"letters": 41000, "within": 43000}[kind])]))
        print(f"\n--- against {len(null)} worlds: {kind} (cells are minus the contrast, so larger = steadier at home than elsewhere)")
        out[kind] = w11.familywise(names, real, null)
        figs.append((kind, out[kind]["familywise_p"]))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 5: two figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 2 = {out['module_p']:.3f}")
    print("\nthe observed system, pair by pair (dispersion at home · typical dispersion over the reference sets):")
    out["pairs"] = []
    for (fam, ki), (c, d_own, ref) in contrasts(S["m"][None, :]).items():
        lab = [f"{a} against {b}" for a, b in itertools.combinations(fam, 2)] + [f"{a} against all else" for a in fam]
        lab = [x if w11.REAL else x + " (stand-in letters)" for x in lab]
        for k in np.flatnonzero(~np.isnan(c[0])):
            out["pairs"].append({"family": fam, "count": KINDS[ki], "pair": lab[k], "home": float(d_own[0][k]), "elsewhere": float(np.exp(ref[0][k]))})
            print(f"   {fam}, {KINDS[ki]}: {lab[k]} · {d_own[0][k]:.2f} · {np.exp(ref[0][k]):.2f}")
    assert all(c in M14 for fam in FAMS for c in fam)
    w11.save("m5_invariants", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
