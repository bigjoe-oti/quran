"""Second batch of checks on figures the AI reviewers computed and I may quote. Seed 42. Reads the project's own data."""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.covariance import LedoitWolf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_LETTERS, MUQATTAAT_SURAHS, load_corpus  # noqa: E402

rng = np.random.default_rng(42)
corpus = load_corpus()
MUQ = list(MUQATTAAT_SURAHS)
L14 = list(MUQATTAAT_LETTERS)
CNT = {s: Counter(ch for ch in corpus.by_index(s).rasm if ch in BASE_28) for s in range(1, 115)}
TOT = {s: sum(CNT[s].values()) for s in range(1, 115)}
long_min = min(TOT[s] for s in MUQ)
P61 = [s for s in range(1, 115) if TOT[s] >= long_min]
META = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))["meta"]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


print("(a) first word, among the 61 long: surahs 9, 24, 39 long?", [s in P61 for s in (9, 24, 39)], "| 83, 104 long?", [s in P61 for s in (83, 104)])
print("    pointing 10 of 29 vs 0 of 32: p = %.2e | pointing or bare noun 19 of 29 vs 3 of 32: p = %.2e"
      % (hyper_tail(61, 10, 29, 10), hyper_tail(61, 22, 29, 19)))

# (c) articulation groups: how many 14-letter subsets fully cover at least as many groups
def cover_dist(groups):
    # dp[letters chosen][groups fully covered] = number of ways
    dp = defaultdict(int)
    dp[(0, 0)] = 1
    for g in groups:
        nd = defaultdict(int)
        for (k, c), w in dp.items():
            for j in range(g + 1):
                nd[(k + j, c + (j == g))] += w * math.comb(g, j)
        dp = nd
    return {c: w for (k, c), w in dp.items() if k == 14}


G16 = [1, 1, 2, 2, 1, 1, 3, 1, 1, 1, 1, 3, 3, 3, 1, 3]
assert sum(G16) == 28
d16 = cover_dist(G16)
tot = sum(d16.values())
assert tot == math.comb(28, 14)
print("(c) 16 groups: the 14 cover 8 | higher %d, tied %d, at least as high %.4f%%" % (
    sum(w for c, w in d16.items() if c > 8), d16[8], 100 * sum(w for c, w in d16.items() if c >= 8) / tot))
G15 = [2, 2, 2, 1, 1, 3, 1, 1, 1, 1, 3, 3, 3, 1, 3]     # Alif joined to the deep-throat group with Ha
assert sum(G15) == 28
d15 = cover_dist(G15)
print("    15 groups (Alif with Ha): the 14 cover 7 | higher %d, tied %d, at least as high %.4f%%" % (
    sum(w for c, w in d15.items() if c > 7), d15[7], 100 * sum(w for c, w in d15.items() if c >= 7) / tot))

# (d) PCA of the 29 x 14 table, both ways: shares and the three leading letters of each component
X = np.array([[CNT[s][x] / TOT[s] for x in L14] for s in MUQ])
for nm, M in (("standardised", (X - X.mean(0)) / X.std(0)), ("not standardised", X - X.mean(0))):
    u, sv, vt = np.linalg.svd(M, full_matrices=False)
    ev = sv ** 2 / (sv ** 2).sum()
    lead = [[L14[i] for i in np.argsort(-np.abs(vt[k]))[:3]] for k in range(4)]
    print(f"(d) {nm}: first four {100 * ev[:4].sum():.1f}% | needed for 90%: {int(np.searchsorted(np.cumsum(ev), 0.9) + 1)} | shares {[round(float(100 * v), 1) for v in ev[:4]]} | leaders {lead}")

# (e) card 34: the centres as the chart draws them (fit on all 114), compared inside the 61 long surahs
M114 = np.array([[CNT[s][x] / TOT[s] for x in L14] for s in range(1, 115)])
M114 = (M114 - M114.mean(0)) / M114.std(0)
u, sv, _ = np.linalg.svd(M114, full_matrices=False)
for comps in (2, 3):
    Z = u[:, :comps] * sv[:comps]
    g = np.array([s in MUQ for s in range(1, 115)])
    allp = np.linalg.norm(Z[g].mean(0) - Z[~g].mean(0))
    Z61 = Z[[s - 1 for s in P61]]
    g61 = np.array([s in MUQ for s in P61])
    ob = np.linalg.norm(Z61[g61].mean(0) - Z61[~g61].mean(0))
    nl = np.array([(lambda m: np.linalg.norm(Z61[m].mean(0) - Z61[~m].mean(0)))(rng.permutation(g61)) for _ in range(20_000)])
    print(f"(e) {comps} components, fit on 114: all 114 distance {allp:.3f} | inside the 61 long: {ob:.3f}, p = {(np.sum(nl >= ob) + 1) / 20_001:.4f}")

# (h) card 18: most isolated letter mix, with length taken out three ways
d = (lambda m: np.sqrt(np.einsum("ij,jk,ik->i", X - m.location_, m.precision_, X - m.location_)))(LedoitWolf().fit(X))
n = np.array([TOT[s] for s in MUQ], float)
for nm, xx, yy in (("log distance on log length", np.log(n), np.log(d)), ("distance on log length", np.log(n), d),
                   ("distance on length", n, d), ("distance on 1/sqrt(length)", 1 / np.sqrt(n), d)):
    sl, ic = np.polyfit(xx, yy, 1)
    res = yy - (sl * xx + ic)
    rr = [MUQ[i] for i in np.argsort(-res)]
    print(f"(h) {nm:<28} ranks of 38, 50, 68: {[rr.index(s) + 1 for s in (38, 50, 68)]} | top five {rr[:5]}")
lr = sorted(MUQ, key=lambda s: TOT[s])
print("    length ranks (1 = shortest) of 38, 50, 68:", [lr.index(s) + 1 for s in (38, 50, 68)], "| raw top five", [MUQ[i] for i in np.argsort(-d)[:5]])
