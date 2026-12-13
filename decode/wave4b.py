#!/usr/bin/env python3
"""decode/wave4b.py - grammar of the first word after the letters (2026-12-09). Declared before running:
 rule, applied mechanically from the morphology tags to the first word of every surah (after the letters
 where there are letters; surah 1 from its second verse, the first being the basmala):
   pointing word : the word is a demonstrative (ذلك تلك كذلك)
   bare noun     : a noun in the nominative with no definite article and no preposition
   oath          : oath particle (و) on the word, or لا + أقسم
                   (corrected 2026-12-12: also an opening و on a genitive noun that the tags file marks as "and",
                    which is the case at 51:1 and 52:1; found by the independent re-count)
   other         : anything else
 Question: are 'pointing word' and 'bare noun' openings (which need something before them) tied to the letters?"""
import math, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import load_corpus, normalize_to_rasm  # noqa: E402
corpus = load_corpus()
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر", 14: "الر", 15: "الر",
          19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم", 29: "الم", 30: "الم", 31: "الم", 32: "الم",
          36: "يس", 38: "ص", 40: "حم", 41: "حم", 42: "حمعسق", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
def hyper_tail(N, K, n, k): return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)
segs = defaultdict(list)                      # surah -> ordered list of ((verse, word), tag, features)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if line.startswith("("):
        loc, form, tag, feat = line.rstrip("\n").split("\t")
        s, v, w, _ = map(int, loc[1:-1].split(":"))
        segs[s].append(((v, w), tag, feat))
def first_words(s, n=2):
    out, seen = [], []
    for key, tag, feat in segs[s]:
        if tag == "INL" or (s == 1 and key[0] == 1):
            continue
        if key not in seen:
            if len(seen) == n:
                break
            seen.append(key); out.append([])
        out[-1].append((tag, feat))
    return out
def classify(s):
    w = first_words(s)
    pre = [f for t, f in w[0] if f.startswith("PREFIX")]; stem = next(f for t, f in w[0] if f.startswith("STEM"))
    if any("w:P+" in p for p in pre): return "oath"
    if any(p.startswith("PREFIX|w:") for p in pre) and "GEN" in stem.split("|"): return "oath"   # 51:1, 52:1 (see the note above)
    if "POS:NEG" in stem and len(w) > 1 and any("ROOT:qsm" in f for _, f in w[1]): return "oath"
    if any("ya+" in p for p in pre): return "call"      # added after the first run: the tags file writes "O you ..." as prefix + noun
    if "POS:DEM" in stem: return "pointing word"
    if "POS:N|" in stem + "|" and "NOM" in stem.split("|") and not any(("Al+" in p) or (":P+" in p) or p.endswith("bi+") or p.endswith("ka+") or p.endswith("l:P+") for p in pre):
        return "bare noun"
    return "other"
cat = {s: classify(s) for s in range(1, 115)}
first = lambda s: " ".join(w for a in corpus.by_index(s).ayaat[(1 if s == 1 else 0):][:3] for w in a.raw.split() if normalize_to_rasm(w))  # noqa: E731
print("first word after the letters, by type:")
for c in ("pointing word", "bare noun", "oath", "call", "other"):
    a = [s for s in OPENER if cat[s] == c]; b = [s for s in range(1, 115) if s not in OPENER and cat[s] == c]
    print(f"   {c:<14} with letters {len(a):>2} of 29 {a}\n   {'':<14} without     {len(b):>2} of 85 {b}")
need = lambda s: cat[s] in ("pointing word", "bare noun")  # noqa: E731
a = sum(need(s) for s in OPENER); b = sum(need(s) for s in range(1, 115) if s not in OPENER)
print(f"\nopenings that need something before them: with letters {a} of 29; without {b} of 85; p = {hyper_tail(114, a + b, 29, a):.2e}")
d1 = sum(cat[s] == "pointing word" for s in OPENER); d0 = sum(cat[s] == "pointing word" for s in range(1, 115) if s not in OPENER)
print(f"pointing word alone: with letters {d1} of 29; without {d0} of 85; p = {hyper_tail(114, d1 + d0, 29, d1):.2e}")
print("\nthe words themselves:")
for s in sorted(OPENER):
    print(f"   {s:>3} {OPENER[s]:<6} {cat[s]:<14} {' '.join(first(s).split()[1 if s != 42 else 2:][:6])}")
for s in [x for x in range(1, 115) if x not in OPENER and need(x)]:
    print(f"   {s:>3} {'-':<6} {cat[s]:<14} {' '.join(first(s).split()[:6])}")
print("\nverses in the whole text that begin with تلك ايات:")
hits = []
for su in corpus.surahs:
    for k, ay in enumerate(su.ayaat):
        w = [normalize_to_rasm(x) for x in ay.raw.split()]; w = [x for x in w if x]
        if su.index in OPENER and (k == 0 or (su.index == 42 and k == 1)): w = w[1:]
        if w[:2] == ["تلك", "ايات"]:
            prev_is_letters = su.index in OPENER and (k == 0 or (k == 1 and len([x for x in su.ayaat[0].raw.split() if normalize_to_rasm(x)]) == 1))
            hits.append((su.index, k + 1, prev_is_letters))
print(f"   {len(hits)} verses: {[(s, v) for s, v, _ in hits]}; directly after letters: {sum(h[2] for h in hits)}")
