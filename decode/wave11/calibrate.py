#!/usr/bin/env python3
"""
decode/wave11/calibrate.py - does a module give honest figures when there is nothing to find?

It puts stand-in systems in the place of the observed one and runs the module on each, with fewer worlds
than a full run (the fourth argument divides them; 1 keeps them all). A stand-in is 14 letters drawn at random
and a deal of the openers: a random one, or the Book's own arrangement. Nothing was designed into a stand-in,
so a module that is sound gives figures spread evenly between 0 and 1: about one stand-in in twenty at or
below 0.05. A pile of small figures means the module flags systems that have nothing in them. The real 14
letters are never used here; the text, the 29 surahs and the openers' places are the real ones.

Kinds of stand-in:
  random   any 14 of the 28 letters
  common   14 letters that together make up at least 70% of the Book's letters (the real 14 make up 75%)
  low      14 letters whose values add up to 1,000 or less (the real values add up to 693)
Deal:
  random   the openers dealt at random over the groups of surahs
  book     each opener on its own surahs, as in the Book

What this can and cannot show. A table whose worlds are drawn the same way as the stand-ins gives even figures
by construction, so it only checks the plumbing: that holds for every "within" and "deal" table under a random
deal, and for a "letters" table under the random kind. A lean shows only where the stand-ins are not such
draws: the common and low kinds against a "letters" table, and the book deal against a "deal" table. A table
that does not depend on the letters (module 6's length table) gives the same figure for every stand-in under
the book deal: that figure is the real one (exactly so when the worlds are not divided). Dividing the worlds
keeps the figures honest but coarser, and it raises the smallest figure a module can return, so a count at or
below 0.05 means nothing where the smallest possible figure is above it. The stand-ins share the same random
draws for their worlds, so the counts are slightly correlated.

Run:  python3 decode/wave11/calibrate.py m6_rules [how many, default 40] [random | common | low] [worlds divided by, default 10] [random | book]
"""
import contextlib
import importlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402


def stand_in(rng, kind, share, val):
    while True:
        m = rng.permutation(28)[:14]
        if kind == "random" or (kind == "common" and share[m].sum() >= 0.70) or (kind == "low" and val[m].sum() <= 1000):
            return m


def main():
    name = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    kind = sys.argv[3] if len(sys.argv) > 3 else "random"
    div = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    book = len(sys.argv) > 5 and sys.argv[5] == "book"
    mod = importlib.import_module(name)
    d = w11.load()
    share, val = d.cnt.sum(0) / d.cnt.sum(), w11.numbering("east")
    mod.WORLDS = tuple((k, max(500, b // div)) for k, b in mod.WORLDS)
    w11.load = lambda: d
    rng = np.random.default_rng(20261216 + {"random": 0, "common": 1, "low": 2}[kind])
    got = {}
    w11.save = lambda _, obj: got.update(obj)
    rows = []
    for _ in range(n):
        m, deal = stand_in(rng, kind, share, val), rng.permutation(14)
        if book:
            deal = np.arange(14)
        w11.observed_map, w11.observed_deal = (lambda m=m: m.copy()), (lambda deal=deal: deal.copy())
        got.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            mod.main()
        figs = {k: v["familywise_p"] for k, v in got.items() if isinstance(v, dict) and "familywise_p" in v}
        rows.append(list(figs.values()) + [got["module_p"]])
    rows, cols = np.array(rows), list(figs) + ["module"]
    print(f"{name}: {n} stand-ins ({kind} letters, {'book' if book else 'random'} deal), worlds {dict(mod.WORLDS)}")
    for k, c in enumerate(cols):
        x = np.sort(rows[:, k])
        print(f"   {c:<28} at or below 0.05: {int((x <= 0.05).sum()):>2} of {n} · at or below 0.10: {int((x <= 0.10).sum()):>2} · median {np.median(x):.3f} · smallest {x[0]:.4f}")


if __name__ == "__main__":
    main()
