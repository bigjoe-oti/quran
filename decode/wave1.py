#!/usr/bin/env python3
"""
decode/wave1.py - first wave of attacks on the Muqattaat question (2026-12-09).

Scope: Quran-only. Inputs are the pinned Tanzil text, the Quranic Arabic Corpus
annotation of that same text (roots), earlier distance matrices built from it,
and facts about the Arabic alphabet itself (letter shapes, classical sound
classes, alphabet orders). No other text is read.

Rule of the wave: every test is written down here before it runs, every result
is printed whether it hits or misses, and every "hit" is judged against random
stand-ins put through the identical search. Seed 42.

  A  Why these 14 letters?      exact census of all C(28,14) half-alphabets
  B  Why these combinations?    letter order, families, placement in the book
  C  What marks the 29 surahs?  with length (and period) held equal
  D  Number patterns            19, 7, primes, Fibonacci, golden ratio vs chance
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import (BASE_28, MUQATTAAT_LETTERS, MUQATTAAT_SURAHS,  # noqa: E402
                            load_corpus, normalize_to_rasm)

SEED = 42
rng = np.random.default_rng(SEED)
random.seed(SEED)
OUT = {}


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def fisher_greater(a, b, c, d):
    """One-sided Fisher exact p for table [[a,b],[c,d]], enrichment in row 1."""
    n1, n2, k = a + b, c + d, a + c
    tot = math.comb(n1 + n2, k)
    return sum(math.comb(n1, x) * math.comb(n2, k - x)
               for x in range(a, min(n1, k) + 1)) / tot


def binom_tail(n, k, p):
    return sum(math.comb(n, x) * p**x * (1 - p)**(n - x) for x in range(k, n + 1))


corpus = load_corpus()
L = list(BASE_28)
LI = {c: i for i, c in enumerate(L)}
MUQ = list(MUQATTAAT_SURAHS)
MUQL = list(MUQATTAAT_LETTERS)
MEDINAN = {2, 3, 4, 5, 8, 9, 13, 22, 24, 33, 47, 48, 49, 55, 57, 58, 59, 60,
           61, 62, 63, 64, 65, 66, 76, 98, 99, 110}  # same list as phases 5 and 9
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر",
          13: "المر", 14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم",
          27: "طس", 28: "طسم", 29: "الم", 30: "الم", 31: "الم", 32: "الم",
          36: "يس", 38: "ص", 40: "حم", 41: "حم", 42: "حم", 43: "حم", 44: "حم",
          45: "حم", 46: "حم", 50: "ق", 68: "ن"}
length = np.array([s.char_count for s in corpus.surahs])
is_muq = np.array([(i + 1) in MUQ for i in range(114)])
is_med = np.array([(i + 1) in MEDINAN for i in range(114)])
pool = length >= length[is_muq].min()          # at least as long as the shortest of the 29
tot = corpus.letter_totals()

for s in MUQ:  # the text must agree with the opener table
    first = normalize_to_rasm(corpus.by_index(s).ayaat[0].raw.split()[0])
    assert first == OPENER[s], (s, first)
print(f"corpus {corpus.total_chars:,} letters | pool = {pool.sum()} surahs "
      f"({(pool & is_muq).sum()} with letters, {(pool & ~is_muq).sum()} without) | "
      f"Meccan among the 29: {(is_muq & ~is_med).sum()}, "
      f"among pool surahs without letters: {(pool & ~is_muq & ~is_med).sum()} of {(pool & ~is_muq).sum()}")

# =============================================================================
head("A. WHY THESE 14 LETTERS?  every one of the 40,116,600 ways to pick half the alphabet")
# =============================================================================
# Declared properties:
#  A1 share of the Quran's letters covered by the chosen 14            (text)
#  A2 number of dotted letters among the 14                            (script)
#  A3 no two chosen letters share a written shape, isolated forms      (script)
#     A3b same, with noon and ya merged into the ba-ta-tha "tooth"     (sensitivity)
#  A4 number of chosen letters that are the commonest of their shape   (script+text)
#  A5 "half of every sound class" (Zamakhshari's observation), five classes
#  plus: A2, A3, A5 again inside the subsets that cover at least as much text.
DOTTED = set("بتثجخذزشضظغفقني")
SHAPES = {
    "V1": ["ا", "بتث", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق",
           "ك", "ل", "م", "ن", "ه", "و", "ي"],
    "V2": ["ا", "بتثني", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق",
           "ك", "ل", "م", "ه", "و"],
}
LEADERS = {max(g, key=lambda c: tot[c]) for g in SHAPES["V1"]}
CLASSES = {  # classical mnemonics: fa-haththahu shakhsun sakat, ajid qat bakat, ...
    "mahmusa": (set("فحثهشخصسكت"), {5}),
    "shadida": (set("اجدقطبكت"), {4}),
    "mutbaqa": (set("صضطظ"), {2}),
    "mustaliya": (set("خصضغطقظ"), {3, 4}),
    "qalqala": (set("قطبجد"), {2, 3}),
}
assert sum(len(g) for g in SHAPES["V1"]) == 28 and sum(len(g) for g in SHAPES["V2"]) == 28


def half_tables(letters):
    n = len(letters)
    masks = np.arange(1 << n, dtype=np.int64)
    B = ((masks[:, None] >> np.arange(n)) & 1).astype(np.int64)
    t = {"pop": B.sum(1),
         "mass": B @ np.array([tot[c] for c in letters], dtype=np.int64),
         "dot": B @ np.array([c in DOTTED for c in letters], dtype=np.int64),
         "lead": B @ np.array([c in LEADERS for c in letters], dtype=np.int64)}
    for name, (members, _) in CLASSES.items():
        t[name] = B @ np.array([c in members for c in letters], dtype=np.int64)
    for v, groups in SHAPES.items():
        gid = {c: i for i, g in enumerate(groups) for c in g}
        G = len(groups)
        onehot = np.zeros((n, G), dtype=np.int64)
        for j, c in enumerate(letters):
            onehot[j, gid[c]] = 1
        gc = B @ onehot
        t[v + "_ok"] = (gc <= 1).all(1)
        t[v + "_g"] = (gc > 0).astype(np.int64) @ (1 << np.arange(G, dtype=np.int64))
    return t


T0, T1 = half_tables(L[:14]), half_tables(L[14:])
obs = {"mass": sum(tot[c] for c in MUQL),
       "dot": sum(c in DOTTED for c in MUQL),
       "lead": sum(c in LEADERS for c in MUQL)}
obs_class = {n: sum(c in m for c in MUQL) for n, (m, _) in CLASSES.items()}
for v, groups in SHAPES.items():
    gid = {c: i for i, g in enumerate(groups) for c in g}
    obs[v] = len({gid[c] for c in MUQL}) == 14
print(f"the real 14: cover {obs['mass']:,} of {corpus.total_chars:,} letters "
      f"({100 * obs['mass'] / corpus.total_chars:.2f}%), dotted letters {obs['dot']}, "
      f"commonest-of-shape {obs['lead']} of 14, distinct shapes V1 {obs['V1']} / V2 {obs['V2']}")
print("sound classes held:", obs_class, "(class sizes 10, 8, 4, 7, 5)")

cA = Counter()
for k in range(15):
    lo, hi = np.where(T0["pop"] == k)[0], np.where(T1["pop"] == 14 - k)[0]
    if not len(lo) or not len(hi):
        continue

    def outer(name):
        return T0[name][lo][:, None] + T1[name][hi][None, :]

    ge = outer("mass") >= obs["mass"]
    dle = outer("dot") <= obs["dot"]
    lge = outer("lead") >= obs["lead"]
    sv = {v: (T0[v + "_ok"][lo][:, None] & T1[v + "_ok"][hi][None, :]
              & ((T0[v + "_g"][lo][:, None] & T1[v + "_g"][hi][None, :]) == 0))
          for v in SHAPES}
    ph_all = np.ones(ge.shape, dtype=bool)
    for name, (_, want) in CLASSES.items():
        ok = np.isin(outer(name), list(want))
        cA["class_" + name] += int(ok.sum())
        ph_all &= ok
    cA["total"] += ge.size
    cA["mass"] += int(ge.sum())
    cA["dot"] += int(dle.sum())
    cA["lead"] += int(lge.sum())
    cA["V1"] += int(sv["V1"].sum())
    cA["V2"] += int(sv["V2"].sum())
    cA["phon"] += int(ph_all.sum())
    cA["mass&dot"] += int((ge & dle).sum())
    cA["mass&V1"] += int((ge & sv["V1"]).sum())
    cA["mass&phon"] += int((ge & ph_all).sum())
    cA["dot&V1"] += int((dle & sv["V1"]).sum())
    cA["mass&dot&V1&phon"] += int((ge & dle & sv["V1"] & ph_all).sum())
assert cA["total"] == math.comb(28, 14)
N = cA["total"]


def show(label, key, cond=None):
    if cond is None:
        p = cA[key] / N
        print(f"  {label:<58} {cA[key]:>12,} of {N:,}   p = {p:.2e}")
    else:
        p = cA[key] / cA[cond]
        print(f"  {label:<58} {cA[key]:>12,} of {cA[cond]:,}   p = {p:.2e}")
    return p


A = {}
A["A1_mass"] = show("A1 cover at least as much of the text", "mass")
A["A2_dot"] = show("A2 as few dotted letters (<= %d)" % obs["dot"], "dot")
A["A3_shape_V1"] = show("A3 no two letters share a shape (isolated forms)", "V1")
A["A3b_shape_V2"] = show("A3b same, noon/ya merged with the tooth (real set fails)", "V2")
A["A4_leaders"] = show("A4 at least %d commonest-of-shape letters" % obs["lead"], "lead")
for name in CLASSES:
    A["A5_" + name] = show(f"A5 exactly half of {name}", "class_" + name)
A["A5_all"] = show("A5 half of all five sound classes at once", "phon")
print("  -- inside the subsets that cover at least as much text as the real 14:")
A["A2|mass"] = show("   as few dotted letters", "mass&dot", "mass")
A["A3|mass"] = show("   no shared shape", "mass&V1", "mass")
A["A5|mass"] = show("   half of all five sound classes", "mass&phon", "mass")
A["joint"] = show("A* text coverage + few dots + no shared shape + sound halves", "mass&dot&V1&phon")
OUT["A"] = {"observed": {**obs, **obs_class}, "p": A, "counts": dict(cA)}

# =============================================================================
head("B. WHY THESE COMBINATIONS?  order inside the openers, families, place in the book")
# =============================================================================
TOKENS = ["الم", "المص", "الر", "المر", "كهيعص", "طه", "طسم", "طس", "يس", "ص",
          "حم", "عسق", "ق", "ن"]                   # as the verses divide them
TOKENS_MERGED = [t for t in TOKENS if t not in ("حم", "عسق")] + ["حم", "حمعسق"]
ORDERS = {"hijai (alif-ba-ta)": "ابتثجحخدذرزسشصضطظعغفقكلمنهوي",
          "abjad": "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
          "frequency in the Quran": "".join(sorted(L, key=lambda c: -tot[c]))}


def pairs(tokens):
    return {(a, b) for t in tokens for i, a in enumerate(t) for b in t[i + 1:]}


def acyclic(tokens):
    nxt = defaultdict(set)
    nodes = set()
    for t in tokens:
        nodes.update(t)
        for a, b in zip(t, t[1:]):
            nxt[a].add(b)
    indeg = {n: 0 for n in nodes}
    for a in nxt:
        for b in nxt[a]:
            indeg[b] += 1
    q = [n for n in nodes if indeg[n] == 0]
    seen = 0
    while q:
        n = q.pop()
        seen += 1
        for b in nxt[n]:
            indeg[b] -= 1
            if indeg[b] == 0:
                q.append(b)
    return seen == len(nodes)


def agree(tokens, order):
    pos = {c: i for i, c in enumerate(order)}
    ps = pairs(tokens)
    return sum(pos[a] < pos[b] for a, b in ps) / len(ps)


B = {}
NSH = 100_000
for label, toks in (("verses as divided (حم / عسق)", TOKENS), ("حمعسق as one string", TOKENS_MERGED)):
    real = acyclic(toks)
    hit = 0
    ag = {k: [] for k in ORDERS}
    for _ in range(NSH):
        sh = ["".join(random.sample(t, len(t))) for t in toks]
        hit += acyclic(sh)
        if _ < 20_000:
            for k, o in ORDERS.items():
                ag[k].append(agree(sh, o))
    print(f"B1 one fixed letter order fits every opener [{label}]: {real}; "
          f"shuffled openers do so {100 * hit / NSH:.2f}% of the time")
    B["B1_" + label] = {"consistent": real, "null_rate": hit / NSH}
    if toks is TOKENS:
        for k, o in ORDERS.items():
            a = agree(toks, o)
            p = float(np.mean(np.array(ag[k]) >= a))
            print(f"     agreement with {k:<24} {100 * a:5.1f}% of letter pairs (shuffled {100 * np.mean(ag[k]):.1f}%, p = {p:.3f})")
            B["B1_order_" + k] = {"agree": a, "p": p}

# B2 families in the book ------------------------------------------------------
fam = np.array([OPENER.get(i + 1, "") for i in range(114)])
muq_idx = np.where(is_muq)[0]


def same_neighbours(order_idx, labels):
    return sum(labels[a] == labels[b] for a, b in zip(order_idx, order_idx[1:]))


by_book = list(muq_idx)
by_len = sorted(muq_idx, key=lambda i: -length[i])
S_book, S_len = same_neighbours(by_book, fam), same_neighbours(by_len, fam)
null = []
labs = fam[muq_idx].copy()
for _ in range(100_000):
    p = rng.permutation(labs)
    null.append(sum(p[i] == p[i + 1] for i in range(28)))
null = np.array(null)
pB2 = (np.sum(null >= S_book) + 1) / (len(null) + 1)
print(f"\nB2 neighbours among the 29 that carry the same opener: book order {S_book} of 28, "
      f"length order {S_len} of 28, labels shuffled {null.mean():.2f} +/- {null.std():.2f} "
      f"(max {null.max()}), p = {pB2:.1e}")
adj_all = sum(is_muq[i] and is_muq[i + 1] for i in range(113))
pool_idx = np.where(pool)[0]
n1, n2 = [], []
for _ in range(100_000):
    m = np.zeros(114, bool)
    m[rng.choice(114, 29, replace=False)] = True
    n1.append(int(np.sum(m[:-1] & m[1:])))
    m = np.zeros(114, bool)
    m[rng.choice(pool_idx, 29, replace=False)] = True
    n2.append(int(np.sum(m[:-1] & m[1:])))
n1, n2 = np.array(n1), np.array(n2)
print(f"   surahs with letters standing next to each other: {adj_all} pairs; "
      f"29 random places among 114: {n1.mean():.1f} (p = {(np.sum(n1 >= adj_all) + 1) / (len(n1) + 1):.1e}); "
      f"29 random places among the 61 long surahs: {n2.mean():.1f} (p = {(np.sum(n2 >= adj_all) + 1) / (len(n2) + 1):.1e})")
B["B2"] = {"same_opener_neighbours_book": int(S_book), "length_order": int(S_len),
           "null_mean": float(null.mean()), "p": float(pB2), "adjacent_pairs": int(adj_all),
           "p_vs_114": float((np.sum(n1 >= adj_all) + 1) / (len(n1) + 1)),
           "p_vs_pool": float((np.sum(n2 >= adj_all) + 1) / (len(n2) + 1))}

# B3 are same-opener neighbours closer in wording / meaning than other long neighbours?
MATS = {"word frequencies (3A)": ("phase3/burrows_delta_words.npz", "distance"),
        "compression (7B)": ("phase7/phase7b_ncd_zlib.npz", "distance"),
        "meaning (8A)": ("phase8/phase8a_semantic_distance.npz", "distance")}
adj_pairs = [(i, i + 1) for i in range(113) if pool[i] and pool[i + 1]]
lab = np.array([is_muq[a] and is_muq[b] and fam[a] == fam[b] for a, b in adj_pairs])
print(f"\nB3 neighbouring long surahs: {len(adj_pairs)} pairs, {lab.sum()} of them same-opener")
for name, (f, key) in MATS.items():
    D = np.load(ROOT / "forensic" / f)[key].astype(float)
    d = np.array([D[a, b] for a, b in adj_pairs])
    o = d[lab].mean() - d[~lab].mean()
    nl = np.array([d[q].mean() - d[~q].mean() for q in (rng.permutation(lab) for _ in range(10_000))])
    p = (np.sum(nl <= o) + 1) / 10_001
    print(f"   {name:<24} same-opener {d[lab].mean():.4f} vs other neighbours {d[~lab].mean():.4f}  "
          f"z = {(o - nl.mean()) / nl.std():+.2f}  p = {p:.4f}")
    B["B3_" + name] = {"same": float(d[lab].mean()), "other": float(d[~lab].mean()), "p": float(p)}
OUT["B"] = B

# =============================================================================
head("C. WHAT MARKS THE 29?  with length, then length and period, held equal")
# =============================================================================
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]     # the Phase 9C list, as stems


def has_book(text):
    return any(any(k in normalize_to_rasm(w) for k in BOOK) for w in text.split())


def window(s, n_after):
    """Text right after the letters (rest of their verse + n_after verses);
    for a surah without letters, its first n_after + 1 verses."""
    ay = corpus.by_index(s).ayaat
    if s in OPENER:
        last = 1 if s == 42 else 0                 # 42: letters fill verses 1 and 2
        rest = "" if s == 42 else " ".join(ay[0].raw.split()[1:])
        return rest + " " + " ".join(a.raw for a in ay[last + 1:last + 1 + n_after])
    return " ".join(a.raw for a in ay[:n_after + 1])


C = {}
for wname, n_after in (("W1: rest of the letters' verse + next verse", 1),
                       ("W3: the same + two more verses", 3)):
    hit = np.array([has_book(window(i + 1, n_after)) for i in range(114)])
    print(f"\nC1 opening refers to the Book / Quran / revelation  [{wname}]")
    for gname, g in (("all 85 others", ~is_muq), ("32 long others", pool & ~is_muq),
                     ("long Meccan others", pool & ~is_muq & ~is_med)):
        m = is_muq if "Meccan" not in gname else (is_muq & ~is_med)
        a, b, c, d = hit[m].sum(), (~hit[m]).sum(), hit[g].sum(), (~hit[g]).sum()
        p = fisher_greater(int(a), int(b), int(c), int(d))
        print(f"   with letters {a} of {a + b}   vs {gname:<19} {c} of {c + d}   Fisher p = {p:.1e}")
        C[f"C1_{wname[:2]}_{gname}"] = {"muq": [int(a), int(a + b)], "other": [int(c), int(c + d)], "p": p}
    print("   with letters, no such opening:", [i + 1 for i in np.where(is_muq & ~hit)[0]])
    print("   without letters, such an opening:", [i + 1 for i in np.where(~is_muq & hit)[0]])
    C[f"C1_{wname[:2]}_exceptions"] = {"muq_without": [int(i + 1) for i in np.where(is_muq & ~hit)[0]],
                                       "others_with": [int(i + 1) for i in np.where(~is_muq & hit)[0]]}

# C2 which word roots separate the 29 from the other long surahs? ---------------
BW = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwy'", "ابتثجحخدذرزسشصضطظعغفقكلمنهويء"))
rc = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, _form, _tag, feats = line.rstrip("\n").split("\t")
    if "ROOT:" in feats:
        r = feats.split("ROOT:")[1].split("|")[0]
        rc[int(loc[1:].split(":")[0])][r] += 1
roots = sorted({r for c in rc.values() for r in c})
X = np.array([[rc[i + 1][r] for r in roots] for i in range(114)], float)
X = 1000 * X / X.sum(1, keepdims=True)


def welch(Xg, y):
    a, b = Xg[y], Xg[~y]
    return (a.mean(0) - b.mean(0)) / np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b) + 1e-12)


for gname, g in (("29 vs the 32 other long surahs", pool),
                 ("Meccan only: letters vs other long Meccan", pool & ~is_med)):
    keep = (X[g] > 0).sum(0) >= max(12, int(0.3 * g.sum()))
    Xg, y = X[g][:, keep], is_muq[g]
    names = [r for r, k in zip(roots, keep) if k]
    t = welch(Xg, y)
    mx = np.array([np.abs(welch(Xg, rng.permutation(y))).max() for _ in range(5000)])
    adj = np.array([(np.sum(mx >= abs(v)) + 1) / 5001 for v in t])
    order = np.argsort(-np.abs(t))
    print(f"\nC2 roots, {gname}: {y.sum()} vs {(~y).sum()} surahs, {len(names)} roots tested; "
          f"{int((adj < 0.05).sum())} survive correction")
    rows = []
    for j in order[:14]:
        ar = "".join(BW.get(ch, ch) for ch in names[j])
        side = "more in the 29" if t[j] > 0 else "less in the 29"
        print(f"   {ar:<6} {side:<15} per 1000 roots: {Xg[y][:, j].mean():6.2f} vs {Xg[~y][:, j].mean():6.2f}"
              f"   t = {t[j]:+.2f}   corrected p = {adj[j]:.3f}")
        rows.append({"root": ar, "t": float(t[j]), "p_adj": float(adj[j]),
                     "muq": float(Xg[y][:, j].mean()), "other": float(Xg[~y][:, j].mean())})
    C["C2_" + gname] = rows
OUT["C"] = C

# =============================================================================
head("D. NUMBER PATTERNS vs CHANCE  19, 7, primes, Fibonacci, golden ratio")
# =============================================================================
# Fixed, unselected families of totals, no spelling adjustments:
#   F  per opener: count of that opener's letters over every surah that carries it (14 totals)
#   Lt per letter: count of the letter over every surah whose opener contains it  (14 totals)
#   S  per surah : count of the surah's own opener letters                        (29 totals)
# Two counting conventions: with the basmala heading each surah (the project's) and without.
FAMS = defaultdict(list)
for s, o in OPENER.items():
    FAMS[o].append(s)
FAMS["عسق"] = [42]
SURAH_LETTERS = {s: (o + "عسق" if s == 42 else o) for s, o in OPENER.items()}
C_with = np.array([[corpus.by_index(i + 1).counts()[c] for c in L] for i in range(114)])
bas = Counter(normalize_to_rasm(corpus.by_index(2).ayaat[0].bismillah))
C_without = C_with.copy()
for i in range(114):
    if corpus.by_index(i + 1).ayaat[0].bismillah:
        C_without[i] -= np.array([bas[c] for c in L])
FIB = set()
a, b = 1, 2
while a < 10**7:
    FIB.add(a)
    a, b = b, a + b
PHI = (1 + 5 ** 0.5) / 2


def is_prime(n):
    return n > 1 and all(n % q for q in range(2, int(n ** 0.5) + 1))


def totals(Cm, mapping):
    """mapping: real letter -> stand-in letter. Returns the three families."""
    col = {c: LI[mapping[c]] for c in MUQL}
    F = [sum(Cm[s - 1, col[c]] for s in ss for c in o) for o, ss in FAMS.items()]
    Lt = [sum(Cm[s - 1, col[c]] for s in SURAH_LETTERS if c in SURAH_LETTERS[s]) for c in MUQL]
    S = [sum(Cm[s - 1, col[c]] for c in SURAH_LETTERS[s]) for s in MUQ]
    ratios = []
    for o, ss in FAMS.items():
        per = [sum(Cm[s - 1, col[c]] for s in ss) for c in o]
        ratios += [x / y for x, y in zip(per, per[1:]) if y]
    return F, Lt, S, ratios


def score(F, Lt, S, ratios):
    allv = F + Lt + S
    return {"F div 19": sum(v % 19 == 0 for v in F), "Lt div 19": sum(v % 19 == 0 for v in Lt),
            "S div 19": sum(v % 19 == 0 for v in S), "F div 7": sum(v % 7 == 0 for v in F),
            "primes": sum(is_prime(int(v)) for v in allv),
            "Fibonacci": sum(int(v) in FIB for v in allv),
            "golden ratios (1%)": sum(abs(r - PHI) / PHI < 0.01 or abs(r - 1 / PHI) * PHI < 0.01 for r in ratios)}


ident = {c: c for c in MUQL}
Dres = {}
for cname, Cm in (("with basmala", C_with), ("without basmala", C_without)):
    F, Lt, S, ratios = totals(Cm, ident)
    real = score(F, Lt, S, ratios)
    nullsc = defaultdict(list)
    for _ in range(20_000):
        pick = rng.choice(28, 14, replace=False)
        sc = score(*totals(Cm, {c: L[j] for c, j in zip(MUQL, pick)}))
        for k, v in sc.items():
            nullsc[k].append(v)
    print(f"\nD [{cname}]")
    print("   opener totals F:", {o: int(v) for o, v in zip(FAMS, F)})
    print("   F mod 19      :", {o: int(v % 19) for o, v in zip(FAMS, F)})
    print("   letter totals Lt mod 19:", {c: f"{int(v)}%19={int(v % 19)}" for c, v in zip(MUQL, Lt)})
    Dres[cname] = {"F": {o: int(v) for o, v in zip(FAMS, F)}, "Lt": {c: int(v) for c, v in zip(MUQL, Lt)},
                   "S": {int(s): int(v) for s, v in zip(MUQ, S)}, "tests": {}}
    for k, v in real.items():
        nv = np.array(nullsc[k])
        p = (np.sum(nv >= v) + 1) / (len(nv) + 1)
        print(f"   {k:<20} real {v:>2}   random letters {nv.mean():5.2f} +/- {nv.std():.2f}   p = {p:.4f}")
        Dres[cname]["tests"][k] = {"real": int(v), "null_mean": float(nv.mean()), "p": float(p)}
    look = sorted(((binom_tail(14, sum(int(v) % m == 0 for v in F), 1 / m), m,
                    sum(int(v) % m == 0 for v in F)) for m in range(2, 61)))
    r19 = [i for i, x in enumerate(look) if x[1] == 19][0] + 1
    print(f"   divisors 2..60 ranked by surprise on F: best {[(m, h, round(p, 4)) for p, m, h in look[:5]]}; 19 ranks {r19} of 59")
    Dres[cname]["divisor_rank_of_19"] = r19
OUT["D"] = Dres

(ROOT / "decode" / "wave1_results.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float))
print("\nresults written to decode/wave1_results.json")
