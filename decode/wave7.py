#!/usr/bin/env python3
"""
decode/wave7.py - seventh wave (2026-12-11): the families, and a second route to the main
result. Quran-only, seed 42. Declared before running:

  R  Second route to wave 6 A: the same count taken from the plain text alone (no morphology
     file): a pointing word directly followed by the Book's names. Must give the same verses.
  N  The Book against the Recitation.
     N1 near/far against recitation/book. NOT blind: the pattern was noticed in wave 6's
        printed list before it was counted, so the p is descriptive.
     N2 which of the two names comes first within 15 words after the letters; are the
        "Recitation" surahs earlier than the "Book" surahs? Two clocks (traditional order,
        mean verse length). Surah level, and unit level (a family counts once).
  B  Families as booklets: does the end of one surah hook into the start of the next?
     Likeness = shared roots (rarer roots weigh more) between the last W words of surah s and
     the first W words of surah s+k. W = 40 and W = 15 (two widths, so x2).
     B1 every join where both surahs have 2W words or more: rank of k=1 among k=1..5.
        Drift check: k=2 among k=2..6. Placebo: the end of s against the start of s-1..s-5.
     B2 the 17 joins inside a letter family: is the true next surah the best-matching start
        among (a) the family's members, (b) all letter-surahs, (c) all surahs?
  F  Families in other registers (design of wave 5 K6/K7): verse-ending profile (last two
     letters), letter profile, cast of proper names (without God and the Recitation), and the
     whole vocabulary repeated for comparison. Same family minus different family: raw; with
     length and period out; with distance in the Book out as well. 20,000 label shuffles.
     Main reading = the last column, three new registers (x3).
  G  The three letter-surahs with no Book statement (3, 29, 30): are they "sign" surahs?
     Density of the word آية, rank among the 61 long surahs; chance = any three letter-surahs.
"""
import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

rng = np.random.default_rng(42)
corpus = load_corpus()
MUQ = list(MUQATTAAT_SURAHS)
OUT = {}
OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حم", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
BASE = {"المص": "الم", "المر": "الر", "طس": "طسم"}
FAM = {s: BASE.get(OPENER[s], OPENER[s]) for s in MUQ}
is_muq = np.array([(i + 1) in OPENER for i in range(114)])
length = np.array([s.char_count for s in corpus.surahs])
P61 = [int(i + 1) for i in np.where(length >= length[is_muq].min())[0]]
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{`", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآاا"))
KITAB, QURAN, AYA = "kita`b", "quro'aAn", "'aAyap"
META = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))["meta"]
ORDER = {s: META[str(s)]["order"] for s in range(1, 115)}
N_SIM = 20_000


def ar(b):
    return "".join(BWF.get(c, "") for c in b)


def head(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


def words(text):
    return [w for w in (normalize_to_rasm(x) for x in text.split()) if w]


def hyper_tail(N, K, n, k):
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(k, min(K, n) + 1)) / math.comb(N, n)


def nrank(vals, j):
    """Place of vals[j] among vals: 0 = the highest, 1 = the lowest; ties share."""
    x = vals[j]
    r = sum(v > x for v in vals) + 0.5 * (sum(v == x for v in vals) - 1)
    return r / (len(vals) - 1)


def rank_test(rows):
    """rows = list of (vals, j). Mean place of the true one; chance = any candidate in each row."""
    ob = float(np.mean([nrank(v, j) for v, j in rows]))
    sims = np.zeros(N_SIM)
    for v, _ in rows:
        allr = np.array([nrank(v, i) for i in range(len(v))])
        sims += rng.choice(allr, size=N_SIM)
    sims /= len(rows)
    return ob, float((np.sum(sims <= ob) + 1) / (N_SIM + 1))


# ---- the morphology file, word by word ----------------------------------------------------
Q = defaultdict(lambda: defaultdict(dict))
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    c = Q[s][v].setdefault(w, {"form": "", "lem": None, "root": None, "pos": None, "inl": False, "s": s, "v": v})
    c["form"] += form
    if feat.startswith("STEM"):
        c["inl"] = "POS:INL" in feat
        for f in feat.split("|"):
            if f.startswith("POS:"):
                c["pos"] = f[4:]
            elif f.startswith("LEM:"):
                c["lem"] = f[4:]
            elif f.startswith("ROOT:"):
                c["root"] = f[5:]
QV = {s: [ws for ws in ([Q[s][v][w] for w in sorted(Q[s][v]) if not Q[s][v][w]["inl"]] for v in sorted(Q[s])) if ws]
      for s in range(1, 115)}
FLAT = {s: [w for ws in QV[s] for w in ws] for s in range(1, 115)}
NW = {s: len(FLAT[s]) for s in range(1, 115)}
VL = {s: NW[s] / len(corpus.by_index(s).ayaat) for s in range(1, 115)}

# =============================================================================
head("R. SECOND ROUTE: the this/that count from the plain text, no morphology file")
# =============================================================================
PRE = "[وفبلكا]{0,3}"
NEAR_RE = re.compile(f"^{PRE}(هذا|هذه|هذان|هذين|هاتين|هاتان)$")
FAR_RE = re.compile(f"^{PRE}(ذلك|تلك|ذلكم|ذلكما|ذلكن|تلكم|تلكما)$")
NAME_RE = re.compile("^[وف]?[بلك]?(ال|ل)?(كتاب|قران)(ا|ه|نا|هم|كم|ك|ها|هما)?$")
SIGNS_RE = re.compile("^(ايات|ايت)$")


def raw_verses(s):
    out = []
    for k, a in enumerate(corpus.by_index(s).ayaat):
        w = words(a.raw)
        if s in OPENER and (k == 0 or (s == 42 and k == 1)):
            w = w[1:]
        out.append((k + 1, w))
    return out


RAW = {s: raw_verses(s) for s in range(1, 115)}
FIRSTV = {s: next(v for v, w in RAW[s] if w) for s in range(1, 115)}
rrows, loose = [], []
for s in range(1, 115):
    for v, w in RAW[s]:
        for i, x in enumerate(w[:-1]):
            dist = "near" if NEAR_RE.match(x) else ("far" if FAR_RE.match(x) else None)
            if not dist:
                continue
            n1 = w[i + 1]
            n2 = w[i + 2] if i + 2 < len(w) else ""
            name = n1 if NAME_RE.match(n1) else (n2 if SIGNS_RE.match(n1) and NAME_RE.match(n2) else None)
            if name:
                rrows.append({"ref": f"{s}:{v}", "dist": dist, "name": "recitation" if "قران" in name else "book",
                              "after": s in OPENER and v == FIRSTV[s] and i == 0, "text": " ".join(w[i:i + 3])})
            elif dist == "far" and any(NAME_RE.match(y) for y in w[i + 1:i + 4]):
                loose.append((f"{s}:{v}", " ".join(w[i:i + 4])))
W6 = {(r["ref"], r["dist"]) for r in json.load(open(ROOT / "decode/wave6_results.json", encoding="utf-8"))["A"]["rows"] if r["kind"] != "wide"}
R7 = {(r["ref"], r["dist"]) for r in rrows}
tab = Counter((r["dist"], r["after"]) for r in rrows)
n_far, n_near = tab[("far", True)] + tab[("far", False)], tab[("near", True)] + tab[("near", False)]
p = hyper_tail(n_far + n_near, n_far, tab[("far", True)] + tab[("near", True)], tab[("far", True)])
print(f"   plain text: far {n_far} uses, {tab[('far', True)]} directly after the letters; near {n_near} uses, {tab[('near', True)]} after the letters; p = {p:.2e}")
print(f"   same verses as the morphology route (wave 6): {R7 == W6}; only here: {sorted(R7 - W6)}; only there: {sorted(W6 - R7)}")
print(f"   far word with a Book name within three words but not next to it ({len(loose)}), for reading:")
for r in loose:
    print(f"        {r[0]:<7} {r[1]}")
OUT["R"] = {"far": n_far, "far_after": tab[("far", True)], "near": n_near, "near_after": tab[("near", True)], "p": p,
            "same_as_wave6": R7 == W6, "loose": loose}

# =============================================================================
head("N. THE BOOK AGAINST THE RECITATION")
# =============================================================================
DEEDS = {"18:49", "45:29"}
sel = [r for r in rrows if r["ref"] not in DEEDS]
t2 = Counter((r["dist"], r["name"]) for r in sel)
nb = t2[("far", "book")] + t2[("near", "book")]
nf = t2[("far", "book")] + t2[("far", "recitation")]
p = hyper_tail(len(sel), nb, nf, t2[("far", "book")])
print(f"   N1 (not blind). Pointing phrases for this revelation ({len(sel)}; the two record-of-deeds verses left out):")
print(f"        far : the Book {t2[('far', 'book')]}, the Recitation {t2[('far', 'recitation')]}")
print(f"        near: the Book {t2[('near', 'book')]}, the Recitation {t2[('near', 'recitation')]};   p = {p:.2e}")
print(f"        near + Book: {[r['ref'] + ' ' + r['text'] for r in sel if r['dist'] == 'near' and r['name'] == 'book']}")
print(f"        far + Recitation: {[r['ref'] + ' ' + r['text'] for r in sel if r['dist'] == 'far' and r['name'] == 'recitation']}")
OUT["N1"] = {"table": {f"{a} {b}": n for (a, b), n in t2.items()}, "p": p}

first_name = {}
for s in MUQ:
    first_name[s] = next(("recitation" if w["lem"] == QURAN else "book" for w in FLAT[s][:15] if w["lem"] in (KITAB, QURAN)), "none")
gQ = [s for s in MUQ if first_name[s] == "recitation"]
gK = [s for s in MUQ if first_name[s] == "book"]
g0 = [s for s in MUQ if first_name[s] == "none"]
print(f"\n   N2. First of the two names within 15 words after the letters: the Recitation {gQ}; the Book {gK}; neither {g0}")
N2 = {"recitation": gQ, "book": gK, "neither": g0}
for cn, clock in (("traditional order", ORDER), ("mean verse length", VL)):
    def auc(a, b):
        return float(np.mean([(clock[x] < clock[y]) + 0.5 * (clock[x] == clock[y]) for x in a for y in b]))
    ob = auc(gQ, gK)
    both = gQ + gK
    nl = np.array([auc(list(pp[:len(gQ)]), list(pp[len(gQ):])) for pp in (rng.permutation(both) for _ in range(N_SIM))])
    p_s = float((np.sum(nl >= ob) + 1) / (N_SIM + 1))
    # unit level: a family counts once (mean clock of its named members), a single surah counts once
    units = defaultdict(list)
    for s in both:
        units[FAM[s]].append(s)
    uval = {u: float(np.mean([clock[s] for s in ss])) for u, ss in units.items()}
    uq = [u for u, ss in units.items() if np.mean([first_name[s] == "recitation" for s in ss]) > 0.5]
    uk = [u for u in units if u not in uq]
    def uauc(a):
        b = [u for u in units if u not in a]
        return float(np.mean([(uval[x] < uval[y]) + 0.5 * (uval[x] == uval[y]) for x in a for y in b]))
    obu = uauc(uq)
    allc = [uauc(list(c)) for c in itertools.combinations(units, len(uq))]
    p_u = float(np.mean([x >= obu for x in allc]))
    print(f"        {cn:<18}: a Recitation surah is earlier than a Book surah in {ob:.3f} of pairs (surah-level p = {p_s:.5f}); "
          f"by unit {obu:.3f} ({len(uq)} Recitation units {uq} against {len(uk)}; exact p = {p_u:.4f})")
    N2[cn] = {"auc": ob, "p_surah": p_s, "auc_unit": obu, "p_unit": p_u, "units_recitation": uq, "units_book": uk}
OUT["N2"] = N2

# =============================================================================
head("B. FAMILIES AS BOOKLETS: does the end of one surah hook into the start of the next?")
# =============================================================================
df, NV = Counter(), 0
for s in range(1, 115):
    for ws in QV[s]:
        NV += 1
        for r in {w["root"] for w in ws if w["root"]}:
            df[r] += 1
idf = {r: math.log(NV / n) for r, n in df.items()}
RSEQ = {s: [w["root"] for w in FLAT[s]] for s in range(1, 115)}


def like(A, B_):
    if not A or not B_:
        return 0.0
    return sum(idf[r] ** 2 for r in A & B_) / math.sqrt(sum(idf[r] ** 2 for r in A) * sum(idf[r] ** 2 for r in B_))


FAMJ = [(s, s + 1) for s in MUQ if (s + 1) in OPENER and FAM[s] == FAM[s + 1]]
print(f"   joins inside a letter family ({len(FAMJ)}): {FAMJ}")
B = {}
for W in (40, 15):
    TAIL = {s: {r for r in RSEQ[s][-W:] if r} for s in range(1, 115)}
    HEAD = {s: {r for r in RSEQ[s][:W] if r} for s in range(1, 115)}
    J = np.zeros((115, 115))
    for a in range(1, 115):
        for b in range(1, 115):
            if a != b:
                J[a, b] = like(TAIL[a], HEAD[b])
    ok = [s for s in range(1, 114) if NW[s] >= 2 * W and NW[s + 1] >= 2 * W]
    fwd = [([J[s, s + k] for k in range(1, 6)], 0) for s in ok if s + 5 <= 114]
    drift = [([J[s, s + k] for k in range(2, 7)], 0) for s in ok if s + 6 <= 114]
    back = [([J[s, s - k] for k in range(1, 6)], 0) for s in ok if s - 5 >= 1]
    prof_f = [float(np.mean([J[s, s + k] for s in ok if s + 6 <= 114])) for k in range(1, 7)]
    prof_b = [float(np.mean([J[s, s - k] for s in ok if s - 6 >= 1])) for k in range(1, 7)]
    r1, p1 = rank_test(fwd)
    r2, p2 = rank_test(drift)
    r3, p3 = rank_test(back)
    print(f"\n   W = {W} words. Joins with both surahs long enough: {len(ok)}")
    print(f"      B1 end of s against the start of s+1..s+6, mean likeness: {[round(x, 4) for x in prof_f]}")
    print(f"         place of the next surah among the next five (0 best, 1 worst, 0.5 chance): {r1:.3f}; p = {p1:.5f}")
    print(f"         drift check, s+2 among s+2..s+6: {r2:.3f}; p = {p2:.5f}")
    print(f"         placebo, end of s against the start of s-1..s-6: {[round(x, 4) for x in prof_b]}; place of s-1 among five: {r3:.3f}; p = {p3:.5f}")
    B[f"W{W} B1"] = {"n": len(ok), "profile_forward": prof_f, "profile_backward": prof_b, "next_place": r1, "p": p1,
                     "drift_place": r2, "p_drift": p2, "placebo_place": r3, "p_placebo": p3}
    famrows = [([J[s, s + k] for k in range(1, 6)], 0) for s, _ in FAMJ]
    otherrows = [([J[s, s + k] for k in range(1, 6)], 0) for s in ok if s + 5 <= 114 and (s, s + 1) not in FAMJ]
    ra, pa = rank_test(famrows)
    ro, po = rank_test(otherrows)
    print(f"      B2 the 17 family joins, next surah among the next five: {ra:.3f}; p = {pa:.5f}   (all other joins: {ro:.3f}; p = {po:.5f})")
    res = {"next_five": {"place": ra, "p": pa}, "other_joins_next_five": {"place": ro, "p": po}}
    for nm, cand in (("among the family's members", lambda s: [t for t in MUQ if FAM[t] == FAM[s] and t != s]),
                     ("among all letter-surahs", lambda s: [t for t in MUQ if t != s]),
                     ("among all surahs", lambda s: [t for t in range(1, 115) if t != s])):
        rows = []
        for s, t in FAMJ:
            cs = cand(s)
            rows.append(([J[s, x] for x in cs], cs.index(t)))
        rr, pp = rank_test(rows)
        print(f"         true next surah {nm:<28}: place {rr:.3f}; p = {pp:.5f}")
        res[nm] = {"place": rr, "p": pp}
    rows = [([J[s, x] for x in range(1, 115) if x != s], s if s + 1 > s else 0) for s in ok if (s, s + 1) not in FAMJ]
    rows = [(v, (s + 1) - 1 - (1 if s < s + 1 else 0)) for (v, _), s in zip(rows, [s for s in ok if (s, s + 1) not in FAMJ])]
    rr, pp = rank_test(rows)
    print(f"         for comparison, every other join, true next surah among all surahs: place {rr:.3f}; p = {pp:.5f}")
    res["other joins among all surahs"] = {"place": rr, "p": pp}
    B[f"W{W} B2"] = res
    if W == 40:
        print("      the family joins, read (shared roots, rarest first):")
        fj = []
        for s, t in FAMJ:
            sh = sorted(TAIL[s] & HEAD[t], key=lambda r: -idf[r])
            fam = [x for x in MUQ if FAM[x] == FAM[s] and x != s]
            pl = nrank([J[s, x] for x in fam], fam.index(t))
            print(f"        {s:>3} -> {t:<3} {OPENER[s]:<5} likeness {J[s, t]:.3f}; place in family {pl:.2f}; shared: {' '.join(ar(r) for r in sh[:8])}")
            fj.append({"join": [s, t], "likeness": float(J[s, t]), "place_in_family": pl, "shared": [ar(r) for r in sh]})
        B["family joins"] = fj
        top = sorted(((J[s, s + 1], s) for s in ok), reverse=True)[:14]
        print("      the strongest joins in the whole Book (W = 40):")
        for val, s in top:
            sh = sorted(TAIL[s] & HEAD[s + 1], key=lambda r: -idf[r])
            print(f"        {s:>3} -> {s + 1:<3} {OPENER.get(s, '-'):<5}{OPENER.get(s + 1, '-'):<6} {val:.3f}  {' '.join(ar(r) for r in sh[:8])}")
        B["top joins"] = [[int(s), float(val)] for val, s in top]
        for s in (38, 39):
            sh = sorted(TAIL[s] & HEAD[s + 1], key=lambda r: -idf[r])
            print(f"      surah 39's joins: {s} -> {s + 1}: likeness {J[s, s + 1]:.3f}; shared: {' '.join(ar(r) for r in sh[:8])}")
OUT["B"] = B

# =============================================================================
head("F. FAMILIES IN OTHER REGISTERS: verse endings, letters, cast, vocabulary")
# =============================================================================
def hell(M):
    P = np.sqrt(M / np.maximum(M.sum(1, keepdims=True), 1))
    n = np.linalg.norm(P, axis=1, keepdims=True)
    n[n == 0] = 1
    P = P / n
    return P @ P.T


endc, letc, pnc, lemc = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
for s in MUQ:
    for _, w in RAW[s]:
        if w:
            endc[s][w[-1][-2:]] += 1
            for x in w:
                letc[s].update(ch for ch in x if ch in BASE_28)
    for w in FLAT[s]:
        if w["lem"]:
            lemc[s][w["lem"]] += 1
            if w["pos"] == "PN":
                pnc[s][w["lem"]] += 1
pn_all = Counter()
for s in MUQ:
    pn_all.update(pnc[s])
print("   commonest proper names in the 29:", [(ar(k), n) for k, n in pn_all.most_common(8)])
EXCL = {k for k in pn_all if ar(k) in ("الله", "اللهم", "ٱلله") or k in ("{ll~ah", "quro'aAn", "{ll~ahum~a")}
print("   left out of the cast:", [ar(k) for k in EXCL])
allc = Counter()
for s in range(1, 115):
    allc.update(w["lem"] for w in FLAT[s] if w["lem"])
STOP = {w for w, _ in allc.most_common(30)}


def mat(cnt, keys):
    return np.array([[cnt[s][k] for k in keys] for s in MUQ], float)


S_end = hell(mat(endc, sorted({k for s in MUQ for k in endc[s]})))
L = mat(letc, list(BASE_28))
L = np.sqrt(L / L.sum(1, keepdims=True))
L -= L.mean(0)
L /= np.linalg.norm(L, axis=1, keepdims=True)
S_let = L @ L.T
S_pn = hell(mat(pnc, sorted({k for s in MUQ for k in pnc[s]} - EXCL)))
S_voc = hell(mat(lemc, sorted({k for s in MUQ for k in lemc[s]} - STOP)))
iu = np.triu_indices(29, 1)
vlall = np.array([VL[s] for s in range(1, 115)])
cr = np.argsort(np.argsort(vlall))[[s - 1 for s in MUQ]].astype(float)
lw = np.log([NW[s] for s in MUQ])
num = np.array(MUQ, float)
D1 = np.column_stack([np.ones(len(iu[0])), np.abs(cr[iu[0]] - cr[iu[1]]), np.abs(lw[iu[0]] - lw[iu[1]])])
D2 = np.column_stack([D1, np.log(np.abs(num[iu[0]] - num[iu[1]]))])
lab = np.array([FAM[s] for s in MUQ])
perms = [rng.permutation(lab) for _ in range(N_SIM)]
Fo = {}
for nm, S in (("verse endings (last two letters)", S_end), ("letter profile", S_let), ("cast of proper names", S_pn), ("whole vocabulary (wave 5, repeated)", S_voc)):
    v = S[iu]
    line = f"   {nm:<38}"
    Fo[nm] = {}
    for vn, val in (("raw", v), ("length+period out", v - D1 @ np.linalg.lstsq(D1, v, rcond=None)[0]),
                    ("+distance in Book out", v - D2 @ np.linalg.lstsq(D2, v, rcond=None)[0])):
        def stat(lb):
            same = lb[iu[0]] == lb[iu[1]]
            return val[same].mean() - val[~same].mean()
        ob = stat(lab)
        nl = np.array([stat(lb) for lb in perms])
        pv = float((np.sum(nl >= ob) + 1) / (N_SIM + 1))
        line += f" | {vn}: {ob:+.4f} (p {pv:.4f})"
        Fo[nm][vn] = {"diff": float(ob), "p": pv}
    print(line)
print("   per family, verse endings, raw likeness inside the family against family-to-others:")
for fam in ("الم", "الر", "طسم", "حم"):
    idx = [i for i, s in enumerate(MUQ) if FAM[s] == fam]
    oth = [i for i in range(29) if i not in idx]
    ins = np.mean([S_end[a, b] for a in idx for b in idx if a < b])
    out = np.mean([S_end[a, b] for a in idx for b in oth])
    topend = Counter()
    for i in idx:
        topend.update(endc[MUQ[i]])
    print(f"        {fam:<5} inside {ins:.3f}, to others {out:.3f}; commonest endings: {[(k, n) for k, n in topend.most_common(5)]}")
OUT["F"] = Fo

# =============================================================================
head("G. SURAHS 3, 29, 30 (letters, no Book statement): are they 'sign' surahs?")
# =============================================================================
dens = {s: sum(w["lem"] == AYA for w in FLAT[s]) / NW[s] for s in P61}
order61 = sorted(P61, key=lambda s: -dens[s])
rk = {s: order61.index(s) + 1 for s in P61}
three = [3, 29, 30]
ob = float(np.mean([rk[s] for s in three]))
allm = [float(np.mean([rk[s] for s in c])) for c in itertools.combinations(MUQ, 3)]
p = float(np.mean([x <= ob for x in allm]))
print(f"   density of the word آية, rank among the 61 long surahs (1 = densest): " + ", ".join(f"S.{s} rank {rk[s]} ({1000 * dens[s]:.1f} per 1000 words)" for s in three))
print(f"   mean rank {ob:.1f}; any three letter-surahs do as well in {p:.4f} of cases")
print(f"   the ten densest: {[(s, OPENER.get(s, '-'), round(1000 * dens[s], 1)) for s in order61[:10]]}")
OUT["G"] = {"ranks": {s: rk[s] for s in three}, "mean_rank": ob, "p": p, "top10": order61[:10]}

json.dump(OUT, open(ROOT / "decode/wave7_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\nsaved decode/wave7_results.json")
