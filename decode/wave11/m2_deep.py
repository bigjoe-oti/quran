#!/usr/bin/env python3
"""
decode/wave11/m2_deep.py - module 2: deeper combinations and built-up constants. Its grid was written before its real run.

Numbers: the 79 "classic" numbers of the pooled system (letter values and letter counts, as in wave 10, with
the fixed figures of the Book), read from module 1's pooled group.
A  Three numbers at a time: a x b / c, (a + b) / c, |a - b| / c, a x b x c, a + b + c, every choice of
   distinct numbers (about 870,000 combinations, those made only of the Book's fixed figures included: they
   are the same in every world), against the 34 constants and their reciprocals, the decimal point free, at
   0.1%, 0.01%, 0.001%.
   Cells: share of valid combinations that align at each tolerance (3); constants reached at 0.001% (1);
   tightest (1).
B  Built-up constants: every product and every ratio of two of pi, e, phi, sqrt(2), sqrt(3), sqrt(5), Euler's
   gamma, ln 2 (56 targets; e / phi, the first edition's figure, is one of them). The four levels of wave 10.
   Figure: the whole-table p.
Worlds: letters (2,000) and within (1,000) for each block. Module figure: the smallest of the four x 4.
"""
import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import m1_wide  # noqa: E402
import w11  # noqa: E402

CLASSIC = np.r_[0:68, 147:158]
VAR = np.arange(79) < 68
PI, PJ = np.triu_indices(79, 1)
TR = np.array(list(itertools.combinations(range(79), 3)))
OWN = (np.arange(79)[None, :] == PI[:, None]) | (np.arange(79)[None, :] == PJ[:, None])
BASE8 = {"pi": math.pi, "e": math.e, "phi": w11.PHI, "sqrt(2)": 2 ** 0.5, "sqrt(3)": 3 ** 0.5, "sqrt(5)": 5 ** 0.5,
         "Euler's gamma": 0.5772156649015329, "ln 2": math.log(2)}
BUILT = {}
for (na, a), (nb, b) in itertools.combinations(BASE8.items(), 2):
    BUILT[f"{na} x {nb}"] = a * b
    BUILT[f"{na} / {nb}"] = a / b
S: dict = {}
WORLDS = (("letters", 2000), ("within", 1000))


def three(v):
    """log10 fractional parts of every three-number combination."""
    v = v.astype(float)
    v[v <= 0] = np.nan
    lv = np.log10(v)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = np.abs(v[PI] - v[PJ])
        d[d == 0] = np.nan
        blocks = [np.where(OWN, np.nan, x[:, None] - lv[None, :]).ravel() for x in (lv[PI] + lv[PJ], np.log10(v[PI] + v[PJ]), np.log10(d))]
        blocks += [lv[TR].sum(1), np.log10(v[TR].sum(1))]
    return np.concatenate(blocks) % 1


def one(v):
    ta, tb = S["ta"], S["tb"]
    h, e, n = ta.score(three(v))
    cells = [h[0] / n, h[1] / n, h[2] / n, int((e <= 1e-5).sum()), -e.min()]
    return cells, w11.level_scores([(v, VAR)], tb)


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    m = w11.letter_maps(rng, n, kind, S["m"])
    pg = m1_wide.pooled_group(S["d"], S["val"], m, np.tile(S["a"], (n, 1)))[0][:, CLASSIC]
    cells, hits, err, nv = np.zeros((n, 5)), np.zeros((n, 4, 3), dtype=np.int64), np.zeros((n, 4, len(BUILT))), np.zeros((n, 4), dtype=np.int64)
    for r in range(n):
        c, res = one(pg[r])
        cells[r] = c
        for lv, (h, e, k) in enumerate(res):
            hits[r, lv], err[r, lv], nv[r, lv] = h, e, k
    return cells, hits, err, nv


def main():
    t0 = time.time()
    w11.banner("module 2: three numbers at a time, and built-up constants")
    d = w11.load()
    S.update(d=d, val=w11.numbering("east"), ta=w11.Targets(w11.CONSTANTS), tb=w11.Targets(BUILT), m=w11.observed_map(), a=w11.MUQ0.copy())
    m1_wide.S.update(d=d, val=S["val"])
    full = m1_wide.pooled_group(d, S["val"], S["m"][None, :], S["a"][None, :])
    v, labels = full[0][0, CLASSIC], [full[2][k] for k in CLASSIC]
    rc, rb = one(v)
    nthree = int(np.isfinite(three(v)).sum())
    print(f"A: {nthree:,} valid three-number combinations of {len(v)} numbers · B: {len(BUILT)} built-up constants")
    out, figs = {"real": w11.REAL}, []
    names = ["share aligned within 0.1%", "share aligned within 0.01%", "share aligned within 0.001%", "constants reached within 0.001%", "tightest (minus the error)"]
    for kind, n in WORLDS:
        res = w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 11000, "within": 13000}[kind])])
        cells, dh, de, dn = (np.concatenate([x[k] for x in res]) for k in range(4))
        print(f"\n--- A, three numbers at a time, against {len(cells)} worlds: {kind}")
        fa = w11.familywise(names, np.array(rc), cells)
        print(f"\n--- B, built-up constants, against {len(cells)} worlds: {kind}")
        fb = w11.constants_table(S["tb"], rb, dh, de, dn, w11.count_exprs([(v, VAR)]))
        out[f"A|{kind}"], out[f"B|{kind}"] = fa, fb
        figs += [(f"A|{kind}", fa["familywise_p"]), (f"B|{kind}", fb["whole_table_p"])]
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 2: four figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 4 = {out['module_p']:.3f}")
    out["top_built"] = w11.top_exprs([(v, VAR)], [labels], S["tb"], 8)
    print("\ntightest against the built-up constants (plain numbers):")
    for h in out["top_built"]:
        print(f"   {h['error_percent']:.6f}% off · {h['expression']} = {h['value']:.6g} ≈ {h['constant']}")
    w11.save("m2_deep", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
