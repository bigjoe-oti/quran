#!/usr/bin/env python3
"""decode/wave2b.py - attempts to knock down the wave-2 result on 19 (2026-12-09), seed 42.
 K1 if 19 had NOT been named in advance: how often does ANY divisor from 2 to 60 do as well?
 K2 the per-surah counts behind the five totals (Uthmani, written skeleton, basmala counted)
 K3 which single spelling rule each of the five depends on
 K4 opener number-value vs place in the book, counted per block of same-opener surahs
"""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_SURAHS  # noqa: E402
rng = np.random.default_rng(42)
L = list(BASE_28); MUQ = list(MUQATTAAT_SURAHS)
U = json.load(open(ROOT / "decode/uthmani_counts.json", encoding="utf-8"))
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر", 14: "الر", 15: "الر",
          19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم", 29: "الم", 30: "الم", 31: "الم", 32: "الم",
          36: "يس", 38: "ص", 40: "حم", 41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
FAMS = defaultdict(list)
for s, o in OPENER.items():
    FAMS[o].append(s)
FAMS["عسق"] = [42]
RULES = {"alif shapes (ٱ أ إ) as alif": {"ٱ": "ا", "أ": "ا", "إ": "ا"}, "ta marbuta as ha": {"ة": "ه"},
         "dotless ya (ى) as ya": {"ى": "ي"}, "hamza on ya (ئ) as ya": {"ئ": "ي"}}
def mapping(skip=None):
    mp = {c: c for c in L}; mp["ؤ"] = "و"
    for name, r in RULES.items():
        if name != skip:
            mp.update(r)
    return mp
def cnt(s, letters, mp, basmala=True):
    t = sum(n for ch, n in U["body"][str(s)].items() if mp.get(ch, "-") in letters)
    return t + (sum(n for ch, n in U["basmala"][str(s)].items() if mp.get(ch, "-") in letters) if basmala else 0)
mp = mapping()
T = np.array([sum(cnt(s, o, mp) for s in ss) for o, ss in FAMS.items()])
def tail(n, k, p): return sum(math.comb(n, x) * p**x * (1 - p)**(n - x) for x in range(k, n + 1))
TAB = {m: [tail(14, k, 1 / m) for k in range(15)] for m in range(2, 61)}
obs = min(TAB[m][int((T % m == 0).sum())] for m in range(2, 61))
N = 200_000
R = T[None, :] + rng.integers(0, 10**7, (N, 14))
best = np.ones(N)
for m in range(2, 61):
    h = (R % m == 0).sum(1)
    best = np.minimum(best, np.array(TAB[m])[h])
p_any = (np.sum(best <= obs * (1 + 1e-9)) + 1) / (N + 1)
print(f"K1 19's score here: chance {TAB[19][int((T % 19 == 0).sum())]:.5f}. Some divisor between 2 and 60 doing "
      f"at least that well on 14 random totals: {p_any:.3f}; doubled for the basmala choice: {min(1, 2 * p_any):.3f}")
print("\nK2 per-surah counts (Uthmani, written skeleton, basmala counted)")
for o in ("كهيعص", "يس", "حم", "عسق", "ق", "ن", "ص", "طه", "طسم", "طس"):
    rows = {s: {c: cnt(s, c, mp) for c in o} for s in FAMS[o]}
    tot = sum(sum(r.values()) for r in rows.values())
    print(f"   {o:<6} total {tot:>5} = 19 x {tot / 19:.2f}   ", {s: r for s, r in rows.items()})
print("   ق in S.42:", cnt(42, "ق", mp), " ق in S.50:", cnt(50, "ق", mp), " | ص in S.7, 19, 38:", [cnt(s, "ص", mp) for s in (7, 19, 38)],
      " | ه in S.19:", cnt(19, "ه", mp))
hm = [cnt(s, "حم", mp) for s in range(40, 47)]
print("   حم per surah:", hm, "-> each divisible:", [v % 19 == 0 for v in hm], "| 40-42:", sum(hm[:3]), sum(hm[:3]) % 19 == 0, "| 43-46:", sum(hm[3:]), sum(hm[3:]) % 19 == 0)
print("\nK3 dropping one spelling rule at a time (basmala counted): which totals stay divisible by 19")
for name in RULES:
    m2 = mapping(skip=name)
    T2 = [sum(cnt(s, o, m2) for s in ss) for o, ss in FAMS.items()]
    print(f"   without '{name}': {[o for o, v in zip(FAMS, T2) if v % 19 == 0]}")
T3 = [sum(cnt(s, o, mp, basmala=False) for s in ss) for o, ss in FAMS.items()]
print(f"   without the basmala: {[o for o, v in zip(FAMS, T3) if v % 19 == 0]}")
print("\nK4 opener number-value vs place in the book, per block of same-opener neighbours")
ABJ = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,900,1000]))
runs = []
for s in MUQ:
    if runs and runs[-1][0] == OPENER[s] and s == runs[-1][2] + 1:
        runs[-1][2] = s
    else:
        runs.append([OPENER[s], s, s])
vals = np.array([sum(ABJ[c] for c in r[0]) for r in runs], float); posn = np.arange(len(runs), dtype=float)
sp = lambda x, y: float(np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(y)))[0, 1])
r = sp(vals, posn); nl = np.array([sp(rng.permutation(vals), posn) for _ in range(50_000)])
print(f"   {len(runs)} blocks; rank correlation {r:+.2f}; p = {(np.sum(np.abs(nl) >= abs(r)) + 1) / 50_001:.3f}")
nlet = np.array([len(r[0]) for r in runs], float); r2 = sp(nlet, posn); nl2 = np.array([sp(rng.permutation(nlet), posn) for _ in range(50_000)])
print(f"   number of letters in the opener vs place: {r2:+.2f}; p = {(np.sum(np.abs(nl2) >= abs(r2)) + 1) / 50_001:.3f}")
