#!/usr/bin/env python3
"""
decode/engine/s7_nineteen.py - stage 7: the 19 question, with the choice of counting rule priced in.

The live claim (wave 2): on the Uthmani spelling, basmala counted, written shapes folded (ة as ه,
ى and ئ as ي), 5 of the 14 opener totals are exact multiples of 19. A total = how often the
opener's letters occur in the surahs that carry it (14 units: حم over 40-46, عسق on 42).
19 itself is given by the text (74:30), so the divisor is not searched. What was open to choice
is the counting rule. Declared grid, 64 rules:
    text      simple (Tanzil simple-clean) / Uthmani (Tanzil Uthmani 1.1)
    basmala   counted / not counted
    alif      bare alif (and the joining alif) only / also the alifs carrying hamza or madda
    ha        ه only / also ة
    ya        ي only / also ى ;   ي without ئ / also ئ
Statistic: number of the 14 totals divisible by 19. Stand-in worlds: the 14 openers dealt again
over the 14 units (200,000). Two readings:
    one rule    the wave-2 rule alone: how often does a world reach the real count under it?
    any rule    the best of the 64 rules in the Book against the best of the 64 in each world.
"""
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402

core.banner("stage 7: nineteen")
rng = np.random.default_rng(core.SEED)
UNITS = [("الم", [2, 3, 29, 30, 31, 32]), ("المص", [7]), ("الر", [10, 11, 12, 14, 15]), ("المر", [13]),
         ("كهيعص", [19]), ("طه", [20]), ("طسم", [26, 28]), ("طس", [27]), ("يس", [36]), ("ص", [38]),
         ("حم", [40, 41, 42, 43, 44, 45, 46]), ("عسق", [42]), ("ق", [50]), ("ن", [68])]
L14 = core.MUQ_LETTERS
uth = json.load(open(core.ROOT / "decode" / "uthmani_counts.json", encoding="utf-8"))
corpus = core.load_corpus()
raw = {"simple": {}, "Uthmani": {}}
for su in corpus.surahs:
    body = Counter(ch for a in su.ayaat for ch in a.raw)
    bas = Counter(ch for a in su.ayaat for ch in a.bismillah)
    raw["simple"][su.index] = (body, bas)
    raw["Uthmani"][su.index] = (Counter(uth["body"][str(su.index)]), Counter(uth["basmala"].get(str(su.index), {})))

rules, names = [], []
for text, bas, alif, ha, ya, yh in product(("simple", "Uthmani"), (1, 0), (0, 1), (0, 1), (0, 1), (0, 1)):
    fold = {ch: ch for ch in L14}
    fold["ٱ"] = "ا"
    if alif:
        fold.update({"أ": "ا", "إ": "ا", "آ": "ا"})
    if ha:
        fold["ة"] = "ه"
    if ya:
        fold["ى"] = "ي"
    if yh:
        fold["ئ"] = "ي"
    rules.append((text, bas, fold))
    names.append(f"{text}, basmala {'in' if bas else 'out'}, alif {'all' if alif else 'bare'}, ة {'as ه' if ha else 'no'}, ى {'as ي' if ya else 'no'}, ئ {'as ي' if yh else 'no'}")
WAVE2 = names.index("Uthmani, basmala in, alif bare, ة as ه, ى as ي, ئ as ي")

TT = np.zeros((len(rules), 14, 14), dtype=np.int64)          # [rule, unit, opener] -> total
for r, (text, bas, fold) in enumerate(rules):
    for k, (_, surahs) in enumerate(UNITS):
        c = Counter()
        for s in surahs:
            body, b = raw[text][s]
            for ch, n in body.items():
                if ch in fold:
                    c[fold[ch]] += n
            if bas:
                for ch, n in b.items():
                    if ch in fold:
                        c[fold[ch]] += n
        for o, (op, _) in enumerate(UNITS):
            TT[r, k, o] = sum(c[ch] for ch in op)
DIV = (TT % 19 == 0)
ar = np.arange(14)
own = ar if core.REAL else core.decoy_slot_perm()
real = DIV[:, ar, own].sum(axis=1)                            # [rules]
N = 200_000
worst_one, worst_any, hist_any = 0, 0, np.zeros(15, int)
for _ in range(10):
    P = rng.permuted(np.tile(ar, (N // 10, 1)), axis=1)
    cnt = DIV[:, ar[None, :], P].sum(axis=2)                  # [rules, worlds]
    worst_one += int((cnt[WAVE2] >= real[WAVE2]).sum())
    mx = cnt.max(axis=0)
    worst_any += int((mx >= real.max()).sum())
    hist_any += np.bincount(mx, minlength=15)
b = int(real.argmax())
print(f"\nwave-2 rule: {real[WAVE2]} of 14 totals divisible by 19: " + ", ".join(f"{UNITS[k][0]} {TT[WAVE2, k, own[k]]}" for k in range(14) if DIV[WAVE2, k, own[k]]))
print(f"   one rule: worlds reaching {real[WAVE2]} under that rule: {worst_one} of {N}  (p = {(worst_one + 1) / (N + 1):.5f})")
print(f"best of the 64 rules in the Book: {real.max()} of 14  [{names[b]}]")
print(f"   any rule: worlds whose best rule reaches {real.max()}: {worst_any} of {N}  (p = {(worst_any + 1) / (N + 1):.5f})")
print("   the Book, rules by number of multiples: " + ", ".join(f"{k}: {int((real == k).sum())} rules" for k in range(real.max(), -1, -1)))
print("   worlds, best rule's count: " + ", ".join(f"{k}: {hist_any[k] / N:.4f}" for k in range(15) if hist_any[k]))
for d in (13, 17, 23, 29):
    print(f"   same count for divisor {d}: wave-2 rule {int((TT[WAVE2, ar, own] % d == 0).sum())}, best rule {int((TT[:, ar, own] % d == 0).sum(axis=1).max())}")
core.save("s7_nineteen", {"rules": len(rules), "worlds": N, "wave2_rule": {"count": int(real[WAVE2]), "p_one_rule": (worst_one + 1) / (N + 1)},
                          "best_rule": {"count": int(real.max()), "rule": names[b], "p_any_rule": (worst_any + 1) / (N + 1)},
                          "book_rules_by_count": {int(k): int((real == k).sum()) for k in range(int(real.max()) + 1)}}, __file__)
