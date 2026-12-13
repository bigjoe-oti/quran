#!/usr/bin/env python3
"""decode/wave3c.py - follow-ups declared after wave 3 (2026-12-09), seed 42.
 K9  words (lemmas, names included) that separate the 29 from the other long surahs
 K10 ring: surahs that both open and close on the Book
 K11 the first person named in each long surah"""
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
IN = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))
is_med = np.array([IN["meta"][str(i + 1)]["type"] == "Medinan" for i in range(114)])
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs]); pool = length >= length[is_muq].min()
words = lambda t: [w for w in (normalize_to_rasm(x) for x in t.split()) if w]  # noqa: E731
def hyper_tail(N, K, n, k): return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآا"))
ar = lambda b: "".join(BWF.get(c, "") for c in b)  # noqa: E731
lem = defaultdict(Counter); firstpn = defaultdict(list)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if line.startswith("(") and "LEM:" in line:
        s = int(line[1:].split(":")[0]); lm = line.split("LEM:")[1].split("|")[0].strip()
        lem[s][lm] += 1
        if "POS:PN" in line and ar(lm) not in ("الله", "جهنم") and ar(lm) not in firstpn[s]:
            firstpn[s].append(ar(lm))

print("K9 words that separate the 29 from the other long surahs (rate per 1000 words; corrected over all words)")
for label, grp in (("all 61 long surahs", pool), ("Meccan long surahs only", pool & ~is_med)):
    P = [int(i + 1) for i in np.where(grp)[0]]; m = np.array([s in OPENER for s in P])
    tot = Counter(); [tot.update(lem[s]) for s in P]
    vocab = [w for w, n in tot.items() if n >= 30 and sum(lem[s][w] > 0 for s in P) >= 5]
    X = np.array([[1000 * lem[s][w] / sum(lem[s].values()) for w in vocab] for s in P])
    def tstat(mm):
        a, b = X[mm], X[~mm]
        return (a.mean(0) - b.mean(0)) / np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b) + 1e-12)
    t = tstat(m); mx = np.array([np.abs(tstat(rng.permutation(m))).max() for _ in range(10_000)])
    pc = np.array([(np.sum(mx >= abs(v)) + 1) / 10_001 for v in t])
    print(f"   [{label}: {int(m.sum())} with letters, {int((~m).sum())} without; {len(vocab)} words tested]")
    for j in np.argsort(-np.abs(t))[:10]:
        print(f"        {ar(vocab[j]):<10} with letters {X[m, j].mean():5.2f}  without {X[~m, j].mean():5.2f}  t {t[j]:+.1f}  corrected p {pc[j]:.3f}{'  <-- survives' if pc[j] < 0.05 else ''}")

print("\nK10 ring: open on the Book AND close on it (same word list both ends)")
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]
def opens(s):
    ay = corpus.by_index(s).ayaat
    if s in OPENER:
        w = words(ay[2].raw) if s == 42 else words(ay[0].raw)[1:] + words(ay[1].raw)
    else:
        w = words(ay[0].raw) + words(ay[1].raw)
    return any(any(k in x for k in BOOK) for x in w)
def closes(s): return any(any(k in x for k in BOOK) for a in corpus.by_index(s).ayaat[-3:] for x in words(a.raw))
ring = np.array([opens(i + 1) and closes(i + 1) for i in range(114)])
a, b = int(ring[is_muq].sum()), int(ring[pool & ~is_muq].sum())
print(f"   with letters {a} of 29 {[s for s in MUQ if ring[s - 1]]}; other long surahs {b} of 32 {[int(i + 1) for i in np.where(pool & ~is_muq & ring)[0]]}; "
      f"p = {hyper_tail(61, a + b, 29, a):.5f}; in all 114: {int(ring.sum())}")
either = np.array([opens(i + 1) or closes(i + 1) for i in range(114)])
print(f"   open OR close on the Book: with letters {int(either[is_muq].sum())} of 29 (neither: {[s for s in MUQ if not either[s - 1]]}); "
      f"other long surahs {int(either[pool & ~is_muq].sum())} of 32")

print("\nK11 the first person or people named in each long surah (first proper noun after Allah)")
P = [int(i + 1) for i in np.where(pool)[0]]
fm = [s for s in P if firstpn[s] and firstpn[s][0].startswith("موس")]
print("   Moses is the first name in:", [(s, OPENER.get(s, "-")) for s in fm])
tset = [20, 26, 27, 28]; k = len(set(fm) & set(tset))
print(f"   the four ط surahs among them: {k} of 4; p = {hyper_tail(len(P), len(fm), 4, k):.6f}")
print("   first names, letter surahs:", {s: firstpn[s][:2] for s in MUQ})
