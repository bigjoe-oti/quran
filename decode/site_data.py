#!/usr/bin/env python3
"""
decode/site_data.py (2026-12-11): builds src/constants/facts.js, the numbers the charts of the
second edition of the public site draw. Everything is re-measured here from the pinned Tanzil
simple-clean text and the Quranic Arabic Corpus morphology of that same text, and checked against
the stored results of the audit and of decode waves 1 to 7 (the asserts). Seed 42.

Counting rule of the site (and of the audit): 28 letters after folding, opening basmala counted.

Context numbers added here (declared 2026-12-11, before running; they explain withdrawn claims and
test nothing new about the letters):
  C1 the two withdrawn "locked ratio" claims (Alif/Lam in 2, 3, 7, 13, 29-32; Mim/Ha in 40-46):
     the share of random sets of the same size, drawn from the 61 long surahs, whose ratio is at
     least as tight (coefficient of variation at most the observed one), 100,000 draws each.
  C2 7/29 against pi/13: how many of the 28 fractions a/29 come at least as close to pi/k for a
     whole k up to 100.
  C3 Qaf and Nun rates across the 114 surahs: how many of the other 377 letter pairs are at least
     as uncorrelated.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.covariance import LedoitWolf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_LETTERS, MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

corpus = load_corpus()
MUQ = list(MUQATTAAT_SURAHS)
L14 = list(MUQATTAAT_LETTERS)
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم عسق", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
W5 = json.load(open(ROOT / "decode/wave5_results.json", encoding="utf-8"))
W5B = json.load(open(ROOT / "decode/wave5b_results.json", encoding="utf-8"))
W6 = json.load(open(ROOT / "decode/wave6_results.json", encoding="utf-8"))
W7 = json.load(open(ROOT / "decode/wave7_results.json", encoding="utf-8"))
W7B = json.load(open(ROOT / "decode/wave7b_results.json", encoding="utf-8"))
META = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))["meta"]
F = {}

# ---------------------------------------------------------------- letters
CNT = {s: Counter(ch for ch in corpus.by_index(s).rasm if ch in BASE_28) for s in range(1, 115)}
TOT = {s: sum(CNT[s].values()) for s in range(1, 115)}
ALL = Counter()
for s in CNT:
    ALL.update(CNT[s])
N = sum(ALL.values())
assert N == 331259
ranked = [c for c, _ in ALL.most_common()]
long_min = min(TOT[s] for s in MUQ)
P61 = [s for s in range(1, 115) if TOT[s] >= long_min]
LONG_OTHER = [s for s in P61 if s not in MUQ]
assert len(P61) == 61 and len(LONG_OTHER) == 32
F["CORPUS"] = {
    "letters": N, "verses": sum(len(corpus.by_index(s).ayaat) for s in range(1, 115)),
    "fourteenAll": sum(ALL[x] for x in L14), "fourteenIn29": sum(CNT[s][x] for s in MUQ for x in L14),
    "alifAll": ALL["ا"], "alifIn29": sum(CNT[s]["ا"] for s in MUQ), "s19Letters": TOT[19],
    "rankTha": ranked.index("ث") + 1, "least": ranked[-1], "leastCount": ALL[ranked[-1]], "thaCount": ALL["ث"],
    "qafPerVerseS50": round(CNT[50]["ق"] / len(corpus.by_index(50).ayaat), 2),
    "nunPerVerseS68": round(CNT[68]["ن"] / len(corpus.by_index(68).ayaat), 2),
    "versesS50": len(corpus.by_index(50).ayaat), "versesS68": len(corpus.by_index(68).ayaat),
}
F["CORPUS"]["fourteenShare"] = round(100 * F["CORPUS"]["fourteenAll"] / N, 2)
print("CORPUS", F["CORPUS"])


def rates(letter, s):
    r = {t: 1000 * CNT[t][letter] / TOT[t] for t in range(1, 115)}
    v = np.array(list(r.values()))
    order = sorted(r, key=lambda t: -r[t])
    o61 = [t for t in order if t in P61]
    return {"letter": letter, "surah": s, "count": CNT[s][letter], "rate": round(r[s], 1), "mean": round(float(v.mean()), 1),
            "z": round(float((r[s] - v.mean()) / v.std()), 2), "rank114": order.index(s) + 1, "rank61": o61.index(s) + 1,
            "top": [[t, round(r[t], 1)] for t in order[:3]], "rates": [round(r[t], 1) for t in range(1, 115)]}


F["QAF"] = rates("ق", 50)
F["NUN"] = rates("ن", 68)
for k in ("QAF", "NUN"):
    print(k, {a: b for a, b in F[k].items() if a != "rates"})
F["AL_RATIOS"] = [round(CNT[s]["ا"] / CNT[s]["ل"], 3) for s in (2, 3, 7, 13, 29, 30, 31, 32)]
F["MH_RATIOS"] = [round(CNT[s]["م"] / CNT[s]["ح"], 2) for s in range(40, 47)]
print("A/L", F["AL_RATIOS"], "mean", np.mean(F["AL_RATIOS"]).round(3), "| M/H", F["MH_RATIOS"], "mean", np.mean(F["MH_RATIOS"]).round(2))

# ---------------------------------------------------------------- the 29 x 14 matrix
X = np.array([[CNT[s][x] / TOT[s] for x in L14] for s in MUQ])
Z = (X - X.mean(0)) / X.std(0)
u, sv, vt = np.linalg.svd(Z, full_matrices=False)
ev = sv ** 2 / (sv ** 2).sum()
evr = np.linalg.svd(X - X.mean(0), compute_uv=False) ** 2
evr = evr / evr.sum()
F["SCREE"] = {"std": [round(float(v) * 100, 2) for v in ev], "raw": [round(float(v) * 100, 2) for v in evr]}
print("SCREE std cum4 %.1f, need for 90: %d | raw cum4 %.1f, need %d" % (
    100 * ev[:4].sum(), int(np.searchsorted(np.cumsum(ev), 0.9) + 1), 100 * evr[:4].sum(), int(np.searchsorted(np.cumsum(evr), 0.9) + 1)))


def maha(M, est="lw"):
    if est == "lw":
        m = LedoitWolf().fit(M)
        loc, prec = m.location_, m.precision_
    else:
        loc, prec = M.mean(0), np.linalg.pinv(np.cov(M.T))
    return np.sqrt(np.einsum("ij,jk,ik->i", M - loc, prec, M - loc))


d = maha(X)
zs = (d - d.mean()) / d.std()
order = np.argsort(-d)
top3 = sorted(MUQ[i] for i in order[:3])
assert top3 == [38, 50, 68], top3
pc = u[:, :2] * sv[:2]
F["MAHAL"] = [{"s": MUQ[i], "d": round(float(d[i]), 2), "z": round(float(zs[i]), 2), "x": round(float(pc[i, 0]), 2),
               "y": round(float(pc[i, 1]), 2), "letters": TOT[MUQ[i]]} for i in range(29)]
F["MAHAL_PC"] = [round(float(ev[0]) * 100, 1), round(float(ev[1]) * 100, 1)]
print("MAHAL top5:", [(MUQ[i], round(float(d[i]), 2), round(float(zs[i]), 2)) for i in order[:5]], "| S.19 z", round(float(zs[MUQ.index(19)]), 2))
# robustness of "the three most isolated are 38, 50, 68"
X28 = np.array([[CNT[s][x] / TOT[s] for x in BASE_28] for s in MUQ])
XNB = np.array([[(lambda c: c[x] / sum(c.values()))(Counter(ch for a in corpus.by_index(s).ayaat for w in a.raw.split()
                                                            for ch in normalize_to_rasm(w) if ch in BASE_28)) for x in L14] for s in MUQ])
rob = {}
for nm, M, est in (("14 letters, shrunk covariance", X, "lw"), ("14 letters, plain covariance", X, "emp"),
                   ("28 letters, shrunk covariance", X28, "lw"), ("14 letters, basmala not counted", XNB, "lw"),
                   ("14 letters, each standardised, straight distance", Z, "euclid")):
    dd = np.sqrt((M ** 2).sum(1)) if est == "euclid" else maha(M, est)
    rob[nm] = [MUQ[i] for i in np.argsort(-dd)[:5]]
    print(f"   {nm:<52} top five {rob[nm]}")
ln = np.log([TOT[s] for s in MUQ])
slope, icpt = np.polyfit(ln, np.log(d), 1)
res = np.log(d) - (slope * ln + icpt)
rr = [MUQ[i] for i in np.argsort(-res)]
lr = sorted(MUQ, key=lambda s: TOT[s])
print("   length ranks (1 = shortest) of 38, 50, 68:", [lr.index(s) + 1 for s in (38, 50, 68)],
      "| after taking length out, ranks:", [rr.index(s) + 1 for s in (38, 50, 68)], "| top five then:", rr[:5],
      "| slope of log distance on log length %.2f" % slope)
F["MAHAL_ROBUST"] = {"variants": rob, "lengthRank": {str(s): lr.index(s) + 1 for s in (38, 50, 68)},
                     "rankLengthOut": {str(s): rr.index(s) + 1 for s in (38, 50, 68)}, "top5LengthOut": rr[:5]}

# ---------------------------------------------------------------- words, roots
Q = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {"roots": set(), "lem": None, "inl": False})))
nw, aya = Counter(), Counter()
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, _f, _t, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    cell = Q[s][v][w]
    cell["inl"] |= "POS:INL" in feat
    if feat.startswith("STEM") and "POS:INL" not in feat:
        nw[s] += 1
    for f in feat.split("|"):
        if f.startswith("ROOT:"):
            cell["roots"].add(f[5:])
        elif f.startswith("LEM:"):
            cell["lem"] = f[4:]
            if f[4:] == "'aAyap":
                aya[s] += 1
QFLAT = {s: [Q[s][v][w] for v in sorted(Q[s]) for w in sorted(Q[s][v]) if not Q[s][v][w]["inl"]] for s in range(1, 115)}
RAW, FLAT = {}, {}
for s in range(1, 115):
    raw, flat = [], []
    for k, a in enumerate(corpus.by_index(s).ayaat):
        pairs = [(t, normalize_to_rasm(t)) for t in a.raw.split()]
        pairs = [(t, n) for t, n in pairs if n]
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            pairs = pairs[1:]
        raw += [t for t, _ in pairs]
        flat += [n for _, n in pairs]
    RAW[s], FLAT[s] = raw, flat
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]
WIDE = frozenset({"ktb", "qrA", "nzl", "wHy", "*kr", "Ayy", "qlm", "sTr"})


def narrow(s, n=2):
    return any(any(k in w for k in BOOK) for w in FLAT[s][:n])


def wide(s, n=2):
    return any((c["roots"] & WIDE) or (c["lem"] == "furoqaAn") for c in QFLAT[s][:n])


wl, wo, wa = [s for s in MUQ if wide(s)], [s for s in LONG_OTHER if wide(s)], [s for s in range(1, 115) if s not in MUQ and wide(s)]
nl, no = [s for s in MUQ if narrow(s)], [s for s in LONG_OTHER if narrow(s)]
assert (len(wl), wo, wa) == (26, [24, 39, 52], [24, 39, 52, 72, 96, 97]), (len(wl), wo, wa)
assert (len(nl), no) == (22, [39, 52]), (len(nl), no)
assert len(wl) == W5B["K1"]["wide 2"]["letters"] and len(nl) == W5B["K1"]["narrow 2"]["letters"]
print("opening rule: wide", len(wl), "of 29; long others", wo, "; all others", wa, "| narrow", len(nl), "of 29;", no,
      "| letter-surahs without (wide):", [s for s in MUQ if s not in wl], "(narrow):", [s for s in MUQ if s not in nl])
CLS = {"pointing": [2, 10, 12, 13, 15, 26, 27, 28, 31, 42], "noun": [7, 11, 14, 19, 32, 40, 41, 45, 46],
       "oath": [36, 38, 43, 44, 50, 68], "other": [3, 20, 29, 30]}        # wave4b.py output, re-run 2026-12-11
OWN_VERSE = set(W6["D"]["hafs"]["alone"])
F["OPENINGS"] = [{"s": s, "opener": OPENER[s], "words": " ".join(RAW[s][:4]), "cls": next(k for k, v in CLS.items() if s in v),
                  "pos": W5["X1"]["first_pos"][str(s)], "wide": s in wl, "narrow": s in nl, "ownVerse": s in OWN_VERSE,
                  "order": META[str(s)]["order"], "mvl": round(nw[s] / len(corpus.by_index(s).ayaat), 1)} for s in MUQ]
for o in F["OPENINGS"]:
    assert o["wide"] == (o["pos"] <= 2), o
F["LONG_OTHERS"] = [{"s": s, "wide": s in wo, "narrow": s in no, "words": " ".join(RAW[s][:4]) if s in wo else ""} for s in LONG_OTHER]
print("\n".join(f'   {o["s"]:>3} {o["opener"]:<7} {o["cls"]:<9} pos {o["pos"]:>3} wide {o["wide"]!s:<5} narrow {o["narrow"]!s:<5} own verse {o["ownVerse"]!s:<5} | {o["words"]}'
                for o in F["OPENINGS"]))
print("   long others that open on the revelation:", [(o["s"], o["words"]) for o in F["LONG_OTHERS"] if o["wide"]])

# ---------------------------------------------------------------- this / that
rows = [r for r in W6["A"]["rows"] if r["kind"] != "wide"]
DEEDS = {"18:49", "45:29"}                                             # read: the record of deeds, not the revelation
tt = []
for r in rows:
    s, v = (int(x) for x in r["ref"].split(":"))
    what = "deeds" if r["ref"] in DEEDS else ("recitation" if "قرءان" in r["text"] else "book")
    tt.append({"ref": r["ref"], "far": r["dist"] == "far", "after": r["after"], "what": what})
tab = Counter((t["far"], t["what"]) for t in tt)
assert (tab[(True, "book")], tab[(True, "recitation")], tab[(False, "recitation")], tab[(False, "book")], tab[(False, "deeds")]) == (8, 1, 16, 3, 2), tab
assert sum(t["far"] for t in tt) == 9 and all(t["after"] for t in tt if t["far"]) and not any(t["after"] for t in tt if not t["far"])
assert W7["R"]["same_as_wave6"] and W7["N1"]["table"] == {"far book": 8, "near recitation": 16, "near book": 3, "far recitation": 1}
F["THIS_THAT"] = tt
print("this/that:", dict(tab))
# phrases, straight from the plain text
PH = {"signs of the Book / Recitation": ["ايات الكتاب", "ايات القران"], "sending-down of the Book": ["تنزيل الكتاب"],
      "the wise Book / Recitation": ["الكتاب الحكيم", "القران الحكيم"],
      "the clear Book / a clear recitation": ["كتاب مبين", "الكتاب المبين", "قران مبين", "القران المبين"],
      "an Arabic recitation": ["قرانا عربيا", "قران عربي"]}
F["PHRASES"] = {}
for nm, pats in PH.items():
    hits = []
    for s in range(1, 115):
        for k, a in enumerate(corpus.by_index(s).ayaat):
            w = [x for x in (normalize_to_rasm(t) for t in a.raw.split()) if x]
            txt = " ".join(w)
            if any(p in txt for p in pats):
                opener_verse = s in OPENER and (k == 0 or (k == 1 and s in OWN_VERSE))
                hits.append({"ref": f"{s}:{k + 1}", "after": bool(opener_verse)})
    F["PHRASES"][nm] = hits
    print(f"   {nm}: {len(hits)} verses; in the statement after the letters {sum(h['after'] for h in hits)}; elsewhere {[h['ref'] for h in hits if not h['after']]}")
for nm in ("the clear Book / a clear recitation", "an Arabic recitation"):   # wave 6 B counted the same two by lemma
    w6 = W6["B"][nm]
    assert len(F["PHRASES"][nm]) == w6["n"] and sum(h["after"] for h in F["PHRASES"][nm]) == w6["where"].get("statement after the letters", 0), nm

# ---------------------------------------------------------------- the word aya
dens = {s: 1000 * aya[s] / nw[s] for s in P61}
m1, m0 = sum(aya[s] for s in MUQ) * 0 + np.mean([dens[s] for s in MUQ]), np.mean([dens[s] for s in LONG_OTHER])
g2 = W7B["G2"]["the 61 long surahs"]["per1000"]
print("aya per 1000 words: mean of surah rates %.2f vs %.2f | stored (pooled) %.2f vs %.2f" % (m1, m0, g2[0], g2[1]))
pool1 = 1000 * sum(aya[s] for s in MUQ) / sum(nw[s] for s in MUQ)
pool0 = 1000 * sum(aya[s] for s in LONG_OTHER) / sum(nw[s] for s in LONG_OTHER)
print("   pooled: %.2f vs %.2f" % (pool1, pool0))
F["SIGNS"] = [{"s": s, "muq": s in MUQ, "d": round(dens[s], 1)} for s in sorted(P61, key=lambda t: -dens[t])]
F["SIGNS_MEAN"] = {"letters": round(float(g2[0]), 2), "others": round(float(g2[1]), 2),
                   "meccan": [round(float(v), 2) for v in W7B["G2"]["Meccan only"]["per1000"]],
                   "pMeccan": round(W7B["G2"]["Meccan only"]["p"], 4), "share": round(W7B["G2"]["the 61 long surahs"]["auc"], 3)}

top10 = F["SIGNS"][:10]
F["SIGNS_TOP10"] = sum(r["muq"] for r in top10)
print("   ten densest:", [(r["s"], r["muq"]) for r in top10], "| letter-surahs among them:", F["SIGNS_TOP10"])
F["OTHERS_OPEN_ON_BOOK"] = wa
F["SAME_PERIOD"] = {k: {"letters": W5B[f"K2 {k}"]["letters"], "of": W5B[f"K2 {k}"]["of"], "others": W5B[f"K2 {k}"]["others"],
                        "ofOthers": W5B[f"K2 {k}"]["of_others"]} for k in ("wide", "narrow")}
print("same period:", F["SAME_PERIOD"])

# ---------------------------------------------------------------- context numbers (see the header)
rng = np.random.default_rng(42)


def cv(v):
    v = np.asarray(v, float)
    return float(v.std() / v.mean() * 100)


def tight(vals, group, n=2_000_000):
    # share of random sets of long surahs at least as tight as the group; 2,000,000 sets leave
    # a sampling error near 0.03 of a point (100,000 left 0.15, enough to move a rounded percent)
    obs = cv([vals[s] for s in group])
    pool = np.array([vals[s] for s in P61])
    hits = 0
    for _ in range(20):  # 20 batches; each row is one set drawn without replacement
        x = pool[np.argsort(rng.random((n // 20, len(pool))), axis=1)[:, :len(group)]]
        hits += int(np.sum(x.std(1) / x.mean(1) * 100 <= obs))
    return round(obs, 2), round(hits / n, 3)


AL = {s: CNT[s]["ا"] / CNT[s]["ل"] for s in P61}
MH = {s: CNT[s]["م"] / CNT[s]["ح"] for s in P61}
G8, G7 = [2, 3, 7, 13, 29, 30, 31, 32], list(range(40, 47))
al_cv, al_share = tight(AL, G8)
mh_cv, mh_share = tight(MH, G7)
F["AL_LONG"] = {"rows": [{"s": s, "v": round(AL[s], 3), "hi": s in G8} for s in P61], "cv": al_cv, "share": al_share,
                "cvOthers": round(cv([AL[s] for s in LONG_OTHER]), 2), "mean": round(float(np.mean([AL[s] for s in G8])), 3)}
F["MH_LONG"] = {"rows": [{"s": s, "v": round(MH[s], 2), "hi": s in G7} for s in P61], "cv": mh_cv, "share": mh_share,
                "cvOthers": round(cv([MH[s] for s in LONG_OTHER]), 2), "mean": round(float(np.mean([MH[s] for s in G7])), 2)}
for k in ("AL_LONG", "MH_LONG"):
    print(k, {a: b for a, b in F[k].items() if a != "rows"})
assert abs(al_cv - 11.69) < 0.01 and abs(mh_cv - 18.26) < 0.01

per = {s: [sum(ch == x for w in a.raw.split() for ch in normalize_to_rasm(w)) for a in corpus.by_index(s).ayaat] for s, x in ((50, "ق"), (68, "ن"))}
F["PER_VERSE"] = {"qaf50": per[50], "nun68": per[68]}
assert sum(per[50]) == 57 and sum(per[68]) == 131 and max(per[50]) == 3 and max(per[68]) == 7

R = {x: np.array([1000 * CNT[s][x] / TOT[s] for s in range(1, 115)]) for x in BASE_28}
rqn = abs(float(np.corrcoef(R["ق"], R["ن"])[0, 1]))
letters28 = list(BASE_28)
others = [(a, b) for i, a in enumerate(letters28) for b in letters28[i + 1:] if {a, b} != {"ق", "ن"}]
F["PAIR"] = {"r": round(rqn, 3), "atLeastAsUncorrelated": int(sum(abs(np.corrcoef(R[a], R[b])[0, 1]) <= rqn for a, b in others)), "ofPairs": len(others)}
print("PAIR", F["PAIR"])

GROUPS = ["ا", "بتث", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق", "ك", "ل", "م", "ن", "ه", "و", "ي"]
assert sorted("".join(GROUPS)) == sorted(BASE_28)
F["SHAPES"] = [{"letters": [{"l": x, "n": ALL[x], "in": x in L14} for x in g]} for g in GROUPS]
used = [g for g in GROUPS if any(x in L14 for x in g)]
lead = sum(max(g, key=lambda x: ALL[x]) in L14 for g in used)
assert len(used) == 14 and all(sum(x in L14 for x in g) == 1 for g in used) and lead == 13
F["LETTERS28"] = [{"l": x, "n": ALL[x], "in": x in L14} for x in BASE_28]
print("SHAPES: groups used", len(used), "| commonest of its shape", lead, "of 14 | bottom six:", [(c, ALL[c]) for c in ranked[-6:]])

W1 = json.load(open(ROOT / "decode/wave1_results.json", encoding="utf-8"))["A"]
assert W1["observed"]["mass"] == F["CORPUS"]["fourteenAll"] and W1["counts"]["total"] == math.comb(28, 14)
F["CENSUS"] = {"total": W1["counts"]["total"], "mass": W1["counts"]["mass"], "dot": W1["counts"]["dot"], "shape": W1["counts"]["V1"],
               "lead": W1["counts"]["lead"], "sound": W1["counts"]["phon"], "all4": W1["counts"]["mass&dot&V1&phon"],
               "pMass": W1["p"]["A1_mass"], "pDot": W1["p"]["A2_dot"], "pShape": W1["p"]["A3_shape_V1"], "pLead": W1["p"]["A4_leaders"],
               "pSound": W1["p"]["A5_all"], "pShapeGivenMass": W1["p"]["A3|mass"]}
print("CENSUS", F["CENSUS"])

W2 = json.load(open(ROOT / "decode/wave2_results.json", encoding="utf-8"))["D2"]
wb, nb = W2["written skeleton, with basmala"], W2["written skeleton, without basmala"]
F["NINETEEN"] = {"rows": [{"o": o, "n": n, "rem": n % 19, "nb": nb["totals"][o], "remNb": nb["totals"][o] % 19} for o, n in wb["totals"].items()],
                 "p": wb["p"], "pGrid": W2["grid"]["p_best"], "grid": W2["grid"]["n"], "pNoBasmala": nb["p"]}
assert [r["o"] for r in F["NINETEEN"]["rows"] if r["rem"] == 0] == wb["divisible"] and len(wb["divisible"]) == 5
assert [r["o"] for r in F["NINETEEN"]["rows"] if r["remNb"] == 0] == nb["divisible"]
print("NINETEEN", [(r["o"], r["n"], r["rem"]) for r in F["NINETEEN"]["rows"]], "p %.5f grid %.4f" % (wb["p"], W2["grid"]["p_best"]))

RHYME = {2, 3, 20, 26, 27, 28, 29, 30, 31, 32, 36, 40, 41, 43, 44, 45, 46, 68}           # wave3b.py K6, re-run 2026-12-11
CLOSE = {3, 7, 13, 20, 27, 28, 30, 31, 41, 42, 45, 50, 68}                               # wave3b.py K3, same list as the opening test
for o in F["OPENINGS"]:
    o["rhyme"], o["close"] = o["s"] in RHYME, o["s"] in CLOSE
own = [o for o in F["OPENINGS"] if o["ownVerse"]]
ins = [o for o in F["OPENINGS"] if not o["ownVerse"]]
assert (len(own), sum(o["rhyme"] for o in own), len(ins), sum(o["rhyme"] for o in ins)) == (19, 16, 10, 2)
W3 = json.load(open(ROOT / "decode/wave3_results.json", encoding="utf-8"))
assert W3["T4"]["own_verse_table"][:4] == [16, 3, 2, 8] and W3["T7"]["same list as the opening test"]["muq"] == len(CLOSE) == 13
F["CLOSING"] = {"letters": 13, "others": [8, 57], "ofOthers": 32, "p": W3["T7"]["same list as the opening test"]["p"],
                "wideLetters": W3["T7"]["wider list (+ ذكر نزل وحي)"]["muq"], "wideOthers": W3["T7"]["wider list (+ ذكر نزل وحي)"]["other"],
                "pWide": W3["T7"]["wider list (+ ذكر نزل وحي)"]["p"]}
order29 = sorted(MUQ, key=lambda s: META[str(s)]["order"])
single, once = [38, 50, 68], [7, 13, 19, 20, 27, 36, 38, 50, 68]
assert [order29.index(s) + 1 for s in sorted(single, key=order29.index)] == W3["T2"]["singles"]["ranks"] == [1, 2, 3]
assert sorted(order29.index(s) + 1 for s in once) == W3["T2"]["once"]["ranks"]
F["TIME"] = {"singlesP": W3["T2"]["singles"]["p"], "onceRanks": W3["T2"]["once"]["ranks"], "onceP": W3["T2"]["once"]["p"],
             "window": [W3["T2"]["window all 114 surahs"]["from"], W3["T2"]["window all 114 surahs"]["to"], W3["T2"]["window all 114 surahs"]["with_letters"]],
             "verseLenRankSingles": W3["T2"]["text_clock"]["singles_ranks"], "verseLenP": W3["T2"]["text_clock"]["p_singles"]}
print("TIME", F["TIME"], "| closing", F["CLOSING"])

SF = json.load(open(ROOT / "decode/site_facts.json", encoding="utf-8"))
assert SF["convention"] == "basmala counted" and SF["corpus"]["letters"] == N
F["LENGTH_CHECK"] = {"entropy": {"m29": round(SF["entropy"]["mean_29"], 3), "m85": round(SF["entropy"]["mean_85"], 3),
                                 "m32": round(SF["entropy"]["mean_32_long"], 3), "all": SF["entropy"]["all_114"], "long": SF["entropy"]["long_only"]},
                     "centroid": {"all": [SF["pca_centroid_114"]["distance"], SF["pca_centroid_114"]["p"]],
                                  "long": [SF["pca_centroid_61"]["distance"], SF["pca_centroid_61"]["p"]]}}
runs, cur = [], [MUQ[0]]
for s in MUQ[1:]:
    if s == cur[-1] + 1:
        cur.append(s)
    else:
        runs.append(cur)
        cur = [s]
runs.append(cur)
F["RUNS"] = {"blocks": [[r[0], r[-1], len(r)] for r in runs if len(r) > 1], "pRun7": SF["runs"]["p_run7_29_of_114"],
             "oneIn": int(SF["runs"]["one_in"]), "neighbours": json.load(open(ROOT / "decode/wave1_results.json", encoding="utf-8"))["B"]["B2"]}
print("RUNS", F["RUNS"])

# reconciliation with the May audit, which took each letter's share within the 14 letters only
X14 = np.array([[CNT[s][x] for x in L14] for s in MUQ], float)
X14 = X14 / X14.sum(1, keepdims=True)
z14 = (X14 - X14.mean(0)) / X14.std(0)
e14 = np.linalg.svd(z14, compute_uv=False) ** 2
d14 = maha(X14)
zz = (d14 - d14.mean()) / d14.std()
print("audit's matrix: first four components %.1f%%; isolation Z of S.50 %+.3f, S.68 %+.3f, S.19 %+.3f; top three %s" % (
    100 * e14[:4].sum() / e14.sum(), zz[MUQ.index(50)], zz[MUQ.index(68)], zz[MUQ.index(19)], sorted(MUQ[i] for i in np.argsort(-d14)[:3])))
assert abs(100 * e14[:4].sum() / e14.sum() - 59.2) < 0.06 and abs(zz[MUQ.index(50)] - 2.129) < 0.002
F["SCREE"]["within14First4"] = round(float(100 * e14[:4].sum() / e14.sum()), 1)

near = [a for a in range(1, 29) if min(abs(a / 29 - math.pi / k) / (math.pi / k) for k in range(1, 101)) <= abs(7 / 29 - math.pi / 13) / (math.pi / 13)]
F["NEAR_PI"] = {"fractions": near, "tolerance": round(100 * abs(7 / 29 - math.pi / 13) / (math.pi / 13), 3)}
print("NEAR_PI", F["NEAR_PI"])

# ---------------------------------------------------------------- which letters lead the first four components
lead3 = lambda v: [L14[i] for i in np.argsort(-np.abs(v))[:3]]  # noqa: E731
v14 = np.linalg.svd(z14, full_matrices=False)[2]
F["SCREE"]["leaders"] = [lead3(vt[i]) for i in range(4)]
F["SCREE"]["leadersWithin14"] = [lead3(v14[i]) for i in range(4)]
print("PCA leaders, share of all 28:", F["SCREE"]["leaders"], "| share within the 14:", F["SCREE"]["leadersWithin14"])

# ---------------------------------------------------------------- every surah: length, entropy, first two components
def entropy_bits(s):
    q = np.array([CNT[s][x] for x in BASE_28], float)
    q = q[q > 0] / q.sum()
    return float(-(q * np.log2(q)).sum())


ENT = {s: entropy_bits(s) for s in range(1, 115)}
assert abs(np.mean([ENT[s] for s in MUQ]) - SF["entropy"]["mean_29"]) < 1e-9
assert abs(np.mean([ENT[s] for s in LONG_OTHER]) - SF["entropy"]["mean_32_long"]) < 1e-9
M114 = np.array([[CNT[s][x] / TOT[s] for x in L14] for s in range(1, 115)])
M114 = (M114 - M114.mean(0)) / M114.std(0)
u114, sv114, _ = np.linalg.svd(M114, full_matrices=False)
Z114 = u114[:, :3] * sv114[:3]
g114 = np.array([s in MUQ for s in range(1, 115)])
l114 = np.array([TOT[s] >= long_min for s in range(1, 115)])
assert abs(np.linalg.norm(Z114[g114].mean(0) - Z114[~g114].mean(0)) - SF["pca_centroid_114"]["distance"]) < 1e-9
sh114 = sv114 ** 2 / (sv114 ** 2).sum()
F["SURAHS114"] = [{"s": s, "n": TOT[s], "h": round(ENT[s], 3), "x": round(float(Z114[s - 1, 0]), 2), "y": round(float(Z114[s - 1, 1]), 2),
                   "in": s in MUQ, "long": bool(l114[s - 1])} for s in range(1, 115)]


def centre(mask):
    return [round(float(v), 2) for v in Z114[mask].mean(0)[:2]]


# the same two centres inside the 61 long surahs, on the components the chart draws (labels shuffled among the 61, seed 42)
Z61, g61 = Z114[l114], g114[l114]
gap61 = float(np.linalg.norm(Z61[g61].mean(0) - Z61[~g61].mean(0)))
r61 = np.random.default_rng(42)
nl61 = np.array([(lambda m: np.linalg.norm(Z61[m].mean(0) - Z61[~m].mean(0)))(r61.permutation(g61)) for _ in range(20_000)])
F["PCA114"] = {"longGap": [round(gap61, 3), round(float((np.sum(nl61 >= gap61) + 1) / 20_001), 3)],
               "share": [round(float(100 * v), 2) for v in sh114[:3]],
               "centres": {"letters": centre(g114), "others": centre(~g114), "longOthers": centre(l114 & ~g114), "short": centre(~l114)},
               "entropyShort": round(float(np.mean([ENT[s] for s in range(1, 115) if not l114[s - 1]])), 3)}
print("114 surahs: component shares", F["PCA114"]["share"], "| centres", F["PCA114"]["centres"], "| short-surah entropy", F["PCA114"]["entropyShort"])

# ---------------------------------------------------------------- write
js = ["// GENERATED by decode/site_data.py from the Tanzil simple-clean text and the Quranic Arabic Corpus",
      "// morphology of the same text. Do not edit by hand: change the script and run it again.", ""]
for k, v in F.items():
    js.append(f"export const {k} = {json.dumps(v, ensure_ascii=False)};")
(ROOT / "src/constants/facts.js").write_text("\n".join(js) + "\n", encoding="utf-8")
json.dump(F, open(ROOT / "decode/site_data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nwrote src/constants/facts.js (%d bytes) and decode/site_data.json" % (ROOT / "src/constants/facts.js").stat().st_size)
