#!/usr/bin/env python3
"""
decode/engine/s6_followups.py - follow-ups on the real-label results of stages 2 and 4 (real labels
only; written after those results were seen, so everything here is description or a finer count
of a cell already declared, not a new search).

A  Stage 2 B at finer grain: 2,000,000 deals of the 14 openers over the 14 slots, for the declared
   cell "shared beginning", and for the plain count behind it: along the Book, how many times
   does the first letter of the opener change from one letter-surah to the next?
B  The same rule in bits: the arrangement of the openers along the 29 letter-surahs costs 75.9
   bits with no rule. A three-way rule (next opener: the same one / one beginning with the same
   letter / any other) with two weights; bits saved after paying for the two weights.
C  Order of content, surah by surah (stage 4 pair matrix): each letter-surah's mean in-order
   likeness to the other 28; where 3, 29 and 30 (no Book statement at the opening) stand; and
   each non-letter long surah's mean likeness to the 29, where 39 stands.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402
from core import MUQ, OPENER, OPENERS, SLOT_SURAHS  # noqa: E402

assert core.REAL, "real labels only"
rng = np.random.default_rng(core.SEED)
slot_of = {s: k for k, ss in enumerate(SLOT_SURAHS) for s in ss}
seq = np.array([slot_of[s] for s in MUQ])                            # slot of each letter-surah, Book order
first = np.array([sorted(set(o[0] for o in OPENERS)).index(o[0]) for o in OPENERS])
pre = np.array([[next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b))) / max(len(a), len(b)) for b in OPENERS] for a in OPENERS])
ja, jb = seq[:-1], seq[1:]
diff = ja != jb


def stats(perm):
    """perm: [n, 14] opener on each slot -> (mean shared beginning over the 17 joins, first-letter changes over the 28 joins)"""
    a, b = perm[:, ja], perm[:, jb]
    return pre[a, b][:, diff].mean(axis=1), (first[a] != first[b]).sum(axis=1)


r_pre, r_chg = stats(np.arange(14)[None, :])
N, ge_pre, le_chg, hist = 2_000_000, 0, 0, np.zeros(29, int)
for _ in range(20):
    P = rng.permuted(np.tile(np.arange(14), (N // 20, 1)), axis=1)
    a, b = stats(P)
    ge_pre += int((a >= r_pre[0] - 1e-12).sum())
    le_chg += int((b <= r_chg[0]).sum())
    hist += np.bincount(b, minlength=29)
print(f"A  shared beginning over the 17 joins: real {r_pre[0]:.3f}; deals at least as high: {ge_pre} of {N}  (p = {(ge_pre + 1) / (N + 1):.2e})")
print(f"   first letter changes along the 29 letter-surahs: real {int(r_chg[0])} of 28 joins; deals with as few: {le_chg} of {N}  (p = {(le_chg + 1) / (N + 1):.2e}); deals: mean {(hist * np.arange(29)).sum() / N:.1f}, least seen {int(np.nonzero(hist)[0][0])}")
print("   first letters in Book order: " + " ".join(OPENER[s][0] for s in MUQ))

# ---------------------------------------------------------------- B: bits
lab = [OPENER[s] for s in MUQ]


def cost(wa, wb):
    left = {o: lab.count(o) for o in OPENERS}
    bits, prev = 0.0, None
    for o in lab:
        w = {x: n * (wa if x == prev else wb if prev and x[0] == prev[0] else 1.0) for x, n in left.items() if n}
        bits -= math.log2(w[o] / sum(w.values()))
        left[o] -= 1
        prev = o
    return bits


base = cost(1, 1)
grid = [2 ** k for k in range(0, 11)]
best = min((cost(a, b), a, b) for a in grid for b in grid)
pay = 2 * math.log2(len(grid))
print(f"B  no rule {base:.1f} bits; with the rule {best[0]:.1f} bits (same opener x{best[1]}, same first letter x{best[2]}); two weights cost {pay:.1f}; saved {base - best[0] - pay:.1f} of {base:.1f}")
only_same = min((cost(a, 1), a) for a in grid)
print(f"   same-opener rule alone (known since wave 1): {only_same[0]:.1f} bits (x{only_same[1]}); the first-letter step adds {only_same[0] - best[0] - math.log2(len(grid)):.1f} bits")

# ---------------------------------------------------------------- C: order, surah by surah
M = np.load(core.RES / "s4_pair_matrix.npy")
text = core.load_text()
size = {s: sum(len(w) for v in text[s] for w in v) for s in text}
LONG = [s for s in range(1, 115) if size[s] >= min(size[m] for m in MUQ)]
pairs = [(i, j) for i in range(len(LONG)) for j in range(i + 1, len(LONG))]
Z = np.zeros((len(LONG), len(LONG), 2))
for k, (i, j) in enumerate(pairs):
    Z[i, j] = Z[j, i] = M[k, [0, 5]]
mem = np.array([s in OPENER for s in LONG])
print("C  mean in-order likeness to the letter-surahs (align verses: whole / body), ranked on the whole:")
for grp, name in ((mem, "letter-surahs"), (~mem, "other long surahs")):
    rows = []
    for i in np.where(grp)[0]:
        others = mem.copy()
        others[i] = False
        rows.append((Z[i, others, 0].mean(), Z[i, others, 1].mean(), LONG[i]))
    rows.sort(reverse=True)
    print(f"   {name}: " + "  ".join(f"{s}:{a:+.2f}/{b:+.2f}" for a, b, s in rows))
    if name == "letter-surahs":
        rank = {s: r + 1 for r, (_, _, s) in enumerate(rows)}
        print(f"      ranks of 3, 29, 30 among the 29: {rank[3]}, {rank[29]}, {rank[30]}")
    else:
        print(f"      rank of 39 among the {len(rows)}: {[s for _, _, s in rows].index(39) + 1}")
