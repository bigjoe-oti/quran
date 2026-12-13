#!/usr/bin/env python3
"""
decode/wave2.py - second wave (2026-12-09). Quran-only, seed 42. Declared before running:

  D2  The number 19 on the Uthmani spelling of the same text (Tanzil Uthmani 1.1).
      Primary convention fixed in advance = the written skeleton (rasm): every alif
      shape counts as alif, ta marbuta as ha, dotless ya as ya, hamza seats as
      their seat, small/superscript signs not counted. With and without basmala.
      Then all 96 spelling conventions, judged as best-of-96 against chance.
  E   Abjad number values of the openers (hisab al-jummal): 19, 7, primes,
      Fibonacci, and links to surah number / verse count / length.
  B1x Abjad order again without the alif-lam block, and counted per opener.
  F   Does a surah's text predict its opener? Three features, opener removed
      from the text first: letter rate, word-initial rate, root-initial rate.
  G   Does the opener go with a particular opening formula? Compared with the
      surah's closing and with its body.
  C3  A plain rule for the 29: long + Meccan + opens on the Book.
"""
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import (BASE_28, MUQATTAAT_LETTERS, MUQATTAAT_SURAHS,  # noqa: E402
                            load_corpus, normalize_to_rasm)

rng = np.random.default_rng(42)
corpus = load_corpus()
L = list(BASE_28)
MUQ = list(MUQATTAAT_SURAHS)
MUQL = list(MUQATTAAT_LETTERS)
tot = corpus.letter_totals()
OUT = {}
MEDINAN = {2, 3, 4, 5, 8, 9, 13, 22, 24, 33, 47, 48, 49, 55, 57, 58, 59, 60,
           61, 62, 63, 64, 65, 66, 76, 98, 99, 110}
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
FAMS = defaultdict(list)
for s, o in OPENER.items():
    FAMS[o].append(s)
FAMS["عسق"] = [42]
SLET = {s: (o + "عسق" if s == 42 else o) for s, o in OPENER.items()}
TOKENS = list(FAMS)
ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VAL = dict(zip(ABJAD, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90,
                       100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]))


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def binom_tail(n, k, p):
    return sum(math.comb(n, x) * p**x * (1 - p)**(n - x) for x in range(k, n + 1))


def is_prime(n):
    return n > 1 and all(n % q for q in range(2, int(n ** 0.5) + 1))


FIB = set()
a, b = 1, 2
while a < 10**7:
    FIB.add(a)
    a, b = b, a + b

# =============================================================================
head("D2. THE NUMBER 19 ON THE UTHMANI SPELLING")
# =============================================================================
U = json.load(open(ROOT / "decode/uthmani_counts.json", encoding="utf-8"))
GRID = {"basmala": [True, False], "hamza_alif": [True, False], "ta": [True, False],
        "maqsura": ["ي", "ا", None], "hamza_ya": [True, False], "dagger": [False, True]}
convs = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]


def mapper(cv):
    mp = {c: c for c in L}
    mp["ٱ"] = "ا"
    mp["ؤ"] = "و"
    if cv["hamza_alif"]:
        mp["أ"] = mp["إ"] = "ا"
    if cv["ta"]:
        mp["ة"] = "ه"
    if cv["maqsura"]:
        mp["ى"] = cv["maqsura"]
    if cv["hamza_ya"]:
        mp["ئ"] = "ي"
    if cv["dagger"]:
        mp["ٰ"] = "ا"
    return mp


def count(s, letters, cv, mp):
    t = sum(n for ch, n in U["body"][str(s)].items() if mp.get(ch, "-") in letters)
    if cv["basmala"]:
        t += sum(n for ch, n in U["basmala"][str(s)].items() if mp.get(ch, "-") in letters)
    return t


def fam_totals(cv):
    mp = mapper(cv)
    return [sum(count(s, o, cv, mp) for s in ss) for o, ss in FAMS.items()]


def letter_totals(cv):
    mp = mapper(cv)
    return {c: sum(count(s, c, cv, mp) for s in SLET if c in SLET[s]) for c in MUQL}


T = np.array([fam_totals(cv) for cv in convs])
hits = (T % 19 == 0).sum(1)
D2 = {}
for label, bas in (("written skeleton, with basmala", True), ("written skeleton, without basmala", False)):
    want = {"basmala": bas, "hamza_alif": True, "ta": True, "maqsura": "ي", "hamza_ya": True, "dagger": False}
    i = convs.index(want)
    div = [o for o, v in zip(FAMS, T[i]) if v % 19 == 0]
    lt = letter_totals(want)
    print(f"[{label}]")
    print("   opener totals:", {o: int(v) for o, v in zip(FAMS, T[i])})
    print(f"   divisible by 19: {len(div)} of 14 {div}   chance of that many or more = {binom_tail(14, len(div), 1 / 19):.3f}")
    print("   per-letter totals divisible by 19:", {c: v for c, v in lt.items() if v % 19 == 0},
          "| ص =", lt["ص"], "ق =", lt["ق"], "ن =", lt["ن"])
    look = sorted((binom_tail(14, int((T[i] % m == 0).sum()), 1 / m), m) for m in range(2, 61))
    r19 = [k for k, x in enumerate(look) if x[1] == 19][0] + 1
    print(f"   19 ranks {r19} of 59 divisors; the top three are {[m for _, m in look[:3]]}")
    D2[label] = {"totals": {o: int(v) for o, v in zip(FAMS, T[i])}, "divisible": div, "rank_of_19": r19,
                 "p": binom_tail(14, len(div), 1 / 19)}
best = int(hits.max())
NS = 200_000
mx = np.zeros(NS, int)
for k0 in range(0, NS, 10_000):
    sh = rng.integers(0, 19, (10_000, 1, T.shape[1]))
    mx[k0:k0 + 10_000] = ((T[None, :, :] + sh) % 19 == 0).sum(2).max(1)
p_best = (np.sum(mx >= best) + 1) / (NS + 1)
ever = {o: int((T[:, j] % 19 == 0).sum()) for j, o in enumerate(FAMS) if np.any(T[:, j] % 19 == 0)}
print(f"all {len(convs)} conventions: hits min {hits.min()}, median {int(np.median(hits))}, max {best} of 14; "
      f"chance that the best of {len(convs)} reaches {best}: {p_best:.3f}")
for i in np.where(hits == best)[0][:3]:
    print("   best:", {k: v for k, v in convs[i].items()}, "->", [o for o, v in zip(FAMS, T[i]) if v % 19 == 0])
print(f"   conventions (of {len(convs)}) under which each opener total is divisible:", ever)
D2["grid"] = {"n": len(convs), "max": best, "p_best": float(p_best), "ever": ever}
OUT["D2"] = D2

# =============================================================================
head("E. ABJAD NUMBER VALUES OF THE OPENERS")
# =============================================================================
length = np.array([s.char_count for s in corpus.surahs])
nverse = np.array([s.aya_count for s in corpus.surahs])


def jummal(mapping):
    v14 = [sum(VAL[mapping[c]] for c in o) for o in TOKENS]
    v29 = [sum(VAL[mapping[c]] for c in SLET[s]) for s in MUQ]
    return v14, v29, [sum(v14), sum(v29), sum(VAL[mapping[c]] for c in MUQL)]


def jscore(v14, v29, tots):
    return {"totals div 19": sum(t % 19 == 0 for t in tots), "openers div 19": sum(v % 19 == 0 for v in v14),
            "openers div 7": sum(v % 7 == 0 for v in v14), "openers prime": sum(is_prime(v) for v in v14),
            "Fibonacci (17 numbers)": sum(v in FIB for v in v14 + tots)}


v14, v29, tots = jummal({c: c for c in MUQL})
print("opener values:", dict(zip(TOKENS, v14)))
print(f"sum of the 14 openers {tots[0]}, sum over the 29 surahs {tots[1]}, sum of the 14 letters {tots[2]}")
real = jscore(v14, v29, tots)
null = defaultdict(list)
for _ in range(20_000):
    pick = rng.choice(28, 14, replace=False)
    for k, v in jscore(*jummal({c: L[j] for c, j in zip(MUQL, pick)})).items():
        null[k].append(v)
E = {"values": dict(zip(TOKENS, v14)), "totals": tots, "tests": {}}
for k, v in real.items():
    nv = np.array(null[k])
    p = (np.sum(nv >= v) + 1) / (len(nv) + 1)
    print(f"   {k:<24} real {v}   random letters {nv.mean():.2f}   p = {p:.3f}")
    E["tests"][k] = {"real": int(v), "null": float(nv.mean()), "p": float(p)}


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


v29 = np.array(v29, float)
for name, y in (("surah number", np.array(MUQ, float)), ("verse count", nverse[np.array(MUQ) - 1].astype(float)),
                ("length in letters", length[np.array(MUQ) - 1].astype(float))):
    r = spearman(v29, y)
    nl = np.array([spearman(rng.permutation(v29), y) for _ in range(20_000)])
    p = (np.sum(np.abs(nl) >= abs(r)) + 1) / 20_001
    print(f"   opener value vs {name:<18} rank correlation {r:+.2f}   p = {p:.3f}")
    E["tests"]["corr " + name] = {"r": r, "p": float(p)}
OUT["E"] = E

# =============================================================================
head("B1x. ABJAD ORDER, STRESS-TESTED")
# =============================================================================
mi = {c: i for i, c in enumerate(MUQL)}
pos = {c: i for i, c in enumerate(ABJAD)}
block = {"الم", "المص", "الر", "المر"}
ranks = np.argsort(rng.random((1_000_000, 14)), axis=1).argsort(axis=1)   # one random hidden order per row
B = {}
for label, toks in (("all openers", TOKENS), ("without the alif-lam openers", [t for t in TOKENS if t not in block])):
    prs = sorted({(x, y) for t in toks for i, x in enumerate(t) for y in t[i + 1:]})
    agree = sum(pos[x] < pos[y] for x, y in prs)
    ia = np.array([mi[x] if pos[x] < pos[y] else mi[y] for x, y in prs])
    ib = np.array([mi[y] if pos[x] < pos[y] else mi[x] for x, y in prs])
    nl = (ranks[:, ia] < ranks[:, ib]).sum(1)
    p = (np.sum(nl >= agree) + 1) / (len(nl) + 1)
    print(f"   {label:<30} {agree} of {len(prs)} pairs in abjad order   p = {p:.4f}")
    B[label] = {"agree": agree, "pairs": len(prs), "p": float(p)}
multi = [t for t in TOKENS if len(t) > 1]
full = sum(all(pos[x] < pos[y] for x, y in zip(t, t[1:])) for t in multi)
cnt = np.zeros(len(ranks), int)
for t in multi:                       # an opener is "sorted" if the hidden order agrees with abjad on all its letters
    idx = np.array([mi[c] for c in sorted(t, key=lambda c: pos[c])])
    cnt += np.all(np.diff(ranks[:, idx], axis=1) > 0, axis=1)
p = (np.sum(cnt >= full) + 1) / (len(cnt) + 1)
print(f"   openers fully in abjad order: {full} of {len(multi)}   p = {p:.4f}   "
      f"(not: {[t for t in multi if not all(pos[x] < pos[y] for x, y in zip(t, t[1:]))]})")
B["fully_sorted"] = {"n": full, "of": len(multi), "p": float(p)}
OUT["B1x"] = B

# =============================================================================
head("F. DOES A SURAH'S TEXT PREDICT ITS OPENER?")
# =============================================================================
# For each of the 29, text with the opener itself removed. Three rates per letter:
# share of all letters; share of words starting with it; share of roots starting with it.
# Statistic: sum over surahs of the standardised rates of that surah's own opener letters
# (standardised across the 29). Chance: the same with openers dealt to the 29 at random.
BW = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwy", "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"))
roots = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if line.startswith("(") and "ROOT:" in line:
        s = int(line[1:].split(":")[0])
        r = line.split("ROOT:")[1].split("|")[0].strip()
        if r and r[0] in BW:
            roots[s][BW[r[0]]] += 1


def words_wo_opener(s):
    ws = []
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = [normalize_to_rasm(x) for x in a.raw.split()]
        w = [x for x in w if x]
        if k == 0 or (s == 42 and k == 1):
            w = w[1:]                                   # drop the opener word itself
        ws += w
    return ws


feats = {"share of all letters": [], "share of word-initial letters": [], "share of root-initial letters": []}
for s in MUQ:
    ws = words_wo_opener(s)
    allc, ini = Counter("".join(ws)), Counter(w[0] for w in ws)
    feats["share of all letters"].append([allc[c] / sum(allc.values()) for c in MUQL])
    feats["share of word-initial letters"].append([ini[c] / sum(ini.values()) for c in MUQL])
    feats["share of root-initial letters"].append([roots[s][c] / sum(roots[s].values()) for c in MUQL])
M = np.array([[c in SLET[s] for c in MUQL] for s in MUQ], float)
perms = np.argsort(rng.random((200_000, 29)), axis=1)
F = {}
for name, X in feats.items():
    X = np.array(X)
    Z = (X - X.mean(0)) / X.std(0)
    G = Z @ M.T                                         # G[s, t]: surah s scored on surah t's opener
    obs = np.trace(G)
    nl = G[np.arange(29), perms].sum(1)
    p = (np.sum(nl >= obs) + 1) / (len(nl) + 1)
    contrib = sorted(((Z[i, j], MUQ[i], MUQL[j]) for i in range(29) for j in range(14) if M[i, j]), reverse=True)
    print(f"   {name:<32} own-opener score {obs:+.2f}   dealt at random {nl.mean():+.2f} +/- {nl.std():.2f}   p = {p:.4f}")
    print("        strongest:", [(f"S{s}", c, round(z, 1)) for z, s, c in contrib[:5]],
          "weakest:", [(f"S{s}", c, round(z, 1)) for z, s, c in contrib[-3:]])
    F[name] = {"obs": float(obs), "null_mean": float(nl.mean()), "null_sd": float(nl.std()), "p": float(p),
               "top": [(int(s), c, float(z)) for z, s, c in contrib[:5]]}
OUT["F"] = F

# =============================================================================
head("G. DOES THE OPENER GO WITH A PARTICULAR OPENING FORMULA?")
# =============================================================================


def wordset(text):
    return {w for w in (normalize_to_rasm(x) for x in text.split()) if w}


def opening(s):
    ay = corpus.by_index(s).ayaat
    last = 1 if s == 42 else 0
    rest = "" if s == 42 else " ".join(ay[0].raw.split()[1:])
    return wordset(rest + " " + ay[last + 1].raw)


def closing(s):
    return wordset(" ".join(a.raw for a in corpus.by_index(s).ayaat[-2:]))


def jac(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


lab = np.array([OPENER[s] for s in MUQ])
iu = np.triu_indices(29, 1)
G_out = {}
sims = {"opening words (after the letters)": np.array([[jac(opening(a), opening(b)) for b in MUQ] for a in MUQ]),
        "closing two verses": np.array([[jac(closing(a), closing(b)) for b in MUQ] for a in MUQ])}
idx = np.array(MUQ) - 1
for nm, f in (("body: word frequencies", "phase3/burrows_delta_words.npz"), ("body: meaning", "phase8/phase8a_semantic_distance.npz")):
    sims[nm] = -np.load(ROOT / "forensic" / f)["distance"].astype(float)[np.ix_(idx, idx)]
for nm, S in sims.items():
    def stat(lb):
        same = lb[iu[0]] == lb[iu[1]]
        return S[iu][same].mean() - S[iu][~same].mean()
    o = stat(lab)
    nl = np.array([stat(rng.permutation(lab)) for _ in range(20_000)])
    p = (np.sum(nl >= o) + 1) / (len(nl) + 1)
    same = lab[iu[0]] == lab[iu[1]]
    print(f"   {nm:<36} same opener {S[iu][same].mean():+.3f}  different {S[iu][~same].mean():+.3f}  "
          f"z = {(o - nl.mean()) / nl.std():+.2f}  p = {p:.4f}")
    G_out[nm] = {"same": float(S[iu][same].mean()), "diff": float(S[iu][~same].mean()), "p": float(p)}
adj = [(i, i + 1) for i in range(28) if MUQ[i + 1] == MUQ[i] + 1]       # neighbours in the book only
sa = np.array([lab[i] == lab[j] for i, j in adj])
So = sims["opening words (after the letters)"]
d = np.array([So[i, j] for i, j in adj])
o = d[sa].mean() - d[~sa].mean()
nl = np.array([d[q].mean() - d[~q].mean() for q in (rng.permutation(sa) for _ in range(20_000))])
p = (np.sum(nl >= o) + 1) / 20_001
print(f"   neighbours in the book only ({sa.sum()} same-opener, {(~sa).sum()} different): opening words "
      f"{d[sa].mean():.3f} vs {d[~sa].mean():.3f}  p = {p:.4f}")
G_out["neighbours only"] = {"same": float(d[sa].mean()), "diff": float(d[~sa].mean()), "p": float(p)}
OUT["G"] = G_out

# =============================================================================
head("C3. A PLAIN RULE FOR THE 29: long + Meccan + opens on the Book")
# =============================================================================
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]
is_muq = np.array([(i + 1) in MUQ for i in range(114)])
is_med = np.array([(i + 1) in MEDINAN for i in range(114)])
pool = length >= length[is_muq].min()


def opens_on_book(s):
    ay = corpus.by_index(s).ayaat
    if s in OPENER:
        last = 1 if s == 42 else 0
        text = ("" if s == 42 else " ".join(ay[0].raw.split()[1:])) + " " + ay[last + 1].raw
    else:
        text = ay[0].raw + " " + ay[1].raw
    return any(any(k in normalize_to_rasm(w) for k in BOOK) for w in text.split())


bk = np.array([opens_on_book(i + 1) for i in range(114)])
rule = pool & ~is_med & bk
print(f"   rule picks {rule.sum()} surahs: {int((rule & is_muq).sum())} carry letters, "
      f"{int((rule & ~is_muq).sum())} do not {[int(i + 1) for i in np.where(rule & ~is_muq)[0]]}")
print(f"   of the 29, the rule misses {[int(i + 1) for i in np.where(is_muq & ~rule)[0]]}")
for nm, g in (("long", pool), ("long + Meccan", pool & ~is_med), ("long + Meccan + Book opening", rule)):
    print(f"   {nm:<30} {int((g & is_muq).sum())} of {int(g.sum())} carry letters ({100 * (g & is_muq).sum() / g.sum():.0f}%)")
OUT["C3"] = {"picked": int(rule.sum()), "with_letters": int((rule & is_muq).sum()),
             "without": [int(i + 1) for i in np.where(rule & ~is_muq)[0]],
             "missed": [int(i + 1) for i in np.where(is_muq & ~rule)[0]]}

(ROOT / "decode" / "wave2_results.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float))
print("\nresults written to decode/wave2_results.json")
