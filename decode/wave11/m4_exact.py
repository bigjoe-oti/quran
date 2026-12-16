#!/usr/bin/env python3
"""
decode/wave11/m4_exact.py - module 4: whole numbers, exactly. Its grid was written before its real run.

Numbers: module 1's pooled group (158 numbers, 147 depend on the letters) and its local groups (1,132 numbers
in 33 groups, 1,000 depend on the letters).
A  Divisors. For every divisor from 2 to 200: how many of the letter-dependent numbers it divides (zeros are
   left out). Two tables, pooled and local: 199 cells each.
B  Numbers the Book states or is built on: the 20 numbers above ten that the text names (each found in the
   file: 11, 12, 19, 20, 30, 40, 50, 60, 70, 80, 99, 100, 200, 300, 1000, 2000, 3000, 5000, 50000, 100000)
   and 14, 29, 114, the count of verses. For each: how many one- and two-number combinations (a, a + b,
   |a - b|, a x b for numbers below 3 thousand million, a / b when it divides evenly) give exactly that number.
   Pooled, and local group by group.
   Cells: one per target and table (48).
C  Equalities inside the system: pairs of different numbers that are equal; pairs whose sum is another number
   of the group (a fixed figure of the Book counts). Pooled, and local group by group. Cells: 4.
Worlds: letters, within, surahs, 100,000 each. Nine figures (A, B, C x three kinds of world), each the share of
worlds whose own best cell does as well. Module figure: the smallest x 9.

Changed after the audit of 16 December 2026 (the first version was run on the real letters before it): the
worlds were 3,000, 1,500 and 1,500. With 398 divisor cells and nine figures, block A could not bring the module
figure below 0.59 however strong a divisor was. Nothing else changed.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import m1_wide  # noqa: E402
import w11  # noqa: E402

DIV = np.arange(2, 201)
NAMED = [11, 12, 19, 20, 30, 40, 50, 60, 70, 80, 99, 100, 200, 300, 1000, 2000, 3000, 5000, 50000, 100000]
WORLDS = (("letters", 100000), ("within", 100000), ("surahs", 100000))
S: dict = {}


def divisors(v):
    v = v[v > 0]
    return (v[None, :] % DIV[:, None] == 0).sum(1)


def combos(v, var):
    """Every one- and two-number whole result, as int64 (0 where there is none)."""
    i, j = w11.pairs(var)
    a, b = v[i], v[j]
    ok = (a > 0) & (b > 0)
    hi, lo = np.maximum(a, b), np.maximum(np.minimum(a, b), 1)
    return np.concatenate([v[var], np.where(ok, a + b, 0), np.where(ok, hi - lo, 0), np.where(ok & (a < 3e9) & (b < 3e9), a * b, 0),
                           np.where(ok & (hi % lo == 0), hi // lo, 0)])


def equalities(v, var):
    i, j = w11.pairs(var)
    a, b = v[i], v[j]
    ok = (a > 0) & (b > 0)
    eq = int((ok & (a == b)).sum())
    pool = np.unique(v[v > 0])
    return eq, int(np.isin((a + b)[ok], pool).sum())


def cells(pg, lg, r):
    tg = S["targets"]
    pv, lv = pg[0][r], [(g[0][r], g[1]) for g in lg]
    A = np.concatenate([divisors(pv[pg[1]]), divisors(np.concatenate([v[var] for v, var in lv]))])
    cp = combos(pv, pg[1])
    cl = np.concatenate([combos(v, var) for v, var in lv])
    B = np.concatenate([(cp[None, :] == tg[:, None]).sum(1), (cl[None, :] == tg[:, None]).sum(1)])
    ep = equalities(pv, pg[1])
    el = np.array([equalities(v, var) for v, var in lv]).sum(0)
    return A, B, np.array([ep[0], ep[1], el[0], el[1]])


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    if kind == "surahs":
        m, a = np.tile(S["m"], (n, 1)), w11.surah_sets(rng, n, S["d"])
    else:
        m, a = w11.letter_maps(rng, n, kind, S["m"]), np.tile(S["a"], (n, 1))
    pg, lg, _ = m1_wide.build(m, a)
    out = [cells(pg, lg, r) for r in range(n)]
    return tuple(np.stack([o[k] for o in out]) for k in range(3))


def main():
    t0 = time.time()
    w11.banner("module 4: whole numbers, exactly")
    d = w11.load()
    S.update(d=d, val=w11.numbering("east"), m=w11.observed_map(), a=w11.MUQ0.copy())
    S["targets"] = np.array(NAMED + [14, 29, 114, int(d.nverses.sum())])
    m1_wide.S.update(d=d, val=S["val"])
    pg, lg, _ = m1_wide.build(S["m"][None, :], S["a"][None, :])
    real = cells(pg, lg, 0)
    names = ([f"pooled: numbers divisible by {x}" for x in DIV] + [f"local: numbers divisible by {x}" for x in DIV],
             [f"pooled: combinations equal to {x}" for x in S["targets"]] + [f"local: combinations equal to {x}" for x in S["targets"]],
             ["pooled: equal pairs", "pooled: a + b = c", "local: equal pairs", "local: a + b = c"])
    out, figs = {"real": w11.REAL}, []
    for kind, n in WORLDS:
        res = w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 31000, "within": 33000, "surahs": 35000}[kind])])
        for bi, block in enumerate("ABC"):
            null = np.concatenate([x[bi] for x in res])
            p, minp, fw = w11.eng.minp_familywise(real[bi].astype(float), null.astype(float))
            order = np.argsort(p)[:6]
            print(f"\n--- {block} against {len(null)} worlds: {kind} · best cell p = {minp:.4f} · worlds whose own best cell does as well: p = {fw:.3f}")
            for k in order:
                print(f"   {names[bi][k]:<46} real {int(real[bi][k]):>6} · worlds mean {null[:, k].mean():9.2f} · p = {p[k]:.4f}")
            out[f"{block}|{kind}"] = {"familywise_p": fw, "min_p": minp,
                                      "best": [{"cell": names[bi][k], "real": int(real[bi][k]), "world_mean": float(null[:, k].mean()), "p": float(p[k])} for k in order]}
            figs.append((f"{block}|{kind}", fw))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 4: nine figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 9 = {out['module_p']:.3f}")
    w11.save("m4_exact", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
