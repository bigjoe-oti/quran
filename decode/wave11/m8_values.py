#!/usr/bin/env python3
"""
decode/wave11/m8_values.py - module 8: the opener's value against its own surah.

V = the eastern abjad value of a surah's opener. Twelve questions, each summed over the 29 surahs as an excess
over the rate the text itself gives. Words, letters and verse texts are the body text (opening letters and
opening Basmala aside); verses are numbered and counted as the Book numbers them.
  words whose value equals V              (against the share of the Book's words with that value)
  words whose value V divides             (against the share of the Book's words that V divides)
  verses whose value V divides            (against the share of the Book's verses that V divides)
  the surah's total value divisible by V  (against 1 / V)
  its count of verses, of words, of letters divisible by V (three cells, against 1 / V)
  the V-th letter is one of the opener's letters      (against the surah's share of those letters)
  the V-th word begins with one of them               (against the surah's share of such words)
  the V-th word contains one of them                  (against the surah's share of such words)
  verse V ends with one of them                       (against the surah's share of such verses)
  verse V contains all of them                        (against the surah's share of such verses)
Worlds: deal (20,000: the 14 openers dealt again over the 14 groups of surahs) and within (20,000: the 14
letters shuffled among their places). The deal keeps the 14 opener values and moves them to other surahs; the
shuffle keeps the 14 letter values and so changes the opener values. Size matters here: a small V has more
words it divides and more surahs long enough to hold a V-th verse.
Module figure: the smaller of the two family-wise figures x 2.
A known lean, measured by the second review of 16 December 2026 under the Book's own arrangement: when the
openers that head the most surahs carry values far below the rest (letters valued 2 to 7 in the places of
ا ل م ح), the within figure was at or below 0.05 for 24% of 150 stand-in systems. With values of ordinary size
in those places it was 5.3% of 150, and with random letters 5.3% of 150. The real values in those places are
1, 30, 40 and 8, so a small within figure would have to be read against this.

Changed after the audit of 16 December 2026 (the first version was run on the real letters before it):
  - "words / verses whose value V divides" were set against 1 / V, which is not the rate in the text (word
    values are far from even: the true rate ran from 0.3 to 6 times 1 / V). They are now set against the rate
    counted over the whole Book;
  - "verse V" read the body text's V-th verse, which is verse V + 1 of the Book in the 19 surahs whose opener
    is a verse of its own (V + 2 in S.42). It now reads verse V as the Book numbers it;
  - a third kind of world, other letters in the same places, is gone: the real values are small (they add up
    to 693, random letters to about 3,000), and that comparison flagged small-valued systems too often.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import w11  # noqa: E402
from w11 import LI, MUQ0, OP_SLOTS, POS_OPENER  # noqa: E402

NAMES = ["words whose value equals V", "words whose value V divides", "verses whose value V divides", "surah total divisible by V",
         "count of verses divisible by V", "count of words divisible by V", "count of letters divisible by V",
         "the V-th letter is an opener letter", "the V-th word begins with an opener letter", "the V-th word contains an opener letter",
         "verse V ends with an opener letter", "verse V contains all the opener's letters"]
WORLDS = (("deal", 20000), ("within", 20000))
S: dict = {}


def rate(V, key):
    """Share of the Book's words ("w") or verses ("v") whose value V divides, counted once for each V."""
    if (V, key) not in S["rates"]:
        S["rates"][(V, key)] = float((S["all" + key] % V == 0).mean())
    return S["rates"][(V, key)]


def one(m, deal):
    c = np.zeros(12)
    val, hist, tot = S["val"], S["hist"], S["tot"]
    for j, sur in enumerate(S["sur"]):
        lt = m[OP_SLOTS[deal[POS_OPENER[j]]]]
        V = int(val[lt].sum())
        mask = np.uint32(sum(1 << int(x) for x in lt))
        nw, nl = len(sur["wv"]), len(sur["q"])
        c[0] += (sur["wv"] == V).sum() - nw * (hist[V] / tot if V < len(hist) else 0.0)
        c[1] += (sur["wv"] % V == 0).sum() - nw * rate(V, "w")
        c[2] += (sur["vv"] % V == 0).sum() - len(sur["vv"]) * rate(V, "v")
        c[3] += (sur["T"] % V == 0) - 1 / V
        c[4] += (sur["nv"] % V == 0) - 1 / V
        c[5] += (nw % V == 0) - 1 / V
        c[6] += (nl % V == 0) - 1 / V
        is_lt = np.zeros(28, dtype=bool)
        is_lt[lt] = True
        if V <= nl:
            c[7] += is_lt[sur["q"][V - 1]] - is_lt[sur["q"]].mean()
        if V <= nw:
            c[8] += is_lt[sur["winit"][V - 1]] - is_lt[sur["winit"]].mean()
            has = (sur["wm"] & mask) != 0
            c[9] += has[V - 1] - has.mean()
        k = V - sur["off"] - 1                       # verse V of the Book, as a place in the body text
        if 0 <= k < len(sur["vfin"]):
            c[10] += is_lt[sur["vfin"][k]] - is_lt[sur["vfin"]].mean()
            full = (sur["vm"] & mask) == mask
            c[11] += full[k] - full.mean()
    return c


def work(job):
    seed, n, kind = job
    rng = np.random.default_rng(seed)
    if kind == "deal":
        return np.stack([one(S["m"], dl) for dl in w11.deals(rng, n)])
    return np.stack([one(m, S["deal"]) for m in w11.letter_maps(rng, n, "within", S["m"])])


def main():
    t0 = time.time()
    w11.banner("module 8: the opener's value against its own surah")
    d = w11.load()
    val = w11.numbering("east")
    wval = [np.array([sum(int(val[LI[ch]]) for ch in w) for w in d.words[s]], dtype=np.int64) for s in range(114)]
    allw = np.concatenate(wval)
    vval = [np.array([sum(int(val[LI[ch]]) for w in v for ch in w) for v in d.verses[s]], dtype=np.int64) for s in range(114)]
    sur = []
    for s in MUQ0:
        vv = vval[s]
        off = int(d.nverses[s]) - len(d.verses[s])        # verses that held nothing but the opener: 0, 1 or 2
        assert 0 <= off <= 2
        sur.append({"wv": wval[s], "vv": vv, "T": int(vv.sum()), "q": d.seq[s], "wm": d.wm[s], "vm": d.vm[s], "nv": int(d.nverses[s]), "off": off,
                    "winit": np.array([LI[w[0]] for w in d.words[s]]), "vfin": np.array([LI[v[-1][-1]] for v in d.verses[s]])})
    S.update(val=val, sur=sur, hist=np.bincount(allw), tot=len(allw), allw=allw, allv=np.concatenate(vval), rates={},
             m=w11.observed_map(), deal=w11.observed_deal())
    print("verses that hold nothing but the opener, by surah:", {int(s) + 1: x["off"] for s, x in zip(MUQ0, sur) if x["off"]})
    real = one(S["m"], S["deal"])
    out, figs = {"real": w11.REAL}, []
    for kind, n in WORLDS:
        null = np.concatenate(w11.pmap(work, [(sd, k, kind) for sd, k in w11.jobs(n, seed={"deal": 71000, "within": 75000}[kind])]))
        print(f"\n--- against {len(null)} worlds: {kind} (cells: excess over the chance rate, summed over the 29 surahs)")
        out[kind] = w11.familywise(NAMES, real, null)
        figs.append((kind, out[kind]["familywise_p"]))
    out["module_p"] = min(1.0, min(p for _, p in figs) * len(figs))
    print(f"\nMODULE 8: two figures {[(k, round(p, 3)) for k, p in figs]} · smallest x 2 = {out['module_p']:.3f}")
    w11.save("m8_values", out)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
