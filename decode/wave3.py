#!/usr/bin/env python3
"""
decode/wave3.py - third wave (2026-12-09). Quran-only, seed 42. Declared before running:

  T1  19 on eight canonical transmissions (Hafs, Shu'ba, Warsh, Qalun, Duri, Susi,
      Bazzi, Qunbul), same counting rule as wave 2 (written skeleton, basmala counted).
  T2  Time. Traditional order of revelation (Tanzil metadata) as the clock:
      a) do the 29 sit in one window of time (scan, shuffled labels as chance)
      b) are same-opener surahs consecutive in revelation order
      c) do one-letter openers, and openers used only once, come first
      e) the same with a text-only clock (mean verse length)
      f) does the formula after the letters change with time
  T3  Opening types of all 114 surahs against time.
  T4  Rhyme: does the last letter-name of the opener rhyme with the verse ending
      that follows it, and with the surah's main rhyme.
  T5  Opener spelled inside the surah's own words.
  T6  Letters inside openers against mouth-position order (Sibawayh, Khalil).
  T7  Closing echo: do the last three verses return to the Book.
  T8  Vocabulary of each opener family against the other long surahs.
  T9  How well length, period, Book opening and time together pick the 29.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations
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
OUT = {}
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
FAMS = defaultdict(list)
for s, o in OPENER.items():
    FAMS[o].append(s)
FAMS["عسق"] = [42]
SLET = {s: (o + "عسق" if s == 42 else o) for s, o in OPENER.items()}
IN = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))
order = np.array([IN["meta"][str(i + 1)]["order"] for i in range(114)])
is_med = np.array([IN["meta"][str(i + 1)]["type"] == "Medinan" for i in range(114)])
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs])
pool = length >= length[is_muq].min()


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def words(text):
    return [w for w in (normalize_to_rasm(x) for x in text.split()) if w]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


def spearman(x, y):
    rk = lambda v: np.argsort(np.argsort(v, kind="stable"), kind="stable").astype(float)  # noqa: E731
    return float(np.corrcoef(rk(np.asarray(x)), rk(np.asarray(y)))[0, 1])


# =============================================================================
head("T1. THE NUMBER 19 ON EIGHT TRANSMISSIONS (written skeleton, basmala counted)")
# =============================================================================
SK = {c: c for c in L}
SK.update({"ة": "ه", "ى": "ي", "ے": "ي", "ئ": "ي", "ؤ": "و", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
BAS = Counter("بسماللهالرحمنالرحيم")
T1 = {}
names = list(IN["riwayat"])
print(f"{'':8}" + "".join(f"{o:>8}" for o in FAMS))
for nm in names:
    R = IN["riwayat"][nm]
    tot, tot0 = [], []
    for o, ss in FAMS.items():
        body = sum(n for s in ss for ch, n in R[str(s)].items() if SK.get(ch, "-") in o)
        tot0.append(body)
        tot.append(body + len(ss) * sum(BAS[c] for c in o))
    div = [o for o, v in zip(FAMS, tot) if v % 19 == 0]
    div0 = [o for o, v in zip(FAMS, tot0) if v % 19 == 0]
    print(f"{nm:<8}" + "".join(f"{str(v) + ('*' if v % 19 == 0 else ''):>8}" for v in tot))
    T1[nm] = {"totals": dict(zip(FAMS, tot)), "divisible": div, "divisible_no_basmala": div0,
              "verses": IN["verses"][nm]}
print()
for nm in names:
    print(f"   {nm:<8} verses {T1[nm]['verses']}   divisible by 19: {len(T1[nm]['divisible'])} {T1[nm]['divisible']}"
          f"   | without basmala: {T1[nm]['divisible_no_basmala']}")
OUT["T1"] = T1

# =============================================================================
head("T2. TIME: the order of revelation as the clock")
# =============================================================================
T2 = {}


def scan(x, nperm=20_000):
    """Best window of consecutive positions holding the most 1s; chance by shuffling x."""
    N, K = len(x), int(x.sum())
    tab = np.ones((N + 1, K + 2))
    for n in range(3, N):
        for k in range(0, min(n, K) + 1):
            tab[n, k] = hyper_tail(N, K, n, k)

    def best(mat):
        cs = np.concatenate([np.zeros((len(mat), 1), int), np.cumsum(mat, 1)], 1)
        b = np.ones(len(mat))
        arg = [None] * len(mat)
        for n in range(3, N):
            k = cs[:, n:] - cs[:, :-n]
            p = tab[n][k]
            m = p.min(1)
            if len(mat) == 1 and m[0] < b[0]:
                arg[0] = (int(p[0].argmin()), n)
            b = np.minimum(b, m)
        return b, arg[0]

    ob, where = best(x[None, :].astype(int))
    perm = np.array([rng.permutation(x) for _ in range(nperm)]).astype(int)
    nb, _ = best(perm)
    return ob[0], where, (np.sum(nb <= ob[0] * (1 + 1e-9)) + 1) / (nperm + 1)


by_time = np.argsort(order)                           # surah indices in revelation order
for label, idx in (("all 114 surahs", by_time), ("the 61 long surahs only", by_time[pool[by_time]])):
    x = is_muq[idx]
    p0, (a, n), pc = scan(x)
    inside = idx[a:a + n] + 1
    print(f"a) {label}: best window = revelation places {order[idx[a]]}-{order[idx[a + n - 1]]} "
          f"({n} surahs, {int(x[a:a + n].sum())} with letters); corrected p = {pc:.5f}")
    print(f"      without letters inside it: {[int(s) for s in inside if s not in OPENER]}")
    print(f"      with letters outside it:   {[int(s) for s in idx + 1 if s in OPENER and s not in inside]}")
    T2["window " + label] = {"from": int(order[idx[a]]), "to": int(order[idx[a + n - 1]]), "n": int(n),
                             "with_letters": int(x[a:a + n].sum()), "p": float(pc)}

mo = np.array([order[s - 1] for s in MUQ])
lab = np.array([OPENER[s] for s in MUQ])


def adj(lb, pos):
    o = np.argsort(pos)
    return int(sum(lb[o[i]] == lb[o[i + 1]] and pos[o[i + 1]] - pos[o[i]] == 1 for i in range(len(o) - 1)))


obs = adj(lab, mo)
nl = np.array([adj(rng.permutation(lab), mo) for _ in range(100_000)])
print(f"b) same-opener surahs revealed back to back: {obs} pairs; shuffled openers {nl.mean():.2f} (max {nl.max()}); "
      f"p = {(np.sum(nl >= obs) + 1) / (len(nl) + 1):.6f}   [in book order: {adj(lab, np.array(MUQ))}]")
T2["adjacent"] = {"revelation": obs, "book": adj(lab, np.array(MUQ)), "null": float(nl.mean())}
seq = sorted(MUQ, key=lambda s: order[s - 1])
print("   sequence by revelation:", "  ".join(f"{SLET[s]}({s})" for s in seq))

rank = {s: i + 1 for i, s in enumerate(seq)}
singles = [s for s in MUQ if len(SLET[s]) == 1]
rs = sum(rank[s] for s in singles)
exact = sum(sum(c) <= rs for c in combinations(range(1, 30), len(singles))) / math.comb(29, len(singles))
print(f"c) one-letter openers hold revelation ranks {sorted(rank[s] for s in singles)} of 29; exact p = {exact:.5f}")
once = np.array([len(FAMS[OPENER[s]]) == 1 for s in seq])
ranks = np.arange(1, 30)
ob = ranks[once].mean()
nl = np.array([ranks[rng.permutation(once)].mean() for _ in range(200_000)])
p_once = (np.sum(nl <= ob) + 1) / (len(nl) + 1)
print(f"   openers used once ({once.sum()} surahs) hold ranks {list(ranks[once])}; mean {ob:.1f} vs {ranks.mean():.1f}; p = {p_once:.5f}")
half = [len({OPENER[s] for s in seq[:14]}), len({OPENER[s] for s in seq[14:]})]
print(f"   distinct openers: first 14 by revelation = {half[0]}, last 15 = {half[1]}")
T2["singles"] = {"ranks": sorted(rank[s] for s in singles), "p": exact}
T2["once"] = {"ranks": [int(r) for r in ranks[once]], "p": float(p_once), "distinct_halves": half}

body_letters = np.array([sum(len("".join(words(a.raw))) for a in s.ayaat) for s in corpus.surahs])
mvl = body_letters / np.array([s.aya_count for s in corpus.surahs])
print(f"e) text-only clock (mean verse length) vs traditional order, all 114: rank correlation {spearman(mvl, order):+.2f}")
mm = np.array([mvl[s - 1] for s in MUQ])
ol = np.array([len(SLET[s]) for s in MUQ], float)
r = spearman(ol, mm)
nl = np.array([spearman(rng.permutation(ol), mm) for _ in range(20_000)])
print(f"   opener length vs mean verse length among the 29: {r:+.2f}, p = {(np.sum(nl >= r) + 1) / 20_001:.4f}")
mrank = {s: i + 1 for i, s in enumerate(sorted(MUQ, key=lambda s: mvl[s - 1]))}
rs2 = sum(mrank[s] for s in singles)
ex2 = sum(sum(c) <= rs2 for c in combinations(range(1, 30), 3)) / math.comb(29, 3)
print(f"   one-letter openers hold verse-length ranks {sorted(mrank[s] for s in singles)} of 29 (1 = shortest verses); exact p = {ex2:.4f}")
om = np.array([len(FAMS[OPENER[s]]) == 1 for s in sorted(MUQ, key=lambda s: mvl[s - 1])])
nl = np.array([ranks[rng.permutation(om)].mean() for _ in range(200_000)])
print(f"   openers used once hold verse-length ranks {list(ranks[om])}; p = {(np.sum(nl <= ranks[om].mean()) + 1) / (len(nl) + 1):.4f}")
T2["text_clock"] = {"corr_114": spearman(mvl, order), "opener_len_vs_mvl": r, "singles_ranks": sorted(mrank[s] for s in singles), "p_singles": ex2}


def after_letters(s):
    ay = corpus.by_index(s).ayaat
    if s == 42:
        return words(ay[2].raw), True, ay[2]
    w = words(ay[0].raw)[1:]
    return (w + words(ay[1].raw), False, ay[0]) if w else (words(ay[1].raw), True, ay[1])


def formula(s):
    w0 = after_letters(s)[0][0]
    if w0.startswith("وال"):
        return "oath"
    return {"تلك": "تلك ايات", "كتاب": "كتاب", "تنزيل": "تنزيل", "ذلك": "ذلك الكتاب"}.get(w0, "other")


ftype = {s: formula(s) for s in MUQ}
groups = defaultdict(list)
for s in seq:
    groups[ftype[s]].append(rank[s])


def between(lbl):
    g = defaultdict(list)
    for l_, r_ in zip(lbl, range(1, 30)):
        g[l_].append(r_)
    return sum(len(v) * (np.mean(v) - 15) ** 2 for v in g.values())


fl = [ftype[s] for s in seq]
ob = between(fl)
nl = np.array([between(list(rng.permutation(fl))) for _ in range(50_000)])
print(f"f) formula after the letters, by revelation rank: p = {(np.sum(nl >= ob) + 1) / (len(nl) + 1):.4f}")
for k, v in sorted(groups.items(), key=lambda kv: np.median(kv[1])):
    print(f"      {k:<12} ranks {v}   surahs {[s for s in seq if ftype[s] == k]}")
T2["formula"] = {k: v for k, v in groups.items()}
OUT["T2"] = T2

# =============================================================================
head("T3. OPENING TYPES OF ALL 114 SURAHS AGAINST TIME")
# =============================================================================


def opening_type(s):
    if s in OPENER:
        return "letters"
    ay = corpus.by_index(s).ayaat
    w = words(ay[1].raw if s == 1 else ay[0].raw) + ["", ""]
    w0, w1 = w[0], w[1]
    if w0.startswith("وال") or (w0 == "لا" and w1.startswith("اقسم")):
        return "oath"
    if w0 in {"الحمد", "تبارك", "سبحان", "سبح", "يسبح"}:
        return "praise"
    if w0 == "يا" or w0.startswith("ياايها"):
        return "call (O you ...)"
    if w0 in {"قل", "اقرا"}:
        return "command"
    if w0 == "اذا":
        return "when ..."
    if w0 in {"هل", "عم", "الم", "ارايت"}:
        return "question"
    return "statement"


typ = np.array([opening_type(i + 1) for i in range(114)])
T3 = {}
for t in sorted(set(typ), key=lambda t: np.median(order[typ == t])):
    m = typ == t
    q = np.percentile(order[m], [25, 50, 75])
    print(f"   {t:<18} n={m.sum():>2}  revelation place: median {q[1]:>5.1f} (middle half {q[0]:.0f}-{q[2]:.0f})  "
          f"median length {int(np.median(length[m])):>5}  Meccan {int((~is_med[m]).sum())}/{m.sum()}")
    T3[t] = {"n": int(m.sum()), "median_order": float(q[1]), "q1": float(q[0]), "q3": float(q[2]),
             "surahs": [int(i + 1) for i in np.where(m)[0]]}


def kw(lbl):
    return sum((lbl == t).sum() * (order[lbl == t].mean() - 57.5) ** 2 for t in set(lbl))


ob = kw(typ)
nl = np.array([kw(rng.permutation(typ)) for _ in range(20_000)])
print(f"   opening type depends on time: p = {(np.sum(nl >= ob) + 1) / (len(nl) + 1):.5f}")
mix = [s for s in MUQ if ftype[s] == "oath"]
print(f"   letters followed by an oath: {mix} -> revelation places {[int(order[s - 1]) for s in mix]}")
OUT["T3"] = T3

# =============================================================================
head("T4. RHYME: the opener's last letter-name against the verse endings")
# =============================================================================


def rclass(w):
    w = "".join(ch for ch in w if "ء" <= ch <= "ي" and ch != "ـ")
    if len(w) < 2 or w.endswith("وا"):
        return "other"
    last, prev = w[-1], w[-2]
    if last in "اى":
        return "A"
    if last in "نم" and prev in "يو":
        return "N"
    if prev in "اآ":
        return "AC"
    if prev in "يو":
        return "IC"
    return "other"


def last_word(a):
    t = [x for x in a.raw.split() if any("ء" <= ch <= "ي" for ch in x)]
    return t[-1]


NAMECLASS = {"م": "N", "ن": "N", "س": "N", "ر": "A", "ه": "A", "ص": "AC", "ق": "AC"}
allc = Counter(rclass(last_word(a)) for s in corpus.surahs for a in s.ayaat)
print("   verse endings in the whole text:", {k: f"{100 * v / sum(allc.values()):.0f}%" for k, v in allc.most_common()},
      "(N = -in/-un/-im, A = open -a, AC = a + consonant, IC = i/u + other consonant)")
oc, nxt, modal, own = [], [], [], []
for s in MUQ:
    _, own_verse, a = after_letters(s)
    oc.append(NAMECLASS[SLET[s][-1]])
    nxt.append(rclass(last_word(a)))
    modal.append(Counter(rclass(last_word(x)) for x in corpus.by_index(s).ayaat).most_common(1)[0][0])
    own.append(own_verse)
oc, nxt, modal, own = map(np.array, (oc, nxt, modal, own))
T4 = {}
for nm, tgt in (("the verse ending that follows the letters", nxt), ("the surah's main rhyme", modal)):
    ob = int((oc == tgt).sum())
    nl = np.array([(rng.permutation(oc) == tgt).sum() for _ in range(100_000)])
    p = (np.sum(nl >= ob) + 1) / (len(nl) + 1)
    print(f"   opener rhymes with {nm}: {ob} of 29; dealt at random {nl.mean():.1f}; p = {p:.4f}")
    T4[nm] = {"obs": ob, "null": float(nl.mean()), "p": float(p)}
print("   no rhyme with what follows:", [(s, SLET[s]) for s, a_, b_ in zip(MUQ, oc, nxt) if a_ != b_])
match = oc == nxt
a_, b_, c_, d_ = int((own & match).sum()), int((own & ~match).sum()), int((~own & match).sum()), int((~own & ~match).sum())
pf = hyper_tail(29, int(match.sum()), int(own.sum()), a_)
print(f"   letters counted as a verse of their own: rhyme {a_}, no rhyme {b_}; inside a longer verse: rhyme {c_}, no rhyme {d_}; p = {pf:.4f}")
T4["own_verse_table"] = [a_, b_, c_, d_, pf]
OUT["T4"] = T4

# =============================================================================
head("T5. OPENER SPELLED INSIDE THE SURAH'S OWN WORDS")
# =============================================================================
toks = [t for t in FAMS if len(t) > 1]
W = {s: [w for a in corpus.by_index(s).ayaat for w in words(a.raw)] for s in MUQ}
for s in MUQ:
    W[s] = W[s][2:] if s == 42 else W[s][1:]
X = np.array([[1000 * sum(t in w for w in W[s]) / len(W[s]) for t in toks] for s in MUQ])
keep = X.std(0) > 0
Z = (X[:, keep] - X[:, keep].mean(0)) / X[:, keep].std(0)
kt = [t for t, k in zip(toks, keep) if k]
M = np.array([[(t == OPENER[s]) or (s == 42 and t == "عسق") for t in kt] for s in MUQ], float)
G = Z @ M.T
ob = np.trace(G)
perms = np.argsort(rng.random((200_000, 29)), axis=1)
nl = G[np.arange(29), perms].sum(1)
print(f"   openers that occur inside words: {kt}; own-surah score {ob:+.2f}; dealt at random {nl.mean():+.2f} +/- {nl.std():.2f}; "
      f"p = {(np.sum(nl >= ob) + 1) / (len(nl) + 1):.4f}")
OUT["T5"] = {"obs": float(ob), "p": float((np.sum(nl >= ob) + 1) / (len(nl) + 1))}

# =============================================================================
head("T6. LETTERS INSIDE OPENERS AGAINST MOUTH-POSITION ORDER")
# =============================================================================
ORD = {"Sibawayh (throat to lips)": "اهعحغخكقضجشيلرنطدتصزسظذثفبمو",
       "Khalil (throat to lips)": "عحهخغقكجشضصسزطدتظذثرلنفبموايء"}
mi = {c: i for i, c in enumerate(MUQL)}
prs = sorted({(x, y) for t in FAMS for i, x in enumerate(t) for y in t[i + 1:]})
rk = np.argsort(rng.random((500_000, 14)), axis=1).argsort(axis=1)
ia, ib = np.array([mi[x] for x, _ in prs]), np.array([mi[y] for _, y in prs])
nlp = (rk[:, ia] < rk[:, ib]).sum(1)
nlp = np.maximum(nlp, len(prs) - nlp)
T6 = {}
for nm, o in ORD.items():
    pos = {c: i for i, c in enumerate(o)}
    ag = sum(pos[x] < pos[y] for x, y in prs)
    best = max(ag, len(prs) - ag)
    p = (np.sum(nlp >= best) + 1) / (len(nlp) + 1)
    print(f"   {nm:<28} {ag} of {len(prs)} pairs back-to-front ({len(prs) - ag} front-to-back); p (either direction) = {p:.3f}")
    T6[nm] = {"agree": ag, "p": float(p)}
OUT["T6"] = T6

# =============================================================================
head("T7. CLOSING ECHO: do the last three verses return to the Book?")
# =============================================================================
LISTS = {"same list as the opening test": ["كتاب", "قران", "الذكر", "تنزيل", "ايات"],
         "wider list (+ ذكر نزل وحي)": ["كتاب", "قران", "ذكر", "تنزيل", "ايات", "نزل", "وحي"]}
NOT_A_MATCH = {"وحيل"}    # corrected 2026-12-12: 34:54 و + حيل ("and a barrier was set") is not a word built on وحي
T7 = {}
for nm, stems in LISTS.items():
    hit = np.array([any(any(k in w for k in stems) for a in s.ayaat[-3:] for w in words(a.raw) if w not in NOT_A_MATCH)
                    for s in corpus.surahs])
    a_, n1 = int(hit[is_muq].sum()), 29
    b_, n0 = int(hit[pool & ~is_muq].sum()), int((pool & ~is_muq).sum())
    p = hyper_tail(n1 + n0, a_ + b_, n1, a_)
    print(f"   {nm:<32} with letters {a_}/{n1}; other long surahs {b_}/{n0}; p = {p:.4f}")
    T7[nm] = {"muq": a_, "other": b_, "n_other": n0, "p": p}
OUT["T7"] = T7

# =============================================================================
head("T8. VOCABULARY OF EACH OPENER FAMILY against the other long surahs")
# =============================================================================
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآا"))
lem = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if line.startswith("(") and "LEM:" in line:
        lem[int(line[1:].split(":")[0])][line.split("LEM:")[1].split("|")[0].strip()] += 1
P = [i + 1 for i in np.where(pool)[0]]
vocab = [w for w, n in Counter({w: sum(lem[s][w] for s in P) for s in P for w in lem[s]}).items()
         if n >= 20 and sum(lem[s][w] > 0 for s in P) >= 3]
XR = np.array([[1000 * lem[s][w] / sum(lem[s].values()) for w in vocab] for s in P])
mu, sd, N = XR.mean(0), XR.std(0, ddof=1), len(P)
FAMILIES = {"ط (طه طسم طس)": [20, 26, 27, 28], "الر": [10, 11, 12, 14, 15], "حم": list(range(40, 47)),
            "الم": [2, 3, 29, 30, 31, 32]}
T8 = {}
for nm, fam in FAMILIES.items():
    nf = len(fam)
    se = sd * math.sqrt((1 / nf) * (N - nf) / (N - 1))
    m = np.array([s in fam for s in P])
    z = (XR[m].mean(0) - mu) / se
    mx = np.array([np.abs((XR[rng.choice(N, nf, replace=False)].mean(0) - mu) / se).max() for _ in range(5_000)])
    top = np.argsort(-z)[:8]
    res = [("".join(BWF.get(c, "") for c in vocab[j]), round(float(XR[m, j].mean()), 2), round(float(XR[~m, j].mean()), 2),
            round(float(z[j]), 1), float((np.sum(mx >= abs(z[j])) + 1) / 5_001)) for j in top]
    print(f"   {nm}: (word, per 1000 in family, per 1000 elsewhere, z, corrected p)")
    for r_ in res:
        print("        ", r_[0], r_[1], r_[2], r_[3], f"{r_[4]:.3f}", "<-- survives" if r_[4] < 0.05 else "")
    T8[nm] = res
OUT["T8"] = T8

# =============================================================================
head("T9. HOW WELL DO SIMPLE FACTS PICK THE 29?")
# =============================================================================
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]


def opens_on_book(s):
    if s in OPENER:
        w = after_letters(s)[0]
    else:
        ay = corpus.by_index(s).ayaat
        w = words(ay[0].raw) + words(ay[1].raw)
    return any(any(k in x for k in BOOK) for x in w)


bk = np.array([opens_on_book(i + 1) for i in range(114)], float)
zl = (np.log(length) - np.log(length).mean()) / np.log(length).std()
zo = (order - order.mean()) / order.std()
y = is_muq.astype(float)


def fit(X, yy, lam=1.0):
    w = np.zeros(X.shape[1])
    pen = np.r_[0.0, np.ones(X.shape[1] - 1)]
    for _ in range(60):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        w -= np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + lam * np.diag(pen) + 1e-9 * np.eye(len(w)), X.T @ (p - yy) + lam * pen * w)
    return w


def loo_auc(cols):
    X = np.column_stack([np.ones(114)] + cols)
    sc = np.array([X[i] @ fit(np.delete(X, i, 0), np.delete(y, i)) for i in range(114)])
    r = np.argsort(np.argsort(sc)) + 1
    auc = (r[y == 1].sum() - 29 * 30 / 2) / (29 * 85)
    return auc, int(((sc > 0) == (y == 1)).sum())


T9 = {}
for nm, cols in (("length", [zl]), ("+ Meccan", [zl, (~is_med).astype(float)]),
                 ("+ opens on the Book", [zl, (~is_med).astype(float), bk]),
                 ("+ time of revelation", [zl, (~is_med).astype(float), bk, zo, zo ** 2])):
    auc, right = loo_auc(cols)
    print(f"   {nm:<24} separation (AUC, held-out) {auc:.3f}; surahs classed correctly {right} of 114")
    T9[nm] = {"auc": float(auc), "correct": right}
OUT["T9"] = T9

(ROOT / "decode" / "wave3_results.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float))
print("\nresults written to decode/wave3_results.json")
