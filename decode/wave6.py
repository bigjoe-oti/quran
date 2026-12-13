#!/usr/bin/env python3
"""
decode/wave6.py - sixth wave (2026-12-11): language, not counting. Quran-only, seed 42.
Declared before running:

  A  "This" against "that": every pointing word directly followed by the Book's own names
     (book, recitation; signs of the Book), near (هذا هذه) against far (ذلك تلك), and whether
     it stands directly after the letters. Wide version adds reminder, discourse, signs.
  B  Do the opening formulas exist anywhere else? Five named phrases, then every pair of
     neighbouring words used four times or more in the whole text: which pairs live mostly
     in the statement right after the letters. Chance: the 29 dealt at random among the 61
     long surahs, the same count taken on their first statements.
  C  Every far pointing word at the start of a verse: how many start a surah, and a full
     list of تلك for reading (does it ever point forward?).
  D  The other verse counts: in the eight transmissions, are the letters a verse alone?
  E  The same statement after different openers (word for word).
  F  Family guessed from the whole vocabulary (closest surah), against shuffled labels.
  G  The word عربي (Arabic): where it stands.
  H  The naming sentence with and without a subject: verses that begin with a bare
     "a Book / a sending-down / a reminder / a surah", against "this is a Book ...".
"""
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
BASE = {"المص": "الم", "المر": "الر", "طس": "طسم"}
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs])
pool = length >= length[is_muq].min()
P61 = [int(i + 1) for i in np.where(pool)[0]]
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{`", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآاا"))
NEAR, FAR = "ha`*aA", "*a`lik"
KITAB, QURAN, AYA, TANZIL, DHIKR, HADITH, ARABI, MUBIN, HAKIM, SURA = (
    "kita`b", "quro'aAn", "'aAyap", "tanziyl", "*ikor", "Hadiyv", "Earabiy~", "m~ubiyn", "Hakiym", "suwrap")


def ar(b):
    return "".join(BWF.get(c, "") for c in b)


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def words(text):
    return [w for w in (normalize_to_rasm(x) for x in text.split()) if w]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


# ---- the morphology file, word by word ----------------------------------------------------
Q = defaultdict(lambda: defaultdict(dict))
lemc = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    c = Q[s][v].setdefault(w, {"form": "", "lem": None, "pos": None, "feat": "", "pre": [], "inl": False, "s": s, "v": v})
    c["form"] += form
    if feat.startswith("PREFIX"):
        c["pre"].append(feat)
    if feat.startswith("STEM"):
        c["feat"] = feat
        c["inl"] = "POS:INL" in feat
        for f in feat.split("|"):
            if f.startswith("POS:"):
                c["pos"] = f[4:]
            elif f.startswith("LEM:"):
                c["lem"] = f[4:]
                lemc[s][f[4:]] += 1
QV = {}
for s in range(1, 115):
    QV[s] = [ws for ws in ([Q[s][v][w] for w in sorted(Q[s][v]) if not Q[s][v][w]["inl"]] for v in sorted(Q[s])) if ws]


def show(ws):
    return " ".join(ar(w["form"]) for w in ws)


def ref(w):
    return f"{w['s']}:{w['v']}"


def is_first_after_letters(w, i):
    return w["s"] in OPENER and QV[w["s"]][0][0] is w and i == 0


# =============================================================================
head('A. "THIS" AGAINST "THAT" WITH THE BOOK\'S OWN NAMES')
# =============================================================================
A = {}
rows = []
for s in range(1, 115):
    for ws in QV[s]:
        for i, w in enumerate(ws[:-1]):
            if w["pos"] == "DEM" and w["lem"] in (NEAR, FAR):
                n1 = ws[i + 1]["lem"]
                n2 = ws[i + 2]["lem"] if i + 2 < len(ws) else None
                kind = None
                if n1 in (KITAB, QURAN):
                    kind = "book"
                elif n1 == AYA and n2 in (KITAB, QURAN):
                    kind = "signs of the book"
                elif n1 in (DHIKR, HADITH, AYA):
                    kind = "wide"
                if kind:
                    rows.append({"dist": "near" if w["lem"] == NEAR else "far", "kind": kind, "ref": ref(w),
                                 "after": is_first_after_letters(w, i), "text": show(ws[i:i + 3]),
                                 "ka": any("ka+" in p for p in w["pre"])})
for nm, keep in (("book, recitation, signs of the Book", lambda r: r["kind"] != "wide"), ("wide (adds reminder, discourse, signs)", lambda r: True)):
    sel = [r for r in rows if keep(r)]
    tab = Counter((r["dist"], r["after"]) for r in sel)
    n_far, n_near = tab[("far", True)] + tab[("far", False)], tab[("near", True)] + tab[("near", False)]
    k_after = tab[("far", True)] + tab[("near", True)]
    p = hyper_tail(n_far + n_near, n_far, k_after, tab[("far", True)])
    print(f"   {nm}:")
    print(f"        far  (ذلك تلك): {n_far} uses, {tab[('far', True)]} directly after the letters")
    print(f"        near (هذا هذه): {n_near} uses, {tab[('near', True)]} directly after the letters;   p = {p:.2e}")
    A[nm] = {"far": n_far, "far_after": tab[("far", True)], "near": n_near, "near_after": tab[("near", True)], "p": p}
print("   every far use:")
for r in rows:
    if r["dist"] == "far":
        print(f"        {r['ref']:<7} {r['text']:<28} {'after the letters' if r['after'] else 'elsewhere'}{'' if r['kind'] != 'wide' else '  (wide list only)'}")
print("   every near use with book or recitation:", [f"{r['ref']} {r['text']}" for r in rows if r["dist"] == "near" and r["kind"] != "wide"])
print("   near, wide list only:", [f"{r['ref']} {r['text']}" for r in rows if r["dist"] == "near" and r["kind"] == "wide"])
OUT["A"] = {"table": A, "rows": rows}

# =============================================================================
head("B. DO THE OPENING FORMULAS EXIST ANYWHERE ELSE?")
# =============================================================================
stmt_of = {s: QV[s][0] for s in range(1, 115)}
PHR = {"signs of the Book / of the Recitation": lambda a, b: a == AYA and b in (KITAB, QURAN),
       "sending-down of the Book": lambda a, b: a == TANZIL and b == KITAB,
       "the clear Book / a clear recitation": lambda a, b: a in (KITAB, QURAN) and b == MUBIN,
       "the wise Book / the wise Recitation": lambda a, b: a in (KITAB, QURAN) and b == HAKIM,
       "an Arabic recitation": lambda a, b: a == QURAN and b == ARABI}
B = {}
for nm, fn in PHR.items():
    hits = []
    for s in range(1, 115):
        for k, ws in enumerate(QV[s]):
            for i in range(len(ws) - 1):
                if fn(ws[i]["lem"], ws[i + 1]["lem"]):
                    where = "statement after the letters" if (s in OPENER and k == 0) else ("first three verses of a letter-surah" if (s in OPENER and k < 3) else
                             ("letter-surah, later" if s in OPENER else ("first verse, no letters" if k == 0 else "no letters")))
                    hits.append((ref(ws[i]), where))
    cnt = Counter(w for _, w in hits)
    print(f"   {nm}: {len(hits)} in the whole text -> {dict(cnt)}")
    print(f"        {[r for r, _ in hits]}")
    B[nm] = {"n": len(hits), "where": dict(cnt), "refs": [r for r, _ in hits]}
big_tot, big_open = Counter(), defaultdict(Counter)
for s in range(1, 115):
    for k, ws in enumerate(QV[s]):
        for i in range(len(ws) - 1):
            if ws[i]["lem"] and ws[i + 1]["lem"]:
                bg = (ws[i]["lem"], ws[i + 1]["lem"])
                big_tot[bg] += 1
                if k == 0:
                    big_open[s][bg] += 1
types = [bg for bg, n in big_tot.items() if n >= 4]
tot = np.array([big_tot[bg] for bg in types], float)
C61 = np.array([[big_open[s][bg] for bg in types] for s in P61], float)
g = np.array([s in OPENER for s in P61])


def n_excl(mask):
    return int((((mask.astype(float) @ C61) / tot) >= 0.5).sum())


ob = n_excl(g)
nl = np.array([n_excl(rng.permutation(g)) for _ in range(20_000)])
p = (np.sum(nl >= ob) + 1) / 20_001
share = (g.astype(float) @ C61) / tot
print(f"   word pairs used 4+ times in the whole text: {len(types)}; living mostly (half or more) in the statement after the letters: {ob}; "
      f"same count for 29 long surahs picked at random: {nl.mean():.2f} (most {nl.max()}); p = {p:.5f}")
print(f"   the other 32 long surahs, first verses: {n_excl(~g)}")
for j in np.argsort(-share * (tot ** 0.01)):
    if share[j] >= 0.5:
        print(f"        {ar(types[j][0])} {ar(types[j][1])}: {int(share[j] * tot[j])} of {int(tot[j])} uses are right after the letters")
B["pairs"] = {"exclusive": ob, "null_mean": float(nl.mean()), "null_max": int(nl.max()), "p": float(p), "others": n_excl(~g)}
OUT["B"] = B

# =============================================================================
head("C. FAR POINTING WORDS AT THE START OF A VERSE")
# =============================================================================
vi = []
for s in range(1, 115):
    for k, ws in enumerate(QV[s]):
        w = ws[0]
        if w["pos"] == "DEM" and w["lem"] == FAR and not any("ka+" in p or ":P+" in p or "bi+" in p or "l:P+" in p for p in w["pre"]):
            vi.append((s, k, w, ws))
start = [(s, w) for s, k, w, ws in vi if k == 0]
print(f"   verses that begin with ذلك or تلك (with or without و ف): {len(vi)}; of these, the first words of a surah: {len(start)} "
      f"-> {[ref(w) for _, w in start]}; in surahs without letters: {sum(s not in OPENER for s, _ in start)}")
tilka = [(w, ws, i) for s in range(1, 115) for ws in QV[s] for i, w in enumerate(ws) if w["pos"] == "DEM" and w["lem"] == FAR and "FS" in w["feat"].split("|")]
print(f"   every تلك in the text ({len(tilka)}):")
for w, ws, i in tilka:
    print(f"        {ref(w):<7} {show(ws[max(0, i - 1):i + 4])}")
OUT["C"] = {"verse_initial_far": len(vi), "surah_start": [ref(w) for _, w in start], "tilka": [ref(w) for w, _, _ in tilka]}

# =============================================================================
head("D. THE OTHER VERSE COUNTS: are the letters a verse alone?")
# =============================================================================
RI = json.load(open(ROOT / "decode/wave6_inputs.json", encoding="utf-8"))
D = {}
for name, d in RI.items():
    alone = []
    for s in MUQ:
        v1 = d["first"][str(s)][0]
        if "".join(v1) == OPENER[s] or (s == 42 and "".join(v1) in ("حم", "حمعسق")):
            alone.append(s)
    print(f"   {name:<7} ({d['verses']} verses in all): letters are a verse alone in {len(alone)} of 29 {alone}")
    D[name] = {"verses": d["verses"], "alone": alone}
OUT["D"] = D

# =============================================================================
head("E. THE SAME STATEMENT AFTER DIFFERENT OPENERS")
# =============================================================================
def first_stmt(s):
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = words(a.raw)
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            w = w[1:]
        if w:
            return " ".join(w)


ST = {s: first_stmt(s) for s in range(1, 115)}
grp = defaultdict(list)
for s in range(1, 115):
    grp[ST[s]].append(s)
E = []
for t, ss in grp.items():
    if len(ss) > 1:
        print(f"   \"{t}\": surahs {[(s, OPENER.get(s, 'no letters')) for s in ss]}")
        E.append({"text": t, "surahs": ss})
g3 = defaultdict(list)
for s in MUQ:
    g3[" ".join(ST[s].split()[:3])].append(s)
print("   first three words shared:", {t: [(s, OPENER[s]) for s in ss] for t, ss in g3.items() if len(ss) > 1})
OUT["E"] = E

# =============================================================================
head("F. FAMILY GUESSED FROM THE WHOLE VOCABULARY")
# =============================================================================
allc = Counter()
for s in lemc:
    allc.update(lemc[s])
STOP = {w for w, _ in allc.most_common(30)}
vocab = sorted({w for s in MUQ for w in lemc[s]} - STOP)
Pm = np.array([[lemc[s][w] for w in vocab] for s in MUQ], float)
Pm = np.sqrt(Pm / Pm.sum(1, keepdims=True))
Pm /= np.linalg.norm(Pm, axis=1, keepdims=True)
S = Pm @ Pm.T
lab = np.array([BASE.get(OPENER[s], OPENER[s]) for s in MUQ])
num = np.array(MUQ)
F = {}
for nm, gap in (("closest of all", 1), ("closest that is not a neighbour in the Book (2+ apart)", 2), ("closest at least 7 apart", 7)):
    Sx = S.copy()
    Sx[np.abs(num[:, None] - num[None, :]) < gap] = -1
    nn = Sx.argmax(1)
    ob = int((lab[nn] == lab).sum())
    nl = np.array([int((lb[nn] == lb).sum()) for lb in (rng.permutation(lab) for _ in range(20_000))])
    p = (np.sum(nl >= ob) + 1) / 20_001
    print(f"   {nm:<55} family right for {ob} of 29; shuffled {nl.mean():.1f}; p = {p:.5f}")
    F[nm] = {"right": ob, "null": float(nl.mean()), "p": float(p)}
OUT["F"] = F

# =============================================================================
head("G. THE WORD عربي (ARABIC)")
# =============================================================================
arab = [w for s in range(1, 115) for ws in QV[s] for w in ws if w["lem"] == ARABI]
sur = sorted({w["s"] for w in arab})
k = sum(s in OPENER for s in sur)
early = [ref(w) for w in arab if w["s"] in OPENER and any(w in ws for ws in QV[w["s"]][:3])]
print(f"   {len(arab)} uses in {len(sur)} surahs {sur}; {k} of them carry letters; all {len(sur)} are long; "
      f"p (among the 61 long) = {hyper_tail(61, 29, len(sur), k):.4f}")
print(f"   uses: {[ref(w) for w in arab]}; within the first three verses after the letters: {early}")
OUT["G"] = {"uses": [ref(w) for w in arab], "surahs": sur, "with_letters": k, "early": early}

# =============================================================================
head("H. THE NAMING SENTENCE WITH AND WITHOUT A SUBJECT")
# =============================================================================
NAMES = {KITAB, TANZIL, DHIKR, SURA, QURAN}
bare, with_this = [], []
for s in range(1, 115):
    for k, ws in enumerate(QV[s]):
        w = ws[0]
        f = w["feat"].split("|")
        if w["lem"] in NAMES and "NOM" in f and "INDEF" in f or (w["lem"] == TANZIL and "NOM" in f and not any("Al+" in p for p in w["pre"])):
            if not any(":P+" in p or "bi+" in p or "ka+" in p for p in w["pre"]):
                where = "right after the letters" if (s in OPENER and k == 0) else ("first verse, no letters" if k == 0 else
                         ("letter-surah, later" if s in OPENER else "no letters, later"))
                bare.append((ref(w), show(ws[:3]), where))
        for i, x in enumerate(ws[:-1]):
            y = ws[i + 1]
            fy = y["feat"].split("|")
            if x["pos"] == "DEM" and x["lem"] == NEAR and y["lem"] in NAMES and "INDEF" in fy and "NOM" in fy:
                with_this.append((ref(x), show(ws[i:i + 3]), "right after the letters" if is_first_after_letters(x, i) else "elsewhere"))
print(f"   verses that begin with a bare naming noun ({len(bare)}): {dict(Counter(w for _, _, w in bare))}")
for r in bare:
    print(f"        {r[0]:<7} {r[1]:<30} {r[2]}")
print(f"   \"this is a Book / a reminder ...\" with the subject spoken ({len(with_this)}): {dict(Counter(w for _, _, w in with_this))}")
for r in with_this:
    print(f"        {r[0]:<7} {r[1]}")
OUT["H"] = {"bare": bare, "with_this": with_this}

json.dump(OUT, open(ROOT / "decode/wave6_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\nsaved decode/wave6_results.json")
