#!/usr/bin/env python3
"""
decode/site_facts.py (2026-12-11): the numbers the public site will quote that are not already in
a wave results file or in the audit JSONs, recomputed from the text. Quran-only, seed 42.
Nothing here is a new test: each item re-measures a claim the first edition of the site made.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.covariance import LedoitWolf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_LETTERS, MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

rng = np.random.default_rng(42)
corpus = load_corpus()
MUQ = list(MUQATTAAT_SURAHS)
L14 = list(MUQATTAAT_LETTERS)
OUT = {}


def letters_of(s):
    """Letters of the numbered verses only (the unnumbered opening basmala left out)."""
    c = Counter()
    for a in corpus.by_index(s).ayaat:
        for w in a.raw.split():
            c.update(ch for ch in normalize_to_rasm(w) if ch in BASE_28)
    return c


# The site's own convention (rasm_checksum.py, the audit): the opening basmala of each surah is counted.
# BASMALA=0 on the command line gives the other convention, for the "either way" statements.
WITH_BASMALA = (sys.argv[1:] or ["1"])[0] != "0"
if WITH_BASMALA:
    CNT = {s: Counter(ch for ch in corpus.by_index(s).rasm if ch in BASE_28) for s in range(1, 115)}
else:
    CNT = {s: letters_of(s) for s in range(1, 115)}
print("convention: opening basmala", "counted" if WITH_BASMALA else "not counted")
TOT = {s: sum(CNT[s].values()) for s in range(1, 115)}
ALL = Counter()
for s in CNT:
    ALL.update(CNT[s])
N = sum(ALL.values())
ranked = ALL.most_common()
OUT["corpus"] = {"letters": N, "verses": sum(len(corpus.by_index(s).ayaat) for s in range(1, 115)),
                 "share_14": sum(ALL[x] for x in L14) / N, "count_14": sum(ALL[x] for x in L14),
                 "count_14_in_29": sum(CNT[s][x] for s in MUQ for x in L14),
                 "top3": ranked[:3], "bottom3": ranked[-3:], "alif_all": ALL["ا"], "alif_in_29": sum(CNT[s]["ا"] for s in MUQ)}
print("corpus:", OUT["corpus"])

long_min = min(TOT[s] for s in MUQ)
P61 = [s for s in range(1, 115) if TOT[s] >= long_min]
print("long surahs:", len(P61))


def letter_in(letter, s):
    rate = {t: 1000 * CNT[t][letter] / TOT[t] for t in range(1, 115)}
    vals = np.array(list(rate.values()))
    order = sorted(rate, key=lambda t: -rate[t])
    order61 = [t for t in order if t in P61]
    return {"count": CNT[s][letter], "per1000": rate[s], "mean_per1000": float(vals.mean()), "z": float((rate[s] - vals.mean()) / vals.std()),
            "rank_114": order.index(s) + 1, "rank_61": order61.index(s) + 1, "top3_114": order[:3], "top3_61": order61[:3]}


OUT["qaf_s50"] = letter_in("ق", 50)
OUT["nun_s68"] = letter_in("ن", 68)
OUT["sad_s38"] = letter_in("ص", 38)
print("qaf S.50:", OUT["qaf_s50"])
print("nun S.68:", OUT["nun_s68"])
print("sad S.38:", OUT["sad_s38"])

al = [CNT[s]["ا"] / CNT[s]["ل"] for s in (2, 3, 7, 13, 29, 30, 31, 32)]
mh = [CNT[s]["م"] / CNT[s]["ح"] for s in range(40, 47)]
OUT["alif_lam"] = {"ratios": al, "mean": float(np.mean(al)), "cv_pct": float(100 * np.std(al) / np.mean(al))}
OUT["mim_ha"] = {"ratios": mh, "mean": float(np.mean(mh)), "cv_pct": float(100 * np.std(mh) / np.mean(mh))}
print("alif/lam:", OUT["alif_lam"])
print("mim/ha:", OUT["mim_ha"])

# PCA on the 29 x 14 matrix of relative frequencies, both ways
X = np.array([[CNT[s][x] / TOT[s] for x in L14] for s in MUQ])
for nm, M in (("standardised", (X - X.mean(0)) / X.std(0)), ("not standardised", X - X.mean(0))):
    ev = np.linalg.svd(M, compute_uv=False) ** 2
    cum = np.cumsum(ev / ev.sum())
    OUT[f"pca_29x14 {nm}"] = {"first4": float(cum[3]), "need_for_90": int(np.searchsorted(cum, 0.90) + 1)}
    print(f"PCA 29x14 {nm}: first four components {cum[3]:.3f}; components needed for 90%: {int(np.searchsorted(cum, 0.90) + 1)}")

lw = LedoitWolf().fit(X)
d = np.sqrt(np.einsum("ij,jk,ik->i", X - lw.location_, lw.precision_, X - lw.location_))
order = np.argsort(-d)
OUT["mahalanobis_top5"] = [{"surah": MUQ[i], "distance": float(d[i]), "letters": TOT[MUQ[i]]} for i in order[:5]]
OUT["shortest5_of_29"] = sorted(MUQ, key=lambda s: TOT[s])[:5]
print("most isolated of the 29 (letter make-up):", OUT["mahalanobis_top5"], "| the five shortest:", OUT["shortest5_of_29"])

# runs
is_m = np.zeros(114, bool)
is_m[[s - 1 for s in MUQ]] = True


def longest_run(mask):
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


sims = 400_000
hit = 0
for _ in range(sims):
    m = np.zeros(114, bool)
    m[rng.choice(114, 29, replace=False)] = True
    hit += longest_run(m) >= 7
OUT["runs"] = {"p_run7_29_of_114": hit / sims, "p_seven_hm_adjacent_among_29": 23 / math.comb(29, 7),
               "one_in": math.comb(29, 7) / 23}
print("runs:", OUT["runs"])

# entropy
def H(s):
    p = np.array([CNT[s][x] for x in BASE_28], float)
    p = p[p > 0] / p.sum()
    return float(-(p * np.log2(p)).sum())


ent = {s: H(s) for s in range(1, 115)}


def perm_diff(vals_a, vals_b, n=20_000):
    ob = np.mean(vals_a) - np.mean(vals_b)
    allv = np.array(list(vals_a) + list(vals_b))
    k = len(vals_a)
    nl = np.array([(lambda x: x[:k].mean() - x[k:].mean())(rng.permutation(allv)) for _ in range(n)])
    return float(ob), float((np.sum(nl >= ob) + 1) / (n + 1))


a = [ent[s] for s in MUQ]
b = [ent[s] for s in range(1, 115) if s not in MUQ]
b61 = [ent[s] for s in P61 if s not in MUQ]
OUT["entropy"] = {"mean_29": float(np.mean(a)), "mean_85": float(np.mean(b)), "mean_32_long": float(np.mean(b61)),
                  "all_114": perm_diff(a, b), "long_only": perm_diff(a, b61)}
print("entropy:", OUT["entropy"])

# PCA centroid distance, all 114 and the 61 long only
def centroid(surahs, n=10_000):
    M = np.array([[CNT[s][x] / TOT[s] for x in L14] for s in surahs])
    M = (M - M.mean(0)) / M.std(0)
    u, sv, vt = np.linalg.svd(M, full_matrices=False)
    Z = u[:, :3] * sv[:3]
    g = np.array([s in MUQ for s in surahs])
    ob = np.linalg.norm(Z[g].mean(0) - Z[~g].mean(0))
    nl = np.array([(lambda m: np.linalg.norm(Z[m].mean(0) - Z[~m].mean(0)))(rng.permutation(g)) for _ in range(n)])
    return {"distance": float(ob), "p": float((np.sum(nl >= ob) + 1) / (n + 1)), "n": [int(g.sum()), int((~g).sum())]}


OUT["pca_centroid_114"] = centroid(list(range(1, 115)))
OUT["pca_centroid_61"] = centroid(P61)
print("PCA centroid, all 114:", OUT["pca_centroid_114"])
print("PCA centroid, 61 long:", OUT["pca_centroid_61"])

OUT["convention"] = "basmala counted" if WITH_BASMALA else "basmala not counted"
json.dump(OUT, open(ROOT / ("decode/site_facts.json" if WITH_BASMALA else "decode/site_facts_nobasmala.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("saved decode/site_facts.json")
