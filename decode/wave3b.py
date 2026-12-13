#!/usr/bin/env python3
"""decode/wave3b.py - attempts to knock down the wave-3 findings (2026-12-09), seed 42.
 K2 rank correlations redone with tied ranks averaged
 K3 closing echo: Meccan only; against each surah's own base rate; which surahs
 K4 Moses in the four ط surahs: ranks among the 61 long surahs
 K5 one-letter openers and the oath
 K6 rhyme table, surah by surah
 K7 same-opener surahs on the text-only clock
 K8 does the traditional revelation list copy the book order?"""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402
rng = np.random.default_rng(42); corpus = load_corpus(); MUQ = list(MUQATTAAT_SURAHS)
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر", 14: "الر", 15: "الر",
          19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم", 29: "الم", 30: "الم", 31: "الم", 32: "الم",
          36: "يس", 38: "ص", 40: "حم", 41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
SLET = {s: (o + "عسق" if s == 42 else o) for s, o in OPENER.items()}
IN = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))
order = np.array([IN["meta"][str(i + 1)]["order"] for i in range(114)])
is_med = np.array([IN["meta"][str(i + 1)]["type"] == "Medinan" for i in range(114)])
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs]); pool = length >= length[is_muq].min()
words = lambda t: [w for w in (normalize_to_rasm(x) for x in t.split()) if w]  # noqa: E731
def avg_rank(v):
    v = np.asarray(v, float); o = np.argsort(v, kind="stable"); r = np.empty(len(v)); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    return r
def sp(x, y): return float(np.corrcoef(avg_rank(x), avg_rank(y))[0, 1])
def perm_p(x, y, n=50_000, two=True):
    r = sp(x, y); ry = avg_rank(y); rx = avg_rank(x)
    nl = np.array([np.corrcoef(rng.permutation(rx), ry)[0, 1] for _ in range(n)])
    return r, (np.sum((np.abs(nl) >= abs(r)) if two else (nl >= r)) + 1) / (n + 1)
def hyper_tail(N, K, n, k): return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)

print("K2 rank correlations with tied ranks averaged")
body = np.array([sum(len("".join(words(a.raw))) for a in s.ayaat) for s in corpus.surahs])
mvl = body / np.array([s.aya_count for s in corpus.surahs])
ol = [len(SLET[s]) for s in MUQ]; mo = [order[s - 1] for s in MUQ]; mm = [mvl[s - 1] for s in MUQ]
print("   opener length vs revelation place (29):  r = %+.2f  p = %.4f" % perm_p(ol, mo))
print("   opener length vs mean verse length (29): r = %+.2f  p = %.4f" % perm_p(ol, mm))
ABJ = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,900,1000]))
val = [sum(ABJ[c] for c in SLET[s]) for s in MUQ]
print("   opener number-value vs surah number (29): r = %+.2f  p = %.4f" % perm_p(val, MUQ))
print("   opener number-value vs revelation place (29): r = %+.2f  p = %.4f" % perm_p(val, mo))
print("   mean verse length vs revelation place (114): r = %+.2f" % sp(mvl, order))

print("\nK3 closing echo (last three verses return to the Book)")
for nm, stems in (("same list", ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]), ("wider list", ["كتاب", "قران", "ذكر", "تنزيل", "ايات", "نزل", "وحي"])):
    end, base = np.zeros(114), np.zeros(114)
    for i, s in enumerate(corpus.surahs):
        h = np.array([any(any(k in w for k in stems) for w in words(a.raw)) for a in s.ayaat])
        win = np.array([h[j:j + 3].any() for j in range(len(h) - 2)]) if len(h) >= 3 else np.array([h.any()])
        end[i], base[i] = win[-1], win[:-1].mean() if len(win) > 1 else win.mean()
    mec = ~is_med
    a, n1, b, n0 = int(end[is_muq & mec].sum()), int((is_muq & mec).sum()), int(end[pool & ~is_muq & mec].sum()), int((pool & ~is_muq & mec).sum())
    print(f"   [{nm}] Meccan only: with letters {a}/{n1}; other long Meccan {b}/{n0}; p = {hyper_tail(n1 + n0, a + b, n1, a):.4f}")
    for lab, m in (("with letters", is_muq), ("other long surahs", pool & ~is_muq)):
        sim = (rng.random((200_000, int(m.sum()))) < base[m]).sum(1)
        print(f"        {lab:<18} endings that return to the Book: {int(end[m].sum())} of {int(m.sum())}; expected from the surah's own body {base[m].sum():.1f}; "
              f"p = {(np.sum(sim >= end[m].sum()) + 1) / 200_001:.4f}")
    if nm == "same list":
        print("        with letters, yes:", [s for s in MUQ if end[s - 1]], " no:", [s for s in MUQ if not end[s - 1]])
        print("        other long surahs, yes:", [int(i + 1) for i in np.where(pool & ~is_muq & (end > 0))[0]])

print("\nK4 Moses in the four ط surahs (rate per 1000 words; rank among the 61 long surahs)")
lem = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if line.startswith("(") and "LEM:" in line:
        lem[int(line[1:].split(":")[0])][line.split("LEM:")[1].split("|")[0].strip()] += 1
P = [int(i + 1) for i in np.where(pool)[0]]
rate = {s: 1000 * lem[s]["muwsaY`"] / sum(lem[s].values()) for s in P}
if not any(rate.values()):
    key = [k for k in lem[20] if k.startswith("muws")]; print("   lemma key:", key)
    rate = {s: 1000 * lem[s][key[0]] / sum(lem[s].values()) for s in P}
top = sorted(P, key=lambda s: -rate[s])
print("   top 8:", [(s, round(rate[s], 1), OPENER.get(s, "-")) for s in top[:8]])
print("   ranks of 20, 26, 27, 28:", [top.index(s) + 1 for s in (20, 26, 27, 28)])
tk = [(s, OPENER[s]) for s in top[:12] if s in OPENER]
print("   surahs with ط among the 29:", [s for s in MUQ if "ط" in SLET[s]], "| with letters in the Moses top 12:", tk)

print("\nK5 one-letter openers and the oath")
def after(s):
    ay = corpus.by_index(s).ayaat
    if s == 42: return words(ay[2].raw), True, ay[2]
    w = words(ay[0].raw)[1:]
    return (w + words(ay[1].raw), False, ay[0]) if w else (words(ay[1].raw), True, ay[1])
oath = [s for s in MUQ if after(s)[0][0].startswith("وال")]; single = [s for s in MUQ if len(SLET[s]) == 1]
k = len(set(oath) & set(single))
print(f"   followed by an oath: {oath}; one-letter openers: {single}; overlap {k}; p = {hyper_tail(29, len(oath), len(single), k):.4f}")
inside = [s for s in MUQ if not after(s)[1]]
print(f"   letters inside a longer first verse: {inside}")

print("\nK6 rhyme, surah by surah (class of the opener's last letter-name vs the verse ending that follows)")
def rclass(w):
    w = "".join(ch for ch in w if "ء" <= ch <= "ي" and ch != "ـ")
    if len(w) < 2 or w.endswith("وا"): return "other"
    last, prev = w[-1], w[-2]
    if last in "اى": return "A"
    if last in "نم" and prev in "يو": return "N"
    if prev in "اآ": return "AC"
    if prev in "يو": return "IC"
    return "other"
lastw = lambda a: [x for x in a.raw.split() if any("ء" <= ch <= "ي" for ch in x)][-1]  # noqa: E731
NC = {"م": "N", "ن": "N", "س": "N", "ر": "A", "ه": "A", "ص": "AC", "ق": "AC"}
rows = []
for s in MUQ:
    _, own, a = after(s); lw = lastw(a)
    rows.append((s, SLET[s], "own verse" if own else "inside", NC[SLET[s][-1]], lw, rclass(lw)))
for r in rows:
    print("   ", r[0], r[1], r[2], r[3], r[4], r[5], "RHYME" if r[3] == r[5] else "")
own = np.array([r[2] == "own verse" for r in rows]); strict = np.array([r[3] == r[5] == "N" or (r[3] == r[5] == "A") for r in rows])
a, b, c, d = int((own & strict).sum()), int((own & ~strict).sum()), int((~own & strict).sum()), int((~own & ~strict).sum())
print(f"   strict coding (only -in/-un/-im and open -a count): own verse {a} rhyme / {b} not; inside {c} rhyme / {d} not; p = {hyper_tail(29, a + c, a + b, a):.4f}")

print("\nK7 same-opener surahs on the text-only clock (mean verse length)")
lab = np.array([OPENER[s] for s in MUQ]); r = avg_rank(mm); iu = np.triu_indices(29, 1); D = np.abs(r[:, None] - r[None, :])[iu]
def st(lb): return D[lb[iu[0]] == lb[iu[1]]].mean()
ob = st(lab); nl = np.array([st(rng.permutation(lab)) for _ in range(50_000)])
print(f"   same-opener pairs differ by {ob:.1f} ranks of verse length; shuffled {nl.mean():.1f}; p = {(np.sum(nl <= ob) + 1) / 50_001:.4f}")

print("\nK8 does the traditional revelation list copy the book order?")
by = np.argsort(order) + 1
pairs = [(int(by[i]), int(by[i + 1])) for i in range(113)]
fw = [p for p in pairs if p[1] == p[0] + 1]
print(f"   consecutive in revelation AND next to each other in the book (same direction): {len(fw)} of 113 pairs")
print(f"      both with letters: {[p for p in fw if p[0] in OPENER and p[1] in OPENER]}")
print(f"      neither with letters: {[p for p in fw if p[0] not in OPENER and p[1] not in OPENER]}")
nl = np.array([sum(q[i + 1] == q[i] + 1 for i in range(113)) for q in (rng.permutation(114) for _ in range(20_000))])
print(f"      a random order gives {nl.mean():.2f} such pairs")
