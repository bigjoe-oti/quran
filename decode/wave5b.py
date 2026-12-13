#!/usr/bin/env python3
"""
decode/wave5b.py - knock-downs for wave 5 (2026-12-11). Quran-only, seed 42. Declared:

  K1 "A revelation word right after the letters": first 1, 2, 3 words, narrow and wide list,
     letters against the other long surahs and against all others, with the lists.
  K2 Same period only: surahs at places 38-66 of the traditional order (the wave-3 window).
  K3 The wide list with each root left out in turn (first two words).
  K4 The letter-surahs that fail it: are they one family?
  K5 The plain rule "long surah whose first two words name the revelation", and how well
     simple facts pick the 29 with it (held-out, same fit as wave 3 T9).
  K6 Same family, whole vocabulary: alike beyond length and period? (labels shuffled;
     again without immediate neighbours)
  K7 (added after K6 came out) Is K6 only nearness in the Book? The same with distance in
     the Book also taken out, and الم across its two blocks (2, 3, 7 against 29-32).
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
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
BASE = {"المص": "الم", "المر": "الر", "طس": "طسم"}
IN = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))
order = np.array([IN["meta"][str(i + 1)]["order"] for i in range(114)])
is_med = np.array([IN["meta"][str(i + 1)]["type"] == "Medinan" for i in range(114)])
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs])
pool = length >= length[is_muq].min()
BOOK = ["كتاب", "قران", "الذكر", "تنزيل", "ايات"]
WIDE = {"ktb": "book", "qrA": "recitation", "nzl": "sending down", "wHy": "inspiration", "*kr": "reminder",
        "Ayy": "sign", "qlm": "pen", "sTr": "writing"}
OUT = {}


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def words(text):
    return [w for w in (normalize_to_rasm(x) for x in text.split()) if w]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


FLAT = {}
for s in range(1, 115):
    out = []
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = words(a.raw)
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            w = w[1:]
        out += w
    FLAT[s] = out
Q = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {"roots": set(), "lem": None, "inl": False})))
lem = defaultdict(Counter)
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, _f, _t, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    cell = Q[s][v][w]
    cell["inl"] |= "POS:INL" in feat
    for f in feat.split("|"):
        if f.startswith("ROOT:"):
            cell["roots"].add(f[5:])
        elif f.startswith("LEM:"):
            cell["lem"] = f[4:]
            lem[s][f[4:]] += 1
QFLAT = {s: [Q[s][v][w] for v in sorted(Q[s]) for w in sorted(Q[s][v]) if not Q[s][v][w]["inl"]] for s in range(1, 115)}


def narrow(s, n):
    return any(any(k in w for k in BOOK) for w in FLAT[s][:n])


def wide(s, n, roots=frozenset(WIDE)):
    return any((c["roots"] & roots) or (c["lem"] == "furoqaAn") for c in QFLAT[s][:n])


longnon = [s for s in range(1, 115) if pool[s - 1] and s not in OPENER]
allnon = [s for s in range(1, 115) if s not in OPENER]

# =============================================================================
head("K1. A REVELATION WORD IN THE FIRST 1, 2, 3 WORDS")
# =============================================================================
K1 = {}
for nm, fn in (("narrow", narrow), ("wide", wide)):
    for n in (1, 2, 3):
        a, b, c = [s for s in MUQ if fn(s, n)], [s for s in longnon if fn(s, n)], [s for s in allnon if fn(s, n)]
        p = hyper_tail(61, len(a) + len(b), 29, len(a))
        print(f"   {nm:<6} first {n} word(s): letters {len(a)} of 29 (without: {[s for s in MUQ if s not in a]}); "
              f"other long {len(b)} of 32 {b}; all others {len(c)} of 85 {c}; p (vs long) = {p:.2e}")
        K1[f"{nm} {n}"] = {"letters": len(a), "long": b, "all": c, "p": p}
OUT["K1"] = K1

# =============================================================================
head("K2. SAME PERIOD ONLY (places 38-66 of the traditional order)")
# =============================================================================
win = [s for s in range(1, 115) if 38 <= order[s - 1] <= 66]
for nm, fn in (("narrow", narrow), ("wide", wide)):
    a = [s for s in win if s in OPENER and fn(s, 2)]
    b = [s for s in win if s not in OPENER and fn(s, 2)]
    nl, nn = sum(s in OPENER for s in win), sum(s not in OPENER for s in win)
    p = hyper_tail(len(win), len(a) + len(b), nl, len(a))
    print(f"   {nm:<6} first two words: letters {len(a)} of {nl}; others in the window {len(b)} of {nn} {b} "
          f"(the others are {[s for s in win if s not in OPENER]}); p = {p:.2e}")
    OUT[f"K2 {nm}"] = {"letters": len(a), "of": nl, "others": b, "of_others": nn, "p": p}

# =============================================================================
head("K3. THE WIDE LIST WITH EACH ROOT LEFT OUT (first two words)")
# =============================================================================
for r, gloss in WIDE.items():
    rs = frozenset(set(WIDE) - {r})
    a, b = [s for s in MUQ if wide(s, 2, rs)], [s for s in longnon if wide(s, 2, rs)]
    print(f"   without {gloss:<12}: letters {len(a)} of 29 (lost {[s for s in MUQ if wide(s, 2) and s not in a]}); other long {len(b)} of 32; "
          f"p = {hyper_tail(61, len(a) + len(b), 29, len(a)):.2e}")
core = frozenset({"ktb", "qrA", "nzl", "Ayy"})
a, b = [s for s in MUQ if wide(s, 2, core)], [s for s in longnon if wide(s, 2, core)]
print(f"   only book, recitation, sending down, sign: letters {len(a)} of 29 (without {[s for s in MUQ if s not in a]}); other long {len(b)} of 32 {b}; "
      f"p = {hyper_tail(61, len(a) + len(b), 29, len(a)):.2e}")
OUT["K3 core"] = {"letters": len(a), "long": b}

# =============================================================================
head("K4. THE LETTER-SURAHS THAT FAIL IT: ONE FAMILY?")
# =============================================================================
fail = [s for s in MUQ if not wide(s, 2)]
famc = Counter(BASE.get(OPENER[s], OPENER[s]) for s in MUQ)
print(f"   failing: {[(s, OPENER[s]) for s in fail]}")
for f, n in famc.items():
    k = sum(BASE.get(OPENER[s], OPENER[s]) == f for s in fail)
    if k:
        p = hyper_tail(29, n, len(fail), k)
        big = sum(v >= len(fail) for v in famc.values())
        print(f"   family {f}: {k} of the {len(fail)} failures, family size {n}; p = {p:.4f}; x{big} families large enough = {min(1, p * big):.3f}")
        OUT["K4"] = {"family": f, "k": k, "p": p, "families": big}

# =============================================================================
head("K5. THE PLAIN RULE, AND HOW WELL SIMPLE FACTS PICK THE 29")
# =============================================================================
imm = np.array([wide(s, 2) for s in range(1, 115)])
immn = np.array([narrow(s, 2) for s in range(1, 115)])
for nm, flag in (("wide list", imm), ("narrow list", immn)):
    for gn, g in (("long", pool), ("all 114", np.ones(114, bool))):
        r = g & flag
        print(f"   {nm}, {gn}: rule picks {int(r.sum())}: {int((r & is_muq).sum())} with letters, without: {[int(i + 1) for i in np.where(r & ~is_muq)[0]]}; "
              f"letters missed: {[int(i + 1) for i in np.where(is_muq & ~r)[0]]}")
zl = (np.log(length) - np.log(length).mean()) / np.log(length).std()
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
    return (r[y == 1].sum() - 29 * 30 / 2) / (29 * 85), int(((sc > 0) == (y == 1)).sum()), sc


K5 = {}
for nm, cols in (("length", [zl]), ("length + revelation word in the first two (narrow)", [zl, immn.astype(float)]),
                 ("length + revelation word in the first two (wide)", [zl, imm.astype(float)]),
                 ("length + Meccan + the same (wide)", [zl, (~is_med).astype(float), imm.astype(float)])):
    auc, right, sc = loo_auc(cols)
    wrong = [int(i + 1) for i in np.where((sc > 0) != (y == 1))[0]]
    print(f"   {nm:<52} AUC (held-out) {auc:.3f}; right {right} of 114; wrong: {wrong}")
    K5[nm] = {"auc": float(auc), "right": right, "wrong": wrong}
OUT["K5"] = K5

# =============================================================================
head("K6. SAME FAMILY, WHOLE VOCABULARY: alike beyond length and period?")
# =============================================================================
allc = Counter()
for s in lem:
    allc.update(lem[s])
STOP = {w for w, _ in allc.most_common(30)}
vocab = sorted({w for s in MUQ for w in lem[s]} - STOP)
P = np.array([[lem[s][w] for w in vocab] for s in MUQ], float)
P = np.sqrt(P / P.sum(1, keepdims=True))
P /= np.linalg.norm(P, axis=1, keepdims=True)
S = P @ P.T
iu = np.triu_indices(29, 1)
vl = np.array([len(FLAT[s]) / len([a for a in corpus.by_index(s).ayaat]) for s in range(1, 115)])
cr = np.argsort(np.argsort(vl))[[s - 1 for s in MUQ]].astype(float)
lw = np.log([len(FLAT[s]) for s in MUQ])
D = np.column_stack([np.ones(len(iu[0])), np.abs(cr[iu[0]] - cr[iu[1]]), np.abs(lw[iu[0]] - lw[iu[1]])])
res = S[iu] - D @ np.linalg.lstsq(D, S[iu], rcond=None)[0]
lab = np.array([BASE.get(OPENER[s], OPENER[s]) for s in MUQ])
far = np.abs(np.array(MUQ)[iu[0]] - np.array(MUQ)[iu[1]]) >= 2
for vn, val in (("raw", S[iu]), ("length and period out", res)):
    for nm, mask in (("all pairs", np.ones(len(far), bool)), ("not immediate neighbours", far)):
        def stat(lb):
            same = lb[iu[0]] == lb[iu[1]]
            return val[same & mask].mean() - val[~same & mask].mean()
        ob = stat(lab)
        nl = np.array([stat(rng.permutation(lab)) for _ in range(20_000)])
        p = (np.sum(nl >= ob) + 1) / 20_001
        print(f"   {vn:<22} {nm:<25} same family minus different: {ob:+.4f}; p = {p:.5f}")
        OUT[f"K6 {vn} {nm}"] = {"diff": float(ob), "p": float(p)}

# =============================================================================
head("K7. IS K6 ONLY NEARNESS IN THE BOOK?")
# =============================================================================
num = np.array(MUQ, float)
D2 = np.column_stack([D, np.log(np.abs(num[iu[0]] - num[iu[1]]))])
res2 = S[iu] - D2 @ np.linalg.lstsq(D2, S[iu], rcond=None)[0]
same = lab[iu[0]] == lab[iu[1]]
for nm, mask in (("all pairs", np.ones(len(far), bool)), ("not immediate neighbours", far)):
    def stat2(lb):
        sm = lb[iu[0]] == lb[iu[1]]
        return res2[sm & mask].mean() - res2[~sm & mask].mean()
    ob = stat2(lab)
    nl = np.array([stat2(rng.permutation(lab)) for _ in range(20_000)])
    p = (np.sum(nl >= ob) + 1) / 20_001
    print(f"   length, period and distance in the Book out, {nm:<25}: same family minus different {ob:+.4f}; p = {p:.5f}")
    OUT[f"K7 {nm}"] = {"diff": float(ob), "p": float(p)}
ia, ib = np.array(MUQ)[iu[0]], np.array(MUQ)[iu[1]]
blocks = np.isin(ia, (2, 3, 7)) & np.isin(ib, (29, 30, 31, 32))
gap = np.abs(ia - ib)
ctrl = ~same & (gap >= 22) & (gap <= 30)
print(f"   الم across its two blocks ({int(blocks.sum())} pairs, 22 to 30 surahs apart): likeness with length and period out {res[blocks].mean():+.4f}; "
      f"pairs of different families equally far apart ({int(ctrl.sum())} pairs): {res[ctrl].mean():+.4f}")
near_same = same & (gap <= 6)
near_diff = ~same & (gap <= 6)
print(f"   within 6 surahs of each other: same family {res[near_same].mean():+.4f} ({int(near_same.sum())} pairs); different families {res[near_diff].mean():+.4f} ({int(near_diff.sum())} pairs)")
OUT["K7 blocks"] = {"alm_across": float(res[blocks].mean()), "control": float(res[ctrl].mean()),
                    "near_same": float(res[near_same].mean()), "near_diff": float(res[near_diff].mean())}

json.dump(OUT, open(ROOT / "decode/wave5b_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\nsaved decode/wave5b_results.json")
