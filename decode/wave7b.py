#!/usr/bin/env python3
"""
decode/wave7b.py - follow-ups declared after reading wave 7's output (2026-12-11). Seed 42.

  F2 Is a family more than a neighbourhood in the Book? Wave 7 F (and wave 5 K7) took
     distance out with a line fitted on the 29 letter-surahs only, where almost every close
     pair is a family pair. Here the yardstick is every pair of long surahs (the 61) sitting
     1, 2 or 3 places apart in the Book: family pairs against all other such pairs at the same
     distance, likeness in vocabulary and in verse endings, with length and period taken out.
     Chance: which pairs are "family" shuffled inside each distance (20,000). Two registers (x2).
  G2 The word آية through the whole surah: letter-surahs against the other long surahs, all
     and Meccan only (rank test by shuffling). NOT blind: wave 7 G's list showed 8 of the ten
     densest are letter-surahs before this was declared.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

rng = np.random.default_rng(42)
corpus = load_corpus()
MUQ = list(MUQATTAAT_SURAHS)
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
BASE = {"المص": "الم", "المر": "الر", "طس": "طسم"}
FAM = {s: BASE.get(OPENER[s], OPENER[s]) for s in MUQ}
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs])
P61 = [int(i + 1) for i in np.where(length >= length[is_muq].min())[0]]
META = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))["meta"]
AYA = "'aAyap"
N_SIM = 20_000
OUT = {}


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


lemc, endc, nw = defaultdict(Counter), defaultdict(Counter), Counter()
inl = set()
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, _form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    if feat.startswith("STEM"):
        if "POS:INL" in feat:
            inl.add((s, v, w))
            continue
        nw[s] += 1
        for f in feat.split("|"):
            if f.startswith("LEM:"):
                lemc[s][f[4:]] += 1
for s in range(1, 115):
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = [x for x in (normalize_to_rasm(t) for t in a.raw.split()) if x]
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            w = w[1:]
        if w:
            endc[s][w[-1][-2:]] += 1
VL = {s: nw[s] / len(corpus.by_index(s).ayaat) for s in range(1, 115)}
allc = Counter()
for s in range(1, 115):
    allc.update(lemc[s])
STOP = {w for w, _ in allc.most_common(30)}


def hell(cnt, keys):
    M = np.array([[cnt[s][k] for k in keys] for s in P61], float)
    P = np.sqrt(M / M.sum(1, keepdims=True))
    P /= np.linalg.norm(P, axis=1, keepdims=True)
    return P @ P.T


# =============================================================================
head("F2. IS A FAMILY MORE THAN A NEIGHBOURHOOD IN THE BOOK?")
# =============================================================================
S_voc = hell(lemc, sorted({k for s in P61 for k in lemc[s]} - STOP))
S_end = hell(endc, sorted({k for s in P61 for k in endc[s]}))
pos = {s: i for i, s in enumerate(P61)}
vlall = np.array([VL[s] for s in range(1, 115)])
crk = np.argsort(np.argsort(vlall)).astype(float)
pairs = [(a, b) for a in P61 for b in P61 if 1 <= b - a <= 3]
dist = np.array([b - a for a, b in pairs])
fam = np.array([a in OPENER and b in OPENER and FAM[a] == FAM[b] for a, b in pairs])
both = np.array([a in OPENER and b in OPENER for a, b in pairs])
X = np.column_stack([np.ones(len(pairs)), [abs(crk[a - 1] - crk[b - 1]) for a, b in pairs],
                     [abs(np.log(nw[a]) - np.log(nw[b])) for a, b in pairs], dist == 2, dist == 3]).astype(float)
print(f"   pairs of long surahs 1 to 3 places apart: {len(pairs)}; family pairs: {int(fam.sum())} "
      f"(by distance {[int((fam & (dist == d)).sum()) for d in (1, 2, 3)]} of {[int((dist == d).sum()) for d in (1, 2, 3)]}); "
      f"both with letters but different families: {int((both & ~fam).sum())}")
F2 = {}
for nm, S in (("whole vocabulary", S_voc), ("verse endings", S_end)):
    y = np.array([S[pos[a], pos[b]] for a, b in pairs])
    res = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]

    def stat(f):
        return res[f].mean() - res[~f].mean()

    ob = stat(fam)
    nl = np.zeros(N_SIM)
    for i in range(N_SIM):
        f = fam.copy()
        for d in (1, 2, 3):
            m = dist == d
            f[m] = rng.permutation(fam[m])
        nl[i] = stat(f)
    p = float((np.sum(nl >= ob) + 1) / (N_SIM + 1))
    raw = {d: (float(y[fam & (dist == d)].mean()), float(y[~fam & (dist == d)].mean())) for d in (1, 2, 3)}
    print(f"   {nm:<17} raw likeness, family against other pairs: " + "; ".join(f"{d} apart {raw[d][0]:.3f} vs {raw[d][1]:.3f}" for d in (1, 2, 3)))
    print(f"   {'':<17} length and period out: family minus others {ob:+.4f}; p = {p:.5f}"
          f"   (different families, both with letters: {res[both & ~fam].mean():+.4f}; no shared letters at all: {res[~both].mean():+.4f})")
    # added after the first run: the direct contrast, same label against different label, letter-surahs only
    fb, lb = fam[both], res[both]
    ob2 = lb[fb].mean() - lb[~fb].mean()
    nl2 = np.array([(lambda f: lb[f].mean() - lb[~f].mean())(rng.permutation(fb)) for _ in range(N_SIM)])
    p2 = float((np.sum(nl2 >= ob2) + 1) / (N_SIM + 1))
    print(f"   {'':<17} neighbours that both carry letters: same label {lb[fb].mean():+.4f} ({int(fb.sum())} pairs), different label {lb[~fb].mean():+.4f} "
          f"({int((~fb).sum())} pairs); same minus different {ob2:+.4f}; p = {p2:.4f}")
    F2[nm] = {"raw": raw, "diff": float(ob), "p": p, "same_label": float(lb[fb].mean()), "different_label": float(lb[~fb].mean()),
              "same_minus_different": float(ob2), "p_same_vs_different": p2,
              "different_label_pairs": [list(pr) for pr, b_, f_ in zip(pairs, both, fam) if b_ and not f_]}
OUT["F2"] = F2

# =============================================================================
head("G2. THE WORD آية THROUGH THE WHOLE SURAH (not blind)")
# =============================================================================
dens = {s: 1000 * lemc[s][AYA] / nw[s] for s in P61}
G2 = {}
for nm, pool in (("the 61 long surahs", P61), ("Meccan only", [s for s in P61 if META[str(s)]["type"] == "Meccan"])):
    a = [s for s in pool if s in OPENER]
    b = [s for s in pool if s not in OPENER]

    def auc(x, y):
        return float(np.mean([(dens[i] > dens[j]) + 0.5 * (dens[i] == dens[j]) for i in x for j in y]))

    ob = auc(a, b)
    allp = a + b
    nl = np.array([auc(list(pp[:len(a)]), list(pp[len(a):])) for pp in (rng.permutation(allp) for _ in range(N_SIM))])
    p = float((np.sum(nl >= ob) + 1) / (N_SIM + 1))
    pa = 1000 * sum(lemc[s][AYA] for s in a) / sum(nw[s] for s in a)
    pb = 1000 * sum(lemc[s][AYA] for s in b) / sum(nw[s] for s in b)
    print(f"   {nm:<20}: with letters {len(a)}, without {len(b)}; per 1000 words {pa:.2f} against {pb:.2f}; "
          f"a letter-surah is the denser one in {ob:.3f} of pairs; p = {p:.5f}")
    G2[nm] = {"n": [len(a), len(b)], "per1000": [pa, pb], "auc": ob, "p": p}
OUT["G2"] = G2

json.dump(OUT, open(ROOT / "decode/wave7b_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\nsaved decode/wave7b_results.json")
