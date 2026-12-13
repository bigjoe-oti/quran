#!/usr/bin/env python3
"""
decode/wave1b.py - two stress tests on wave 1 (2026-12-09). Quran-only, seed 42.

  B1+  The letters inside each opener follow the old alphabet order (abjad).
       Tested against two chance models, the stricter being: "the openers do
       follow ONE hidden order (wave 1 showed that), but that order is random".
       Sensitivity: the western (Maghribi) abjad order.

  D+   The number 19 across every reasonable spelling convention at once
       (72 conventions), judged against chance for the best of the 72.
"""
import itertools
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_LETTERS, load_corpus  # noqa: E402

rng = np.random.default_rng(42)
random.seed(42)
corpus = load_corpus()
L = list(BASE_28)
MUQL = list(MUQATTAAT_LETTERS)
tot = corpus.letter_totals()
OUT = {}

# ----------------------------------------------------------------------------- B1+
TOKENS = ["الم", "المص", "الر", "المر", "كهيعص", "طه", "طسم", "طس", "يس", "ص",
          "حم", "عسق", "ق", "ن"]
ORDERS = {"abjad (eastern)": "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
          "abjad (Maghribi)": "ابجدهوزحطيكلمنصعفضقرستثخذظغش",
          "hijai (alif-ba-ta)": "ابتثجحخدذرزسشصضطظعغفقكلمنهوي",
          "frequency in the Quran": "".join(sorted(L, key=lambda c: -tot[c]))}
real_pairs = sorted({(a, b) for t in TOKENS for i, a in enumerate(t) for b in t[i + 1:]})
assert not any((b, a) in real_pairs for a, b in real_pairs)
unordered = sorted({tuple(sorted(p)) for p in real_pairs})
mi = {c: i for i, c in enumerate(MUQL)}
print(f"B1+  {len(real_pairs)} distinct letter pairs occur inside the openers")
NDRAW = 1_000_000
ranks = np.argsort(rng.random((NDRAW, 14)), axis=1).argsort(axis=1)   # a random hidden order per row
B = {}
for name, order in ORDERS.items():
    pos = {c: i for i, c in enumerate(order)}
    agree = sum(pos[a] < pos[b] for a, b in real_pairs)
    bad = [a + "-" + b for a, b in real_pairs if pos[a] > pos[b]]
    # strict null: one random hidden order shared by all openers
    ia = np.array([mi[a] if pos[a] < pos[b] else mi[b] for a, b in unordered])
    ib = np.array([mi[b] if pos[a] < pos[b] else mi[a] for a, b in unordered])
    null2 = (ranks[:, ia] < ranks[:, ib]).sum(1)
    p2 = (np.sum(null2 >= agree) + 1) / (NDRAW + 1)
    # loose null: every opener shuffled on its own
    hit = 0
    NSH = 200_000
    for _ in range(NSH):
        ps = {(a, b) for t in TOKENS for s in [random.sample(t, len(t))]
              for i, a in enumerate(s) for b in s[i + 1:]}
        hit += (sum(pos[a] < pos[b] for a, b in ps) / len(ps)) >= agree / len(real_pairs)
    p1 = (hit + 1) / (NSH + 1)
    print(f"   {name:<24} {agree} of {len(real_pairs)} pairs in order ({100 * agree / len(real_pairs):.0f}%)   "
          f"p = {p2:.1e} (one hidden random order)   p = {p1:.1e} (each opener shuffled)   out of order: {bad}")
    B[name] = {"agree": agree, "pairs": len(real_pairs), "p_hidden_order": float(p2),
               "p_shuffle_each": float(p1), "out_of_order": bad}
OUT["B1_plus"] = B

# ----------------------------------------------------------------------------- D+
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
FAMS = defaultdict(list)
for s, o in OPENER.items():
    FAMS[o].append(s)
FAMS["عسق"] = [42]
body = {s: Counter("".join(a.raw for a in corpus.by_index(s).ayaat)) for s in OPENER}
bas = Counter(corpus.by_index(2).ayaat[0].bismillah)
GRID = {"basmala": ["with", "without"],
        "ة": ["ه", "ت", None],            # ta marbuta as ha (project), as ta, or its own sign
        "ى": ["ي", "ا", None],            # alif maqsura as ya (project), as alif, or its own sign
        "ئ": ["ي", None],                 # hamza on ya as ya (project) or as hamza
        "أإآ": ["ا", None]}               # hamza on alif as alif (project) or as hamza
convs = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]


def fam_totals(cv):
    mp = {c: c for c in L}
    mp.update({"ة": cv["ة"], "ى": cv["ى"], "ئ": cv["ئ"], "ؤ": "و"})
    mp.update({h: cv["أإآ"] for h in "أإآ"})
    out = []
    for o, ss in FAMS.items():
        t = 0
        for s in ss:
            for ch, n in body[s].items():
                if (mp.get(ch) or "-") in o:
                    t += n
            if cv["basmala"] == "with":
                for ch, n in bas.items():
                    if (mp.get(ch) or "-") in o:
                        t += n
        out.append(t)
    return out


T = np.array([fam_totals(cv) for cv in convs])              # 72 conventions x 14 openers
hits = (T % 19 == 0).sum(1)
best = int(hits.max())
proj = [i for i, cv in enumerate(convs) if cv == {"basmala": "with", "ة": "ه", "ى": "ي", "ئ": "ي", "أإآ": "ا"}][0]
print(f"\nD+   19 across {len(convs)} spelling conventions: hits per convention min {hits.min()}, "
      f"median {int(np.median(hits))}, max {best} of 14; the project's own convention gives {hits[proj]}")
for i in np.where(hits == best)[0][:4]:
    print("     best:", convs[i], "->", [o for o, v in zip(FAMS, T[i]) if v % 19 == 0])
print("     distinct totals each opener takes across the 72 conventions:",
      {o: len(set(T[:, j])) for j, o in enumerate(FAMS)})
always = [o for j, o in enumerate(FAMS) if np.all(T[:, j] % 19 == 0)]
ever = {o: int((T[:, j] % 19 == 0).sum()) for j, o in enumerate(FAMS) if np.any(T[:, j] % 19 == 0)}
print("     divisible under every convention:", always, "| conventions (of 72) under which each is divisible:", ever)
# chance for the best-of-72: every opener's totals get one random shift, the same in all
# 72 conventions, so the real spacing between conventions is kept exactly
NS = 200_000
mx = np.zeros(NS, int)
pj = np.zeros(NS, int)
for k0 in range(0, NS, 20_000):
    U = rng.integers(0, 19, (20_000, 1, T.shape[1]))
    h = ((T[None, :, :] + U) % 19 == 0).sum(2)
    mx[k0:k0 + 20_000] = h.max(1)
    pj[k0:k0 + 20_000] = h[:, proj]
p_best = (np.sum(mx >= best) + 1) / (NS + 1)
p_proj = (np.sum(pj >= hits[proj]) + 1) / (NS + 1)
print(f"     chance alone: the best of 72 conventions averages {mx.mean():.2f} hits; "
      f"P(best >= {best}) = {p_best:.3f};  for the project's convention alone P(>= {hits[proj]}) = {p_proj:.3f}")
OUT["D_plus"] = {"hits_per_convention": hits.tolist(), "best": best, "project_convention": int(hits[proj]),
                 "p_best_of_grid": float(p_best), "p_project": float(p_proj), "always": always, "ever": ever}
(ROOT / "decode" / "wave1b_results.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1))
print("\nresults written to decode/wave1b_results.json")
