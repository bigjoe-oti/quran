#!/usr/bin/env python3
"""
decode/wave11/m3_numberings.py - module 3: other ways of giving the letters numbers. Its grid was written before its real run.

Seven numberings of the 28 letters:
  east             the eastern abjad values (1 to 1000), as in wave 10
  magh             the western (Maghribi) abjad values
  abjad order      the place of the letter in the abjad order, 1 to 28
  alphabet order   the place of the letter in today's alphabet, 1 to 28
  small            the eastern value reduced to one digit (1 to 9)
  rank in the Book the letter's rank by how often the Book uses it (1 = most used); from the text alone
  count in the Book the number of times the Book uses the letter; from the text alone
Numbers under each: the sum of the 14 letter numbers, the 14 opener numbers and their sum, that sum over the
29 surahs, the digit sums of the letter numbers and of the opener numbers, the digits needed to write the
letter numbers; with the Book's fixed figures (14, 29, the letters written in the openers, 114, the sum of the
29 surah numbers, verses, letters and words in the 29 and in the Book) as partners.
Search: the four levels of wave 10 against the 34 constants. Worlds: letters (4,000) and within (2,000).
Figures: the whole-table p for each numbering and kind of world (14). Module figure: the smallest x 14.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import MUQ, OPENER, OPENERS, OP_SLOTS, SLOT_SURAHS  # noqa: E402

KINDS = ("east", "magh", "abjad order", "alphabet order", "small", "rank in the Book", "count in the Book")
WORLDS = (("letters", 4000), ("within", 2000))
S: dict = {}
NSUR = np.array([len(x) for x in SLOT_SURAHS])


def group(val, m):
    v = val[m]
    tok = np.stack([v[:, sl].sum(1) for sl in OP_SLOTS], 1)
    cols = [v.sum(1), tok.sum(1), (tok * NSUR).sum(1), w11.digsum(v).sum(1), (np.floor(np.log10(v)).astype(np.int64) + 1).sum(1), w11.digsum(tok).sum(1)] + list(tok.T)
    return np.concatenate([np.stack(cols, 1), np.tile(S["fixed"], (len(m), 1))], 1).astype(np.int64)


LABELS = ["sum of the 14 letter numbers", "sum of the 14 opener numbers", "sum of the opener numbers over the 29 surahs", "digit sum of the 14 letter numbers",
          "digits needed to write the 14 letter numbers", "digit sum of the 14 opener numbers"] + [f"number of {o}" for o in OPENERS]
FIXED = ["14, the letters", "29, the surahs", "the letters written in the openers", "114, the surahs of the Book", "sum of the 29 surah numbers", "verses in the 29 surahs",
         "verses in the Book", "letters in the 29 surahs", "letters in the Book", "words in the 29 surahs", "words in the Book"]
VAR = np.arange(31) < 20


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    m = w11.letter_maps(rng, n, kind, S["m"])
    nc = len(S["t"].names)
    hits, err, nv = np.zeros((n, len(KINDS), 4, 3), dtype=np.int64), np.zeros((n, len(KINDS), 4, nc)), np.zeros((n, len(KINDS), 4), dtype=np.int64)
    for q, name in enumerate(KINDS):
        g = group(S["vals"][name], m)
        for r in range(n):
            for lv, (h, e, k) in enumerate(w11.level_scores([(g[r], VAR)], S["t"])):
                hits[r, q, lv], err[r, q, lv], nv[r, q, lv] = h, e, k
    return hits, err, nv


def main():
    t0 = time.time()
    w11.banner("module 3: other numberings of the letters")
    d = w11.load()
    a = w11.MUQ0
    fixed = np.array([14, 29, sum(len(OPENER[s]) for s in MUQ), 114, int((a + 1).sum()), int(d.nverses[a].sum()), int(d.nverses.sum()), int(d.nlet[a].sum()),
                      int(d.nlet.sum()), int(d.nwords[a].sum()), int(d.nwords.sum())])
    S.update(d=d, t=w11.Targets(w11.CONSTANTS), m=w11.observed_map(), fixed=fixed, vals={k: w11.numbering(k, d) for k in KINDS})
    real = {k: w11.level_scores([(group(S["vals"][k], S["m"][None, :])[0], VAR)], S["t"]) for k in KINDS}
    out, figs = {"real": w11.REAL}, []
    for kind, n in WORLDS:
        res = w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"letters": 21000, "within": 23000}[kind])])
        dh, de, dn = (np.concatenate([x[k] for x in res]) for k in range(3))
        for q, name in enumerate(KINDS):
            g = group(S["vals"][name], S["m"][None, :])[0]
            print(f"\n--- numbering: {name} · worlds: {len(dh)} {kind} · the 14 letters: {S['vals'][name][S['m']].tolist()}")
            tab = w11.constants_table(S["t"], real[name], dh[:, q], de[:, q], dn[:, q], w11.count_exprs([(g, VAR)]))
            out[f"{name}|{kind}"] = tab
            figs.append((f"{name}|{kind}", tab["whole_table_p"]))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 3: {len(figs)} figures {[(k, round(p, 3)) for k, p in figs]} · smallest x {len(figs)} = {out['module_p']:.3f}")
    for name in KINDS:
        g = group(S["vals"][name], S["m"][None, :])[0]
        out[f"top|{name}"] = w11.top_exprs([(g, VAR)], [LABELS + FIXED], S["t"], 3)
        for h in out[f"top|{name}"]:
            print(f"   {name}: {h['error_percent']:.6f}% off · {h['expression']} = {h['value']:.6g} ≈ {h['constant']}")
    w11.save("m3_numberings", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
