#!/usr/bin/env python3
"""
decode/wave11/m9_across.py - module 9: exact relations between a letter's counts in different surahs. Its grid was written
before its real run.

For each of the 12 letters that stand in the openers of two surahs or more (ك and ن stand in one), its counts in those surahs, in two
views: the project's count (unnumbered Basmala and opening letters included) and the body text alone.
Cells (8, four per view), added over the letters:
  equal pairs        two surahs with exactly the same count
  simple proportion  two surahs whose counts stand exactly as p to q, 1 <= p < q <= 9
  sums               pairs of surahs whose two counts add up to the letter's count in a third
  common divisor     the largest number that divides every one of a letter's counts, the largest over letters
                     (letters with a zero count aside). For a letter on two surahs with equal counts this is
                     the count itself, so this cell mostly repeats the equal pairs.
Worlds: letters (3,000) and within (1,500). Module figure: the smaller of the two family-wise figures x 2.
"""
import sys
import time
from math import gcd
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import M14, MUQ, MUQ0, POS_SLOTS  # noqa: E402

LS = {k: [j for j in range(29) if k in POS_SLOTS[j]] for k in range(14)}
LS = {k: js for k, js in LS.items() if len(js) > 1}
RATIOS = [(p, q) for q in range(2, 10) for p in range(1, q) if gcd(p, q) == 1]
NAMES = [f"{what} ({view})" for what in ("equal pairs", "simple proportions", "sums a + b = c", "largest common divisor") for view in ("count", "body")]
WORLDS = (("letters", 3000), ("within", 1500))
S: dict = {}


def one(m, show=False):
    out = np.zeros(8)
    for view, tab in enumerate(S["tabs"]):
        g = 0
        for k, js in LS.items():
            c = tab[MUQ0[js], m[k]]
            full = bool((c > 0).all())
            c = c[c > 0]
            if len(c) < 2:
                continue
            i, j = np.triu_indices(len(c), 1)
            a, b = np.minimum(c[i], c[j]), np.maximum(c[i], c[j])
            eq = a == b
            sr = np.zeros(len(a), dtype=bool)
            for p, q in RATIOS:
                sr |= a * q == b * p
            sm = np.isin(c[i] + c[j], c)
            out[view] += eq.sum()
            out[2 + view] += sr.sum()
            out[4 + view] += sm.sum()
            if full:
                g = max(g, int(np.gcd.reduce(c)))
            if show:
                surs = [MUQ[x] for x in js]
                for x in np.flatnonzero(eq | sr):
                    print(f"   {'count' if view == 0 else 'body'} · {M14[k]}: S.{surs[i[x]]} has {c[i[x]]}, S.{surs[j[x]]} has {c[j[x]]}" if full else
                          f"   {'count' if view == 0 else 'body'} · {M14[k]}: {c[i[x]]} and {c[j[x]]}")
        out[6 + view] = g
    return out


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    return np.stack([one(m) for m in w11.letter_maps(rng, n, kind, S["m"])])


def main():
    t0 = time.time()
    w11.banner("module 9: exact relations between a letter's counts in different surahs")
    d = w11.load()
    S.update(tabs=[d.cnt, np.stack([np.bincount(q, minlength=28) for q in d.seq]).astype(np.int64)], m=w11.observed_map())
    print("equal pairs and simple proportions of the observed system" + ("" if w11.REAL else " (stand-in letters under the real letters' names)") + ":")
    real = one(S["m"], show=True)
    out, figs = {"real": w11.REAL}, []
    for kind, n in WORLDS:
        null = np.concatenate(w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 81000, "within": 83000}[kind])]))
        print(f"\n--- against {len(null)} worlds: {kind}")
        out[kind] = w11.familywise(NAMES, real, null)
        figs.append((kind, out[kind]["familywise_p"]))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 9: two figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 2 = {out['module_p']:.3f}")
    w11.save("m9_across", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
