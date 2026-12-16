#!/usr/bin/env python3
"""
decode/wave11/m7_skips.py - module 7: the opener spelled at equal skips inside its own surah. Its grid was written before its real run.

In each of the 26 surahs whose opener has two letters or more, on the body text (opening letters removed,
letters run together): how many times the opener's letters appear in order at a fixed skip d (d = 1 is side by
side), for every skip from 1 to 20, read forward and read backward.
So that common letters do not win by being common, each count is set against the count the surah's own letter
frequencies would give by chance (places x product of the letters' shares), and the 26 surahs are added up:
observed total / expected total.
Cells (42): one per skip and direction, and the two totals over skips 2 to 20.
Worlds: letters (2,000) and within (1,000). Module figure: the smaller of the two family-wise figures x 2.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import MUQ0, POS_SLOTS  # noqa: E402

SKIPS = np.arange(1, 21)
WORLDS = (("letters", 2000), ("within", 1000))
S: dict = {}
JS = [j for j in range(29) if len(POS_SLOTS[j]) > 1]


def one(m):
    obs, exp = np.zeros((2, len(SKIPS))), np.zeros((2, len(SKIPS)))
    for j in JS:
        q, share = S["seq"][j], S["share"][j]
        lt = m[POS_SLOTS[j]]
        n, L = len(q), len(lt)
        pr = float(np.prod(share[lt]))
        eqs = [q == c for c in lt]
        for di, d in enumerate(SKIPS):
            span = n - (L - 1) * d
            if span <= 0:
                continue
            f = eqs[0][:span].copy()
            b = eqs[L - 1][:span].copy()
            for k in range(1, L):
                f &= eqs[k][k * d:k * d + span]
                b &= eqs[L - 1 - k][k * d:k * d + span]
            obs[0, di] += f.sum()
            obs[1, di] += b.sum()
            exp[:, di] += span * pr
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.where(exp > 0, obs / exp, 0.0)
        tot = np.where(exp[:, 1:].sum(1) > 0, obs[:, 1:].sum(1) / exp[:, 1:].sum(1), 0.0)
    return np.concatenate([r.ravel(), tot]), obs


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    return np.stack([one(m)[0] for m in w11.letter_maps(rng, n, kind, S["m"])])


def main():
    t0 = time.time()
    w11.banner("module 7: the opener at equal skips inside its own surah")
    d = w11.load()
    seq = [d.seq[s] for s in MUQ0]
    S.update(seq=seq, share=[np.bincount(q, minlength=28) / len(q) for q in seq], m=w11.observed_map())
    real, obs = one(S["m"])
    names = [f"{way}, skip {k}" for way in ("forward", "backward") for k in SKIPS] + ["forward, skips 2 to 20 together", "backward, skips 2 to 20 together"]
    print("times found, all 26 surahs together: forward", obs[0].astype(int).tolist(), "· backward", obs[1].astype(int).tolist())
    out, figs = {"real": w11.REAL, "found_forward": obs[0].tolist(), "found_backward": obs[1].tolist()}, []
    for kind, n in WORLDS:
        null = np.concatenate(w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 61000, "within": 63000}[kind])]))
        print(f"\n--- against {len(null)} worlds: {kind} (cells: found / expected by letter frequency)")
        out[kind] = w11.familywise(names, real, null)
        figs.append((kind, out[kind]["familywise_p"]))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 7: two figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 2 = {out['module_p']:.3f}")
    w11.save("m7_skips", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
