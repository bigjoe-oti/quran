#!/usr/bin/env python3
"""
decode/wave5.py - fifth wave (2026-12-11). Quran-only, seed 42. Declared before running:

  X  The opening on revelation, and the four that do not lean on the letters (3, 20, 29, 30).
     X1 A revelation word at the opening: narrow list (the one used since wave 2) and a wide
        list by root (book, recitation, sending down, inspiration, reminder, sign, criterion;
        with and without pen/writing), in the first 8 and the first 20 words. Letters against
        the other long surahs. The wide list was drawn up AFTER seeing which letter-surahs
        failed the narrow one, so it is reported next to the narrow one, never instead of it.
     X2 How the letters attach to what follows (wave-4 classes: oath, pointing word, bare
        noun, none) against time, on both clocks. Declared order: oath first, then the two
        bound classes, then none.
  Y  The label system. Ten families: four with a base opener and one variant member
     (الم+المص, الر+المر, طسم+طس, حم+حم عسق) and six single surahs. Chance for Y2-Y4:
     every way of handing the four base+variant patterns to the four families and the six
     single openers to the six single surahs (24 x 720 = 17,280, all of them, no sampling).
     Y1 One letter order for all 14 openers? Chance: letters shuffled inside each opener
        (naive), and shuffled per family with the family kept consistent (fair).
     Y2 Are the openers built from parts? Across different families, are surahs that share
        a letter more alike than surahs that share none: opening words, whole vocabulary,
        whole vocabulary with length and period taken out; any letter, and letters other
        than ا ل م. Six tests.
     Y3 Each letter against each root at the opening (the statement after the letters, and
        the first five verses), across families, corrected over every letter and root.
     Y4 The chain: do neighbouring surahs of different families share a letter, in book
        order and in the traditional order of revelation.
     Y5 Is the variant member the odd one of its family (six measures)? Chance: any member
        could have been the variant (7 x 6 x 3 x 7 = 882, all of them).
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
from quran_forensic import MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

rng = np.random.default_rng(42)
corpus = load_corpus()
MUQ = list(MUQATTAAT_SURAHS)
OUT = {}
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
SLET = {s: (o + "عسق" if s == 42 else o) for s, o in OPENER.items()}
IN = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))
order = np.array([IN["meta"][str(i + 1)]["order"] for i in range(114)])
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs])
pool = length >= length[is_muq].min()
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]
WIDE_ROOTS = {"ktb", "qrA", "nzl", "wHy", "*kr", "Ayy"}
PEN_ROOTS = {"qlm", "sTr"}
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآا"))
# wave-4 classes (decode/wave4b.py), copied as found there
CLASS = {**{s: "oath" for s in (36, 38, 43, 44, 50, 68)},
         **{s: "pointing word" for s in (2, 10, 12, 13, 15, 26, 27, 28, 31, 42)},
         **{s: "bare noun" for s in (7, 11, 14, 19, 32, 40, 41, 45, 46)},
         **{s: "none" for s in (3, 20, 29, 30)}}
FAMM = [([2, 3, 29, 30, 31, 32], 7), ([10, 11, 12, 14, 15], 13), ([26, 28], 27), ([40, 41, 43, 44, 45, 46], 42)]
MULTI = [("الم", "المص"), ("الر", "المر"), ("طسم", "طس"), ("حم", "حمعسق")]
SINGS, SINGP = [19, 20, 36, 38, 50, 68], ["كهيعص", "طه", "يس", "ص", "ق", "ن"]
FAMOF = {}
for f, (sib, var) in enumerate(FAMM):
    for s in sib + [var]:
        FAMOF[s] = f
for i, s in enumerate(SINGS):
    FAMOF[s] = 4 + i
fam = np.array([FAMOF[s] for s in MUQ])
ALPH = sorted(set("".join(SLET.values())))


def ar(b):
    return "".join(BWF.get(c, "") for c in b)


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def words(text):
    return [w for w in (normalize_to_rasm(x) for x in text.split()) if w]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


def avg_rank(x):
    x = np.asarray(x, float)
    o = np.argsort(x, kind="stable")
    r = np.empty(len(x))
    r[o] = np.arange(1, len(x) + 1)
    for v in np.unique(x):
        m = x == v
        r[m] = r[m].mean()
    return r


def spearman(x, y):
    return float(np.corrcoef(avg_rank(x), avg_rank(y))[0, 1])


def relabelings():
    """Every hand-out of the patterns to the families; the first one is the real one."""
    for pm in itertools.permutations(range(4)):
        multi = {}
        for f, (sib, var) in enumerate(FAMM):
            base, v = MULTI[pm[f]]
            multi.update({s: base for s in sib})
            multi[var] = v
        for ps in itertools.permutations(range(6)):
            lab = dict(multi)
            lab.update({s: SINGP[ps[i]] for i, s in enumerate(SINGS)})
            yield lab


def incidence(lab):
    return np.array([[c in lab[s] for c in ALPH] for s in MUQ], float)


# ---- text: verses as word lists (letters removed), and the morphology file ----------------
def verses(s):
    out = []
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = words(a.raw)
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            w = w[1:]
        if w:
            out.append(w)
    return out


V = {s: verses(s) for s in range(1, 115)}
FLAT = {s: [w for v in V[s] for w in v] for s in V}
nwords = np.array([len(FLAT[s]) for s in range(1, 115)])
vlen = np.array([np.mean([len(v) for v in V[s]]) for s in range(1, 115)])   # the text clock
Q = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {"roots": set(), "lem": None, "inl": False})))
lem = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, _form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    cell = Q[s][v][w]
    if "POS:INL" in feat:
        cell["inl"] = True
    for f in feat.split("|"):
        if f.startswith("ROOT:"):
            cell["roots"].add(f[5:])
        elif f.startswith("LEM:"):
            cell["lem"] = f[4:]
            lem[s][f[4:]] += 1


def qverses(s):
    """Verses after the letters as lists of words (each a dict), empty verses dropped."""
    out = []
    for v in sorted(Q[s]):
        ws = [Q[s][v][w] for w in sorted(Q[s][v]) if not Q[s][v][w]["inl"]]
        if ws:
            out.append(ws)
    return out


QV = {s: qverses(s) for s in range(1, 115)}
QFLAT = {s: [w for v in QV[s] for w in v] for s in QV}
own_verse = {s: all(c["inl"] for c in Q[s][1].values()) for s in MUQ}

# =============================================================================
head("X1. A REVELATION WORD AT THE OPENING")
# =============================================================================
def hit_narrow(s, n):
    return any(any(k in w for k in BOOK) for w in FLAT[s][:n])


def hit_wide(s, n, pen):
    roots = WIDE_ROOTS | (PEN_ROOTS if pen else set())
    return any((c["roots"] & roots) or c["lem"] == "furoqaAn" for c in QFLAT[s][:n])


longnon = [s for s in range(1, 115) if pool[s - 1] and s not in OPENER]
allnon = [s for s in range(1, 115) if s not in OPENER]
X1 = {}
for nm, fn in (("narrow list", hit_narrow), ("wide list, no pen", lambda s, n: hit_wide(s, n, False)),
               ("wide list with pen", lambda s, n: hit_wide(s, n, True))):
    for n in (8, 20):
        a = [s for s in MUQ if fn(s, n)]
        b = [s for s in longnon if fn(s, n)]
        c = [s for s in allnon if fn(s, n)]
        p = hyper_tail(len(MUQ) + len(longnon), len(a) + len(b), len(MUQ), len(a))
        miss = [s for s in MUQ if s not in a]
        print(f"   {nm:<19} first {n:>2} words: letters {len(a)} of 29; other long {len(b)} of {len(longnon)} {b}; "
              f"all others {len(c)} of 85; p (vs long) = {p:.2e}; letters without: {miss}")
        X1[f"{nm} {n}"] = {"letters": len(a), "long_other": b, "all_other": len(c), "p": p, "missing": miss}


def first_pos(s, pen=True):
    roots = WIDE_ROOTS | (PEN_ROOTS if pen else set())
    for i, c in enumerate(QFLAT[s]):
        if (c["roots"] & roots) or c["lem"] == "furoqaAn":
            return i + 1
    return len(QFLAT[s]) + 1


fp = {s: first_pos(s) for s in range(1, 115)}
print("   first revelation word (wide list), counted in words after the letters:")
print("        letters:", sorted(((fp[s], s) for s in MUQ))[:29])
print(f"        median: letters {np.median([fp[s] for s in MUQ]):.0f}; other long {np.median([fp[s] for s in longnon]):.0f}")
P61 = MUQ + longnon
r = avg_rank([fp[s] for s in P61])
g = np.array([s in OPENER for s in P61])
ob = r[g].mean()
nl = np.array([r[rng.permutation(g)].mean() for _ in range(20_000)])
print(f"        letters come to it earlier: mean rank {ob:.1f} of 61 against {nl.mean():.1f}; p = {(np.sum(nl <= ob) + 1) / 20_001:.5f}")
X1["first_pos"] = {str(s): fp[s] for s in MUQ}
OUT["X1"] = X1

# =============================================================================
head("X2. HOW THE LETTERS ATTACH TO WHAT FOLLOWS, AGAINST TIME")
# =============================================================================
code = {"oath": 0, "pointing word": 1, "bare noun": 1, "none": 2}
ordm = np.array([order[s - 1] for s in MUQ], float)
vlm = np.array([vlen[s - 1] for s in MUQ])
cc = np.array([code[CLASS[s]] for s in MUQ], float)
X2 = {}
print(f"   {'surah':>5} {'opener':<7} {'class':<14} {'own verse':<10} {'revealed':>8} {'verse len':>9} {'first rev. word':>15}")
for s in sorted(MUQ, key=lambda t: (code[CLASS[t]], order[t - 1])):
    print(f"   {s:>5} {OPENER[s]:<7} {CLASS[s]:<14} {'yes' if own_verse[s] else 'no':<10} {order[s - 1]:>8} {vlen[s - 1]:>9.1f} {fp[s]:>15}")
for nm, clock in (("traditional order", ordm), ("text clock (verse length)", vlm)):
    ob = spearman(cc, clock)
    nl = np.array([spearman(rng.permutation(cc), clock) for _ in range(20_000)])
    p = (np.sum(nl >= ob) + 1) / 20_001
    med = {k: float(np.median(clock[[CLASS[s] == k for s in MUQ]])) for k in ("oath", "pointing word", "bare noun", "none")}
    print(f"   {nm:<26} trend oath -> bound -> none: rank correlation {ob:+.2f}, p = {p:.5f}; medians {med}")
    X2[nm] = {"rho": ob, "p": float(p), "medians": med}
for nm, clock in (("traditional order", ordm), ("text clock (verse length)", vlm)):
    m = np.array([CLASS[s] != "oath" for s in MUQ])
    ob = spearman(cc[m], clock[m])
    nl = np.array([spearman(rng.permutation(cc[m]), clock[m]) for _ in range(20_000)])
    print(f"   {nm:<26} without the oath class (bound against none only): {ob:+.2f}, p = {(np.sum(nl >= ob) + 1) / 20_001:.5f}")
    X2[nm + " no oath"] = {"rho": ob, "p": float((np.sum(nl >= ob) + 1) / 20_001)}
ov = np.array([own_verse[s] for s in MUQ])
print(f"   letters as their own verse: none-class {int(ov[cc == 2].sum())} of 4; the other 25: {int(ov[cc < 2].sum())}; "
      f"p = {hyper_tail(29, int(ov.sum()), 4, int(ov[cc == 2].sum())):.3f}")
OUT["X2"] = X2

# =============================================================================
head("Y1. ONE LETTER ORDER FOR ALL 14 OPENERS?")
# =============================================================================
OPEN14 = ["الم", "المص", "الر", "المر", "كهيعص", "طه", "طسم", "طس", "يس", "ص", "حم", "عسق", "ق", "ن"]


def acyclic(strings):
    after = defaultdict(set)
    for st in strings:
        for i, a in enumerate(st):
            after[a].update(st[i + 1:])
    letters = set("".join(strings))
    indeg = {c: 0 for c in letters}
    for a in after:
        for b in after[a]:
            indeg[b] += 1
    free = [c for c in letters if indeg[c] == 0]
    seen = []
    while free:
        c = free.pop()
        seen.append(c)
        for b in after[c]:
            indeg[b] -= 1
            if indeg[b] == 0:
                free.append(b)
    return len(seen) == len(letters), after


ok, after = acyclic(OPEN14)
idx = {c: i for i, c in enumerate(ALPH)}
pred = [0] * 14
for a in after:
    for b in after[a]:
        pred[idx[b]] |= 1 << idx[a]
ways = [0] * (1 << 14)
ways[0] = 1
for mask in range(1 << 14):
    if ways[mask]:
        for j in range(14):
            if not mask >> j & 1 and pred[j] & ~mask == 0:
                ways[mask | 1 << j] += ways[mask]
n_ext = ways[-1]
naive = np.mean([acyclic(["".join(rng.permutation(list(o))) for o in OPEN14])[0] for _ in range(20_000)])


def fair_draw():
    o1 = {c: i for i, c in enumerate(rng.permutation(list("المصر")))}
    o2 = {c: i for i, c in enumerate(rng.permutation(list("طسم")))}
    out = ["".join(sorted(o, key=o1.get)) for o in ("الم", "المص", "الر", "المر")]
    out += ["".join(sorted(o, key=o2.get)) for o in ("طسم", "طس")]
    out += ["".join(rng.permutation(list(o))) for o in ("كهيعص", "طه", "يس", "حم", "عسق")]
    return out


fair = np.mean([acyclic(fair_draw())[0] for _ in range(20_000)])
print(f"   one order fits all 14 openers: {ok}; orders of the 14 letters that fit: {n_ext:,} of {math.factorial(14):,} "
      f"({n_ext / math.factorial(14):.2e})")
print(f"   chance of that with letters shuffled inside each opener (naive): {naive:.5f}")
print(f"   chance with each family kept consistent and only the families shuffled against each other (fair): {fair:.4f}")
OUT["Y1"] = {"fits": bool(ok), "orders": n_ext, "naive": float(naive), "fair": float(fair)}

# =============================================================================
head("Y2. ARE THE OPENERS BUILT FROM PARTS? (shared letters across families)")
# =============================================================================
def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


allc = Counter()
for s in lem:
    allc.update(lem[s])
STOP = {w for w, _ in allc.most_common(30)}
vocab = sorted({w for s in MUQ for w in lem[s]} - STOP)
P = np.array([[lem[s][w] for w in vocab] for s in MUQ], float)
P = np.sqrt(P / P.sum(1, keepdims=True))
P /= np.linalg.norm(P, axis=1, keepdims=True)
S_open = np.array([[jac(set(FLAT[a][:8]), set(FLAT[b][:8])) for b in MUQ] for a in MUQ])
S_whole = P @ P.T
iu = np.triu_indices(29, 1)
clock_rank = avg_rank(vlen)[[s - 1 for s in MUQ]]
lw = np.log(nwords[[s - 1 for s in MUQ]])
D = np.column_stack([np.ones(len(iu[0])), np.abs(clock_rank[iu[0]] - clock_rank[iu[1]]), np.abs(lw[iu[0]] - lw[iu[1]])])
beta, *_ = np.linalg.lstsq(D, S_whole[iu], rcond=None)
S_res = np.zeros((29, 29))
S_res[iu] = S_whole[iu] - D @ beta
S_res = S_res + S_res.T
cross = fam[iu[0]] != fam[iu[1]]
rare = np.array([c not in "الم" for c in ALPH])
SIMS = {"opening words": S_open[iu][cross], "whole vocabulary": S_whole[iu][cross], "whole vocabulary, length and period out": S_res[iu][cross]}


def share_vectors(M):
    return ((M @ M.T) > 0)[iu][cross], ((M[:, rare] @ M[:, rare].T) > 0)[iu][cross]


LABS = list(relabelings())
assert all(LABS[0][s] == SLET[s] for s in MUQ) and len(LABS) == 17_280
INC = [incidence(lb) for lb in LABS]
T = np.zeros((len(LABS), 6))
for k, M in enumerate(INC):
    for j, sh in enumerate(share_vectors(M)):
        for i, sv in enumerate(SIMS.values()):
            T[k, 2 * i + j] = sv[sh].mean() - sv[~sh].mean()
Y2 = {}
sh_any, sh_rare = share_vectors(INC[0])
print(f"   pairs of surahs from different families: {int(cross.sum())}; sharing a letter {int(sh_any.sum())}; sharing a letter other than ا ل م {int(sh_rare.sum())}")
for i, nm in enumerate(SIMS):
    for j, (sn, sh) in enumerate((("any letter", sh_any), ("letter other than ا ل م", sh_rare))):
        col = 2 * i + j
        p = float(np.mean(T[:, col] >= T[0, col] - 1e-12))
        print(f"   {nm:<40} {sn:<24} sharing {SIMS[nm][sh].mean():+.4f} vs not {SIMS[nm][~sh].mean():+.4f}; p = {p:.4f}; x6 = {min(1, 6 * p):.3f}")
        Y2[f"{nm} | {sn}"] = {"share": float(SIMS[nm][sh].mean()), "not": float(SIMS[nm][~sh].mean()), "p": p}
print("   the variant members against the surahs that carry their extra letter (whole vocabulary, length and period out):")
ix = {s: i for i, s in enumerate(MUQ)}
for var, sib, donors, what in ((7, FAMM[0][0], [38, 19], "ص"), (13, FAMM[1][0], FAMM[0][0] + [7], "م (the الم family)"),
                               (42, FAMM[3][0], [19, 26, 27, 28, 36, 50], "ع س ق")):
    vals = {m: float(np.mean([S_res[ix[m], ix[d]] for d in donors])) for m in [var] + sib}
    rank = 1 + sum(v > vals[var] for v in vals.values())
    print(f"        surah {var} toward {what}: {vals[var]:+.4f}; its sisters {np.mean([vals[m] for m in sib]):+.4f}; rank {rank} of {len(vals)}")
    Y2[f"variant {var}"] = {"value": vals[var], "sisters": float(np.mean([vals[m] for m in sib])), "rank": rank, "of": len(vals)}
OUT["Y2"] = Y2

# =============================================================================
head("Y3. EACH LETTER AGAINST EACH ROOT AT THE OPENING (across families)")
# =============================================================================
def stmt_roots(s):
    return set().union(*[c["roots"] for c in QV[s][0]])


def five_roots(s):
    return set().union(*[c["roots"] for v in QV[s][:5] for c in v])


cells_X, cells_name = [], []
for wn, fn, need in (("statement", stmt_roots, 2), ("five verses", five_roots, 3)):
    R = {s: fn(s) for s in MUQ}
    cnt = Counter(r for s in MUQ for r in R[s])
    for r, n in sorted(cnt.items()):
        if need <= n <= 26:
            cells_X.append([r in R[s] for s in MUQ])
            cells_name.append((wn, r))
Xr = np.array(cells_X, float).T                      # 29 x roots
LET = [c for c in ALPH if len({FAMOF[s] for s in MUQ if c in SLET[s]}) >= 2]
li = [ALPH.index(c) for c in LET]
F = np.array([[fam[i] == f for f in range(10)] for i in range(29)], float)   # 29 x 10


def letter_weights(M):
    """29 x letters weight matrix: family-weighted mean among carriers minus among the rest."""
    W = np.zeros((29, len(li)))
    for j, a in enumerate(li):
        for sign, c in ((1, M[:, a]), (-1, 1 - M[:, a])):
            per_fam = c @ F
            nf = (per_fam > 0).sum()
            W[:, j] += sign * c / (F @ np.where(per_fam > 0, per_fam, 1)) / nf
    return W


TT = np.zeros((len(LABS), len(li) * Xr.shape[1]), np.float32)
for k, M in enumerate(INC):
    TT[k] = (letter_weights(M).T @ Xr).ravel()
PP = np.empty_like(TT)
for c in range(TT.shape[1]):
    col = TT[:, c]
    PP[:, c] = (len(col) - np.searchsorted(np.sort(col), col - 1e-6, side="left")) / len(col)
minp = PP.min(1)
best = np.argsort(PP[0])[:8]
print(f"   {len(LET)} letters carried by two or more families ({' '.join(LET)}); {Xr.shape[1]} roots; {TT.shape[1]} pairs tested")
Y3 = {"top": []}
for b in best:
    l, r = divmod(int(b), Xr.shape[1])
    car = [s for s in MUQ if LET[l] in SLET[s]]
    has = [s for s in MUQ if Xr[ix[s], r]]
    print(f"        {LET[l]} with root {ar(cells_name[r][1])} ({cells_name[r][0]}): root in {[s for s in car if s in has]} of the carriers {car}; "
          f"elsewhere in {[s for s in has if s not in car]}; p alone {PP[0, b]:.4f}")
    Y3["top"].append({"letter": LET[l], "root": ar(cells_name[r][1]), "window": cells_name[r][0], "p": float(PP[0, b])})
pc = float(np.mean(minp <= minp[0] + 1e-9))
print(f"   best pair after correction over all letters and roots: p = {pc:.3f}")
Y3["corrected_p"] = pc
OUT["Y3"] = Y3

# =============================================================================
head("Y4. THE CHAIN: do neighbouring surahs of different families share a letter?")
# =============================================================================
Y4 = {}
for nm, seq in (("book order", sorted(MUQ)), ("traditional order of revelation", sorted(MUQ, key=lambda s: order[s - 1]))):
    pairs = [(ix[a], ix[b]) for a, b in zip(seq, seq[1:]) if FAMOF[a] != FAMOF[b]]
    pa, pb = np.array(pairs).T
    cnt = np.array([int(((M[pa] * M[pb]).sum(1) > 0).sum()) for M in INC])
    p = float(np.mean(cnt >= cnt[0]))
    links = [(seq_a, seq_b) for seq_a, seq_b in zip(seq, seq[1:]) if FAMOF[seq_a] != FAMOF[seq_b] and set(SLET[seq_a]) & set(SLET[seq_b])]
    print(f"   {nm:<32} {cnt[0]} of {len(pairs)} family changes keep a letter (chance {cnt.mean():.2f}); p = {p:.4f}; linked: {links}")
    Y4[nm] = {"linked": int(cnt[0]), "of": len(pairs), "null": float(cnt.mean()), "p": p}
OUT["Y4"] = Y4

# =============================================================================
head("Y5. IS THE VARIANT MEMBER THE ODD ONE OF ITS FAMILY?")
# =============================================================================
MEAS = {
    "verses": {s: len(V[s]) for s in MUQ},
    "words": {s: len(FLAT[s]) for s in MUQ},
    "verse length": {s: float(vlen[s - 1]) for s in MUQ},
    "place in the traditional order": {s: float(order[s - 1]) for s in MUQ},
}
Y5 = {}
members = [sib + [var] for sib, var in FAMM]


def oddness(val, mem):
    """How far each member sits from the median of its sisters, as a rank share (1 = the oddest)."""
    d = {m: abs(val[m] - np.median([val[x] for x in mem if x != m])) for m in mem}
    r = avg_rank([d[m] for m in mem])
    return {m: r[i] / len(mem) for i, m in enumerate(mem)}


def unlike(Smat, mem):
    """Mean likeness to the sisters, turned into an oddness rank share (1 = least like them)."""
    d = {m: -np.mean([Smat[ix[m], ix[x]] for x in mem if x != m]) for m in mem}
    r = avg_rank([d[m] for m in mem])
    return {m: r[i] / len(mem) for i, m in enumerate(mem)}


tables = {nm: [oddness(val, mem) for mem in members] for nm, val in MEAS.items()}
tables["opening unlike the sisters"] = [unlike(S_open, mem) for mem in members]
tables["vocabulary unlike the sisters"] = [unlike(S_whole, mem) for mem in members]
for nm, tb in tables.items():
    ob = sum(tb[f][FAMM[f][1]] for f in range(4))
    allc_ = [sum(tb[f][pick[f]] for f in range(4)) for pick in itertools.product(*members)]
    p = float(np.mean(np.array(allc_) >= ob - 1e-12))
    print(f"   {nm:<32} variant's oddness (1 = the oddest) per family {[round(tb[f][FAMM[f][1]], 2) for f in range(4)]}; p = {p:.3f}; x6 = {min(1, 6 * p):.2f}")
    Y5[nm] = {"per_family": [float(tb[f][FAMM[f][1]]) for f in range(4)], "p": p}
OUT["Y5"] = Y5

json.dump(OUT, open(ROOT / "decode/wave5_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\nsaved decode/wave5_results.json")
