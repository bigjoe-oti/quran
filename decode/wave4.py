#!/usr/bin/env python3
"""
decode/wave4.py - fourth wave (2026-12-09). Quran-only, seed 42. Declared before running:

  A  Every letter against every word: do the surahs sharing a letter share a word or a name
     (as the four ط surahs share Moses)? Compared inside the 29, corrected over all words,
     then over the 11 letter sets.
  B  Opening words: which surahs WITHOUT letters open most like the letter-surahs;
     is surah 39 inside the حم family; does the formula follow the opener beyond
     immediate neighbours; can the opening words predict the opener.
  C  Ring, general form: do the last three verses echo the first three (shared words,
     common particles removed), against windows from the surah's own middle.
  D  Where the Book is mentioned along the surah (ten equal parts).
  E  19 counted on undotted letter shapes instead of dotted letters.
  G  Word and verse totals per opener: any divisor from 2 to 60.
  H  The opener letters inside their own surah: clumping and front-loading.
  I  The opener letters at the start and at the end of verses.
  V  How fast the 14 letters are laid out over time.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_LETTERS, MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

rng = np.random.default_rng(42)
corpus = load_corpus()
L, MUQ, MUQL = list(BASE_28), list(MUQATTAAT_SURAHS), list(MUQATTAAT_LETTERS)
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
P61 = [int(i + 1) for i in np.where(pool)[0]]
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآا"))


def ar(b):
    return "".join(BWF.get(c, "") for c in b)


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def words(text):
    return [w for w in (normalize_to_rasm(x) for x in text.split()) if w]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


def binom_tail(n, k, p):
    return sum(math.comb(n, x) * p**x * (1 - p)**(n - x) for x in range(k, n + 1))


def verses(s):
    """Verses as word lists, opener tokens removed, empty verses dropped."""
    out = []
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = words(a.raw)
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            w = w[1:]
        if w:
            out.append(w)
    return out


V = {s: verses(s) for s in range(1, 115)}
lem = defaultdict(Counter)
vlem = defaultdict(lambda: defaultdict(list))
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if line.startswith("(") and "LEM:" in line:
        loc = line[1:line.index(")")].split(":")
        lm = line.split("LEM:")[1].split("|")[0].strip()
        lem[int(loc[0])][lm] += 1
        vlem[int(loc[0])][int(loc[1])].append(lm)

# =============================================================================
head("A. EVERY LETTER AGAINST EVERY WORD (inside the 29)")
# =============================================================================
tot29 = Counter()
for s in MUQ:
    tot29.update(lem[s])
vocab = [w for w, n in tot29.items() if n >= 15 and sum(lem[s][w] > 0 for s in MUQ) >= 3]
X = np.array([[1000 * lem[s][w] / sum(lem[s].values()) for w in vocab] for s in MUQ])
mu, sd, N = X.mean(0), X.std(0, ddof=1), 29
sets = {}
for c in MUQL:
    m = tuple(s for s in MUQ if c in SLET[s])
    if len(m) >= 2:
        sets.setdefault(m, []).append(c)
A = {}
print(f"   {len(vocab)} words tested against {len(sets)} letter sets; a result must beat both corrections")
for m, cs in sets.items():
    nf = len(m)
    se = sd * math.sqrt((1 / nf) * (N - nf) / (N - 1))
    mask = np.array([s in m for s in MUQ])
    z = (X[mask].mean(0) - mu) / se
    mx = np.array([np.abs((X[rng.choice(N, nf, replace=False)].mean(0) - mu) / se).max() for _ in range(5_000)])
    j = int(np.argmax(np.abs(z)))
    pc = (np.sum(mx >= abs(z[j])) + 1) / 5_001
    top = [(ar(vocab[k]), round(float(z[k]), 1)) for k in np.argsort(-np.abs(z))[:3]]
    flag = "  <-- survives both" if pc * len(sets) < 0.05 else ("  (survives the word correction only)" if pc < 0.05 else "")
    print(f"   letter {'/'.join(cs):<4} surahs {list(m)}: top {top}; corrected p {pc:.3f}{flag}")
    A["/".join(cs)] = {"surahs": list(m), "top": top, "p_words": float(pc), "p_both": float(min(1, pc * len(sets)))}
OUT["A"] = A

# =============================================================================
head("B. OPENING WORDS (first eight words after the letters, or from the start)")
# =============================================================================


def first8(s):
    return set([w for v in V[s] for w in v][:8])


def jac(a, b):
    return len(a & b) / len(a | b)


O8 = {s: first8(s) for s in range(1, 115)}
near = []
for s in range(1, 115):
    if s not in OPENER:
        best = max(MUQ, key=lambda t: jac(O8[s], O8[t]))
        near.append((jac(O8[s], O8[best]), s, best))
near.sort(reverse=True)
print("   surahs without letters whose opening is closest to a letter-surah opening:")
for j, s, b in near[:6]:
    print(f"        surah {s:>3} ~ surah {b} ({OPENER[b]}): overlap {j:.2f}")
hm = FAMS["حم"]
within = [jac(O8[a], O8[b]) for i, a in enumerate(hm) for b in hm[i + 1:]]
to39 = [jac(O8[39], O8[b]) for b in hm]
print(f"   surah 39 against the seven حم surahs: mean overlap {np.mean(to39):.2f}; the حم surahs among themselves {np.mean(within):.2f}; "
      f"each حم surah against the other six: {[round(float(np.mean([jac(O8[a], O8[b]) for b in hm if b != a])), 2) for a in hm]}")
allnon = sorted(((np.mean([jac(O8[s], O8[b]) for b in hm]), s) for s in range(1, 115) if s not in hm), reverse=True)
print(f"   of the 107 other surahs, closest to the حم family opening: {[(s, round(float(j), 2)) for j, s in allnon[:5]]}")
lab = np.array([OPENER[s] for s in MUQ])
S = np.array([[jac(O8[a], O8[b]) for b in MUQ] for a in MUQ])
iu = np.triu_indices(29, 1)
far = np.abs(np.array(MUQ)[iu[0]] - np.array(MUQ)[iu[1]]) >= 2


def stat(lb, mask):
    same = (lb[iu[0]] == lb[iu[1]]) & mask
    return S[iu][same].mean() - S[iu][~(lb[iu[0]] == lb[iu[1]]) & mask].mean()


B = {}
for nm, mask in (("all pairs", np.ones(len(far), bool)), ("pairs that are not immediate neighbours", far)):
    ob = stat(lab, mask)
    nl = np.array([stat(rng.permutation(lab), mask) for _ in range(20_000)])
    same = (lab[iu[0]] == lab[iu[1]]) & mask
    p = (np.sum(nl >= ob) + 1) / 20_001
    print(f"   {nm}: same opener {S[iu][same].mean():.3f} ({int(same.sum())} pairs) vs different {S[iu][~(lab[iu[0]] == lab[iu[1]]) & mask].mean():.3f}; p = {p:.5f}")
    B[nm] = {"same": float(S[iu][same].mean()), "p": float(p)}
cross = [(a, b) for a in (2, 3) for b in (29, 30, 31, 32)]
print(f"   الم across the two blocks (2, 3 against 29-32): mean overlap {np.mean([jac(O8[a], O8[b]) for a, b in cross]):.3f}; "
      f"best pair {max(cross, key=lambda p: jac(O8[p[0]], O8[p[1]]))}")
Sx = S.copy()
np.fill_diagonal(Sx, -1)


def nn_acc(lb):
    return int((lb[Sx.argmax(1)] == lb).sum())


ob = nn_acc(lab)
nl = np.array([nn_acc(rng.permutation(lab)) for _ in range(20_000)])
print(f"   opener guessed from the closest opening: right for {ob} of 29; with shuffled openers {nl.mean():.1f}; p = {(np.sum(nl >= ob) + 1) / 20_001:.5f}")
B["nn"] = {"right": ob, "null": float(nl.mean())}
OUT["B"] = B

# =============================================================================
head("C. RING, GENERAL FORM: do the last three verses echo the first three?")
# =============================================================================
allc = Counter()
for s in lem:
    allc.update(lem[s])
STOP = {w for w, _ in allc.most_common(30)}
C = {}
echo, zs = {}, {}
for s in P61:
    vs = [set(vlem[s][v]) - STOP for v in sorted(vlem[s])]
    vs = [v for v in vs if v or True]
    first = next(i for i, v in enumerate(vs) if v)
    op = set().union(*vs[first:first + 3])
    wins = [set().union(*vs[i:i + 3]) for i in range(first + 3, len(vs) - 5)]
    end = set().union(*vs[-3:])
    jm = np.array([jac(op, w) if (op | w) else 0 for w in wins])
    echo[s] = (jac(op, end), jm)
for nm, grp in (("with letters", [s for s in P61 if s in OPENER]), ("other long surahs", [s for s in P61 if s not in OPENER])):
    ob = sum(echo[s][0] for s in grp)
    sim = sum(rng.choice(echo[s][1], 50_000) for s in grp)
    p = (np.sum(sim >= ob) + 1) / 50_001
    above = sum(echo[s][0] > np.median(echo[s][1]) for s in grp)
    print(f"   {nm:<18} mean overlap first-last {ob / len(grp):.3f}; first against the surah's own middle {np.mean([echo[s][1].mean() for s in grp]):.3f}; "
          f"p = {p:.4f}; ending above its own middle in {above} of {len(grp)}")
    C[nm] = {"end": ob / len(grp), "middle": float(np.mean([echo[s][1].mean() for s in grp])), "p": float(p), "above": above}
d = np.array([echo[s][0] - echo[s][1].mean() for s in P61])
g = np.array([s in OPENER for s in P61])
ob = d[g].mean() - d[~g].mean()
nl = np.array([d[q].mean() - d[~q].mean() for q in (rng.permutation(g) for _ in range(20_000))])
print(f"   difference between the two groups: p = {(np.sum(nl >= ob) + 1) / 20_001:.4f}")
top = sorted(((echo[s][0] - echo[s][1].mean(), s) for s in P61), reverse=True)[:8]
print("   strongest echoes:", [(s, OPENER.get(s, "-"), round(float(x), 2)) for x, s in top])
OUT["C"] = C

# =============================================================================
head("D. WHERE THE BOOK IS MENTIONED ALONG THE SURAH (ten equal parts)")
# =============================================================================
prof = {}
for s in P61:
    h = np.array([any(any(k in w for k in BOOK) for w in v) for v in V[s]], float)
    b = np.minimum((np.arange(len(h)) * 10) // len(h), 9)
    prof[s] = np.array([h[b == k].mean() for k in range(10)])
D = {}
for nm, grp in (("with letters", [s for s in P61 if s in OPENER]), ("other long surahs", [s for s in P61 if s not in OPENER])):
    m = np.mean([prof[s] for s in grp], 0)
    print(f"   {nm:<18} share of verses naming the Book, part 1..10: {[round(float(x), 2) for x in m]}")
    D[nm] = [float(x) for x in m]
for nm, f in (("first part minus middle", lambda p: p[0] - p[1:9].mean()), ("last part minus middle", lambda p: p[9] - p[1:9].mean())):
    d = np.array([f(prof[s]) for s in P61])
    ob = d[g].mean() - d[~g].mean()
    nl = np.array([d[q].mean() - d[~q].mean() for q in (rng.permutation(g) for _ in range(20_000))])
    sgn = (np.sum((rng.choice([-1, 1], (20_000, int(g.sum()))) * d[g]).mean(1) >= d[g].mean()) + 1) / 20_001
    print(f"   {nm}: with letters {d[g].mean():+.3f}, others {d[~g].mean():+.3f}; group difference p = {(np.sum(nl >= ob) + 1) / 20_001:.4f}; "
          f"with letters against zero p = {sgn:.4f}")
    D[nm] = {"muq": float(d[g].mean()), "other": float(d[~g].mean())}
OUT["D"] = D

# =============================================================================
head("E. 19 COUNTED ON UNDOTTED LETTER SHAPES (Hafs, basmala counted)")
# =============================================================================
SK = {c: c for c in L}
SK.update({"ة": "ه", "ى": "ي", "ے": "ي", "ئ": "ي", "ؤ": "و", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
SHAPES = {"shapes, ن and ي kept apart": ["ا", "بتث", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق", "ك", "ل", "م", "ن", "ه", "و", "ي"],
          "shapes, ب ت ث ن ي as one tooth": ["ا", "بتثني", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق", "ك", "ل", "م", "ه", "و"]}
R = IN["riwayat"]["hafs"]
BAS = Counter("بسماللهالرحمنالرحيم")
E = {}
for nm, groups in SHAPES.items():
    cls = {c: g_ for g_ in groups for c in g_}
    tots = []
    for o, ss in FAMS.items():
        want = set("".join(cls[c] for c in o))
        tots.append(sum(n for s in ss for ch, n in R[str(s)].items() if SK.get(ch, "-") in want) + len(ss) * sum(BAS[c] for c in want))
    div = [o for o, v in zip(FAMS, tots) if v % 19 == 0]
    print(f"   {nm}: divisible by 19: {len(div)} of 14 {div}; chance of that many or more = {binom_tail(14, len(div), 1 / 19):.3f}")
    E[nm] = {"divisible": div}
OUT["E"] = E

# =============================================================================
head("G. WORD AND VERSE TOTALS PER OPENER: any divisor from 2 to 60")
# =============================================================================
TAB = {m: [binom_tail(14, k, 1 / m) for k in range(15)] for m in range(2, 61)}
nwords = {s: sum(len(words(a.raw)) for a in corpus.by_index(s).ayaat) for s in MUQ}
G = {}
for nm, f in (("words, basmala counted", lambda s: nwords[s] + 4), ("words, without basmala", lambda s: nwords[s]),
              ("verses", lambda s: corpus.by_index(s).aya_count)):
    T = np.array([sum(f(s) for s in ss) for ss in FAMS.values()])
    sc = sorted((TAB[m][int((T % m == 0).sum())], m, int((T % m == 0).sum())) for m in range(2, 61))
    Rn = T[None, :] + rng.integers(0, 10**6, (100_000, 14))
    best = np.ones(100_000)
    for m in range(2, 61):
        best = np.minimum(best, np.array(TAB[m])[(Rn % m == 0).sum(1)])
    p = (np.sum(best <= sc[0][0] * (1 + 1e-9)) + 1) / 100_001
    print(f"   {nm:<24} divisible by 19: {int((T % 19 == 0).sum())} of 14; best divisor {sc[0][1]} ({sc[0][2]} of 14); "
          f"chance some divisor does as well = {p:.3f}")
    G[nm] = {"n19": int((T % 19 == 0).sum()), "best": sc[0][1], "p": float(p)}
OUT["G"] = G

# =============================================================================
head("H / I. THE OPENER LETTERS INSIDE THEIR OWN SURAH")
# =============================================================================
M = np.array([[c in SLET[s] for c in MUQL] for s in MUQ], float)
perms = np.argsort(rng.random((200_000, 29)), axis=1)
feats = defaultdict(list)
for s in MUQ:
    stream = "".join(w for v in V[s] for w in v)
    nwin = len(stream) // 100
    cnt = np.array([[stream[i * 100:(i + 1) * 100].count(c) for c in MUQL] for i in range(nwin)], float)
    feats["clumping (variance / mean per 100 letters)"].append(cnt.var(0, ddof=1) / np.maximum(cnt.mean(0), 1e-9))
    idx = np.arange(nwin) - (nwin - 1) / 2
    feats["front-loading (falls along the surah)"].append(-np.array([np.corrcoef(idx, cnt[:, j])[0, 1] if cnt[:, j].std() > 0 else 0 for j in range(14)]))
    feats["share of verses starting with the letter"].append([np.mean([v[0][0] == c for v in V[s]]) for c in MUQL])
    feats["share of verses ending with the letter"].append([np.mean([v[-1][-1] == c for v in V[s]]) for c in MUQL])
HI = {}
for nm, Xf in feats.items():
    Xf = np.array(Xf)
    Z = (Xf - Xf.mean(0)) / np.where(Xf.std(0) > 0, Xf.std(0), 1)
    Gm = Z @ M.T
    ob = np.trace(Gm)
    nl = Gm[np.arange(29), perms].sum(1)
    p = (np.sum(nl >= ob) + 1) / (len(nl) + 1)
    contrib = sorted(((Z[i, j], MUQ[i], MUQL[j]) for i in range(29) for j in range(14) if M[i, j]), reverse=True)[:3]
    print(f"   {nm:<44} own score {ob:+.2f}; dealt at random {nl.mean():+.2f} +/- {nl.std():.2f}; p = {p:.4f}; "
          f"strongest {[(s, c, round(float(z), 1)) for z, s, c in contrib]}")
    HI[nm] = {"obs": float(ob), "sd": float(nl.std()), "p": float(p)}
OUT["HI"] = HI

# =============================================================================
head("V. HOW FAST THE 14 LETTERS ARE LAID OUT OVER TIME")
# =============================================================================
body = np.array([sum(len("".join(words(a.raw))) for a in s.ayaat) for s in corpus.surahs])
mvl = body / np.array([s.aya_count for s in corpus.surahs])


def curve(seq):
    seen, out = set(), []
    for s in seq:
        seen |= set(SLET[s])
        out.append(len(seen))
    return np.array(out)


Vv = {}
for nm, key in (("traditional order of revelation", lambda s: order[s - 1]), ("text-only clock (verse length)", lambda s: mvl[s - 1]),
                ("book order", lambda s: s)):
    seq = sorted(MUQ, key=key)
    c = curve(seq)
    nl = np.array([curve(list(rng.permutation(MUQ))).sum() for _ in range(50_000)])
    p = (np.sum(nl >= c.sum()) + 1) / 50_001
    intro = sum(1 for i in range(29) if (c[i] > (c[i - 1] if i else 0)))
    print(f"   {nm:<34} letters seen after 3, 7, 10 surahs: {c[2]}, {c[6]}, {c[9]}; all 14 after {int(np.argmax(c == 14)) + 1}; "
          f"faster than a random order: p = {p:.4f}")
    Vv[nm] = {"after7": int(c[6]), "all14_after": int(np.argmax(c == 14)) + 1, "p": float(p)}
OUT["V"] = Vv

(ROOT / "decode" / "wave4_results.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float))
print("\nresults written to decode/wave4_results.json")
