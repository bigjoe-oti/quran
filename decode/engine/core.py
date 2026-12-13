#!/usr/bin/env python3
"""
decode/engine/core.py - shared ground for the search engine (2026-12-12). Quran-only.

What every stage shares:
  * the text: Tanzil simple-clean through forensic/quran_forensic.py (letters folded to 28),
    with the opening letters themselves taken out of every surah's text, so that no measure
    can match an opener to its own surah through the opener's own letters;
  * the morphology: Quranic Arabic Corpus 0.4 (roots, lemmas, word classes, vowelled forms);
  * the surah facts: length, traditional place, Meccan / Medinan (Tanzil metadata);
  * the labels: 14 openers on 29 surahs, as 14 "slots" (an opener and the surahs carrying it);
  * blind development: unless ENGINE_REAL=1 is set, every stage runs on DECOY labels (a fixed
    scramble). The grid of a stage is frozen on the decoy; the real labels are run once and
    the stage file's hash is stored with the result;
  * the one test: min-p over all cells of a stage against the same search in stand-in worlds.
"""
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENG = ROOT / "decode" / "engine"
RES = ENG / "results"
RES.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import BASE_28, MUQATTAAT_SURAHS, load_corpus, normalize_to_rasm  # noqa: E402

REAL = os.environ.get("ENGINE_REAL") == "1"
SEED = 42
LETTERS = "".join(BASE_28)
LIDX = {ch: i for i, ch in enumerate(LETTERS)}

OPENER = {2: "الم", 3: "الم", 7: "المص", 10: "الر", 11: "الر", 12: "الر", 13: "المر",
          14: "الر", 15: "الر", 19: "كهيعص", 20: "طه", 26: "طسم", 27: "طس", 28: "طسم",
          29: "الم", 30: "الم", 31: "الم", 32: "الم", 36: "يس", 38: "ص", 40: "حم",
          41: "حم", 42: "حمعسق", 43: "حم", 44: "حم", 45: "حم", 46: "حم", 50: "ق", 68: "ن"}
MUQ = list(MUQATTAAT_SURAHS)
assert sorted(OPENER) == MUQ
OPENERS = list(dict.fromkeys(OPENER[s] for s in MUQ))          # the 14, in Book order of first use
assert len(OPENERS) == 14
SLOT_SURAHS = [[s for s in MUQ if OPENER[s] == o] for o in OPENERS]
BASE = {"المص": "الم", "المر": "الر", "طس": "طسم", "حمعسق": "حم"}
FAMILY = {s: BASE.get(OPENER[s], OPENER[s]) for s in MUQ}
MUQ_LETTERS = "".join(dict.fromkeys("".join(OPENERS)))
assert len(MUQ_LETTERS) == 14

BW = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{`", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآاا"))


def bw_to_rasm(s):
    """A Buckwalter string (a root or a lemma) as letters of the 28."""
    return normalize_to_rasm("".join(BW.get(ch, "") for ch in s).replace("ء", "ا"))


# ---------------------------------------------------------------------------------- text
def load_text():
    """Per surah: verses as lists of words (28-letter skeleton), opening letters removed."""
    corpus = load_corpus()
    out = {}
    for su in corpus.surahs:
        verses = []
        for a in su.ayaat:
            words = [w for w in (normalize_to_rasm(t) for t in a.raw.split()) if w]
            if su.index in OPENER and a.aya == 1:
                words = words[1:]                                 # the letters themselves
            if su.index == 42 and a.aya == 2:
                words = words[1:]                                 # عسق
            if words:
                verses.append(words)
        out[su.index] = verses
    return out


def load_morph():
    """Per surah: verses as lists of words; a word = dict(form, pos, root, lem). Letters dropped."""
    path = ROOT / "forensic" / "phase3d_data" / "qac-morphology.txt"
    words = defaultdict(lambda: {"form": "", "pos": None, "root": None, "lem": None, "inl": False})
    order = []
    for line in open(path, encoding="utf-8"):
        if not line.startswith("("):
            continue
        loc, form, tag, feats = line.rstrip("\n").split("\t")
        s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
        key = (s, v, w)
        if key not in words:
            order.append(key)
        d = words[key]
        d["form"] += form
        if "STEM" in feats:
            d["pos"] = tag
            for f in feats.split("|"):
                if f.startswith("ROOT:"):
                    d["root"] = f[5:]
                elif f.startswith("LEM:"):
                    d["lem"] = f[4:]
            if tag == "INL":
                d["inl"] = True
    out = defaultdict(lambda: defaultdict(list))
    for key in order:
        if not words[key]["inl"]:
            out[key[0]][key[1]].append(words[key])
    return {s: [out[s][v] for v in sorted(out[s])] for s in range(1, 115)}


def load_meta():
    meta = json.load(open(ROOT / "decode" / "wave3_inputs.json", encoding="utf-8"))["meta"]
    return {s: meta[str(s)] for s in range(1, 115)}


# -------------------------------------------------------------------------------- labels
def decoy_slot_perm():
    """The fixed scramble used while a stage is being built: which opener sits on which slot."""
    r = np.random.default_rng(20261212)
    while True:
        p = r.permutation(14)
        if not (p == np.arange(14)).any():
            return p


def slot_openers():
    """The opener on each of the 14 slots: the real one, or the decoy scramble."""
    if REAL:
        return list(OPENERS)
    p = decoy_slot_perm()
    return [OPENERS[j] for j in p]


def banner(stage):
    mode = "REAL LABELS" if REAL else "DECOY labels (blind development)"
    print(f"=== {stage} | {mode} ===")


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


# --------------------------------------------------------------------------------- stats
def perm_p(real, null):
    """One-sided p for each cell: share of worlds at least as large as the real value."""
    real = np.asarray(real, float)
    null = np.asarray(null, float)
    return (1 + (null >= real[None, :] - 1e-12).sum(0)) / (null.shape[0] + 1)


def minp_familywise(real, null):
    """
    The one test. real: [cells]; null: [worlds, cells]; larger = more extreme.
    Each world's own cells are ranked against all worlds, so a world is searched exactly as
    the real Book is. Returns per-cell p, the real min-p, and the family-wise p: the share of
    worlds whose best cell is at least as good as the real best cell.
    """
    real = np.asarray(real, float)
    null = np.asarray(null, float)
    allv = np.vstack([real[None, :], null])                        # [1 + B, cells]
    n = allv.shape[0]
    order = np.sort(allv, axis=0)                                  # ascending per cell
    # number of rows >= value, per entry
    ge = n - np.stack([np.searchsorted(order[:, j], allv[:, j] - 1e-12, side="left")
                       for j in range(allv.shape[1])], axis=1)
    p = ge / n
    minp = p.min(axis=1)
    fw = float((minp <= minp[0] + 1e-15).mean())
    return p[0], float(minp[0]), fw


def save(name, obj, stage_file):
    obj = dict(obj)
    obj["_mode"] = "real" if REAL else "decoy"
    obj["_stage_hash"] = file_hash(stage_file)
    obj["_core_hash"] = file_hash(__file__)
    suffix = "" if REAL else "_decoy"
    path = RES / f"{name}{suffix}.json"
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved {path}")
    return path


# ------------------------------------------------------------- families and membership worlds
FAMS = list(dict.fromkeys(FAMILY[s] for s in MUQ))                 # base families, Book order
FAM_REAL = np.array([FAMS.index(FAMILY[s]) for s in MUQ])          # one id per letter-surah, Book order


def _runs(lab):
    out = []
    for x in lab:
        if out and out[-1][0] == x:
            out[-1][1] += 1
        else:
            out.append([int(x), 1])
    return out


def block_worlds(rng, n):
    """
    Stand-in worlds that keep the Book's layout: the letter-surahs stay in Book order and the
    families stay unbroken runs of the same sizes, but the runs are dealt out in a new order.
    A family is then a stretch of neighbouring surahs, as in the real Book, only elsewhere.
    """
    runs = _runs(FAM_REAL)
    out = np.empty((n, len(MUQ)), dtype=int)
    for b in range(n):
        o = rng.permutation(len(runs))
        out[b] = np.concatenate([np.full(runs[k][1], runs[k][0]) for k in o])
    return out


def family_labels():
    """Family id of each letter-surah (Book order): real, or a fixed decoy (one block world)."""
    if REAL:
        return FAM_REAL.copy()
    r = np.random.default_rng(20261213)
    while True:
        lab = block_worlds(r, 1)[0]
        if (lab != FAM_REAL).mean() > 0.6:
            return lab


def strata(long_surahs, size, meta):
    """Comparable surahs: Meccan / Medinan, and within each, thirds by length."""
    size = np.array([size[s] for s in long_surahs], float)
    mec = np.array([meta[s]["type"] == "Meccan" for s in long_surahs])
    st = np.zeros(len(long_surahs), dtype=int)
    for k, m in enumerate((mec, ~mec)):
        q = np.quantile(size[m], [1 / 3, 2 / 3])
        st[m] = 3 * k + np.searchsorted(q, size[m])
    return st


def member_worlds(rng, n, st, member):
    """Stand-in worlds for 'which surahs carry letters': the same number in every stratum."""
    out = np.zeros((n, len(st)), dtype=bool)
    for g in np.unique(st):
        ix = np.where(st == g)[0]
        k = int(member[ix].sum())
        for b in range(n):
            out[b, rng.choice(ix, k, replace=False)] = True
    return out


def members(long_surahs, st):
    """Which long surahs carry letters: real, or a fixed decoy drawn within the strata."""
    real = np.array([s in OPENER for s in long_surahs])
    if REAL:
        return real
    r = np.random.default_rng(20261214)
    return member_worlds(r, 1, st, real)[0]


if __name__ == "__main__":
    text, morph, meta = load_text(), load_morph(), load_meta()
    nw = {s: sum(len(v) for v in text[s]) for s in text}
    print("surahs", len(text), "words", sum(nw.values()), "| morph words", sum(len(v) for s in morph for v in morph[s]))
    print("openers", OPENERS)
    print("slots", SLOT_SURAHS)
    print("S.2 v1:", text[2][0][:6], "| S.42 first verse:", text[42][0][:5], "| S.38:", text[38][0][:4])
    print("S.2 morph first:", [(w["form"], w["pos"], w["root"]) for w in morph[2][0][:3]])
    print("decoy perm", decoy_slot_perm().tolist())
