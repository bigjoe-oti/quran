#!/usr/bin/env python3
"""
decode/wave11/m10_joined.py - module 10: numbers written side by side. Its grid was written before its real run.

A move common in number claims: write one number after another and read the digits as one number (29 and 14
give 2914 and 1429). Numbers: module 1's pooled group and its local groups; every ordered pair inside a group
with at least one number that depends on the letters (pairs with a zero aside).
A  The joined number against the 34 constants and their reciprocals, the decimal point free. Cells, pooled and
   local (10): share of joined numbers that align within 0.1%, 0.01%, 0.001%; constants reached within 0.001%;
   tightest.
B  The joined number divisible by a prime: for each of the 25 primes below 100, the share of joined numbers it
   divides. Cells, pooled and local (50).
Worlds: letters (20,000), within (10,000), surahs (10,000). Six figures; module figure: the smallest x 6.

What the audit of 16 December 2026 found, said here:
  - this module is not independent of module 1. A joined number a|b keeps the leading digits of a, so it lands
    on a constant mostly when a alone does: three joined numbers in four lie within 0.1% of their first part.
    The pooled 0.001% cell of the real letters is one number counted many times: 49 of its 62 joined numbers
    begin with 5446, the letters of المص counted in S.7. Block A is a second look at module 1's single numbers;
  - in block B, divisibility by 2 and by 5 is settled by the second number alone, and by 3 by a + b;
  - the worlds were 2,000, 1,000 and 1,000, too few for block B to reach 0.05 after the correction for six
    figures. They were raised tenfold; nothing else changed.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import m1_wide  # noqa: E402
import w11  # noqa: E402

PRIMES = np.array([p for p in range(2, 100) if all(p % k for k in range(2, int(p ** 0.5) + 1))])
POW = 10 ** np.arange(0, 13, dtype=np.int64)
WORLDS = (("letters", 20000), ("within", 10000), ("surahs", 10000))
S: dict = {}


def joined(v, var):
    i, j = w11.pairs(var)
    a, b = v[i], v[j]
    ok = (a > 0) & (b > 0)
    a, b = a[ok], b[ok]
    return np.concatenate([a * POW[np.searchsorted(POW, b, "right")] + b, b * POW[np.searchsorted(POW, a, "right")] + a])


def cells(pg, lg, r):
    A, B = [], []
    for x in (joined(pg[0][r], pg[1]), np.concatenate([joined(g[0][r], g[1]) for g in lg])):
        h, e, n = S["t"].score(np.log10(x.astype(float)) % 1)
        n = max(n, 1)
        A += [h[0] / n, h[1] / n, h[2] / n, float((e <= 1e-5).sum()), -float(e.min())]
        B += list((x[None, :] % PRIMES[:, None] == 0).sum(1) / n)
    return np.array(A), np.array(B)


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    if kind == "surahs":
        m, a = np.tile(S["m"], (n, 1)), w11.surah_sets(rng, n, S["d"])
    else:
        m, a = w11.letter_maps(rng, n, kind, S["m"]), np.tile(S["a"], (n, 1))
    pg, lg, _ = m1_wide.build(m, a)
    res = [cells(pg, lg, r) for r in range(n)]
    return np.stack([x[0] for x in res]), np.stack([x[1] for x in res])


def main():
    t0 = time.time()
    w11.banner("module 10: numbers written side by side")
    d = w11.load()
    S.update(d=d, val=w11.numbering("east"), t=w11.Targets(w11.CONSTANTS), m=w11.observed_map(), a=w11.MUQ0.copy())
    m1_wide.S.update(d=d, val=S["val"])
    pg, lg, _ = m1_wide.build(S["m"][None, :], S["a"][None, :])
    real = cells(pg, lg, 0)
    npool, nloc = len(joined(pg[0][0], pg[1])), sum(len(joined(g[0][0], g[1])) for g in lg)
    print(f"joined numbers: pooled {npool:,} · local {nloc:,}")
    an = [f"{tab}: {what}" for tab in ("pooled", "local") for what in ("share aligned within 0.1%", "share aligned within 0.01%", "share aligned within 0.001%",
                                                                      "constants reached within 0.001%", "tightest (minus the error)")]
    bn = [f"{tab}: share divisible by {p}" for tab in ("pooled", "local") for p in PRIMES]
    out, figs = {"real": w11.REAL, "joined_pooled": npool, "joined_local": nloc}, []
    for kind, n in WORLDS:
        res = w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 91000, "within": 93000, "surahs": 95000}[kind])])
        for bi, (block, names) in enumerate((("A", an), ("B", bn))):
            null = np.concatenate([x[bi] for x in res])
            p, minp, fw = w11.eng.minp_familywise(real[bi], null)
            print(f"\n--- {block} against {len(null)} worlds: {kind} · best cell p = {minp:.4f} · worlds whose own best cell does as well: p = {fw:.3f}")
            order = np.argsort(p)[:5]
            for k in order:
                print(f"   {names[k]:<44} real {real[bi][k]:10.5g} · worlds mean {null[:, k].mean():10.5g} · p = {p[k]:.4f}")
            out[f"{block}|{kind}"] = {"familywise_p": fw, "min_p": minp,
                                      "best": [{"cell": names[k], "real": float(real[bi][k]), "world_mean": float(null[:, k].mean()), "p": float(p[k])} for k in order]}
            figs.append((f"{block}|{kind}", fw))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 10: six figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 6 = {out['module_p']:.3f}")
    w11.save("m10_joined", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
