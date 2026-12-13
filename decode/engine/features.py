#!/usr/bin/env python3
"""
decode/engine/features.py - one table of surah features for the engine. Quran-only.
Every feature is computed without the opening letters (core.load_text / core.load_morph).
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import core  # noqa: E402

CONS_SKIP = set("^@[],.#_\";!-+%:{o")


def cv(forms):
    """A verse (vowelled forms, Buckwalter) as a string of C (consonant), v (short vowel), V (length)."""
    out = []
    s = "".join(forms).replace("ll~ah", "ll~aAh").replace("lil~ah", "lil~aAh")   # the Name: long a, unwritten
    if s.startswith("{"):
        out += ["C", "v"]                                  # a joining alif is sounded at a verse's start
    n = len(s)
    for i, ch in enumerate(s):
        prev = out[-1] if out else ""
        nxt = s[i + 1] if i + 1 < n else ""
        if ch in "aiu":
            out.append("v")
        elif ch in "FNK":
            out += ["v", "C"]
        elif ch == "~":
            out.append("C")
        elif ch == "A":
            if prev == "v":
                out.append("V")
        elif ch == "`":
            if prev == "v":
                out.append("V")
            elif prev != "V":
                out += ["v", "V"]
        elif ch == "Y":
            if prev == "v":
                out.append("V")
        elif ch in "yw":
            if nxt in "aiuFNK~o`" and nxt:
                out.append("C")
            elif prev == "v":
                out.append("V")
            else:
                out.append("C")
        elif ch in CONS_SKIP:
            continue
        else:
            out.append("C")
    return "".join(out)


def syllables(forms):
    """(number of syllables, number of heavy ones) in a verse."""
    s = cv(forms)
    n = h = 0
    for i, ch in enumerate(s):
        if ch != "v":
            continue
        n += 1
        a = s[i + 1] if i + 1 < len(s) else ""
        b = s[i + 2] if i + 2 < len(s) else ""
        if a == "V" or (a == "C" and b in ("C", "")):
            h += 1
    return n, h


def build():
    text, morph, meta = core.load_text(), core.load_morph(), core.load_meta()
    S = list(range(1, 115))
    nlet = np.array([sum(len(w) for v in text[s] for w in v) for s in S], float)
    nver = np.array([len(text[s]) for s in S], float)
    nwor = np.array([sum(len(v) for v in text[s]) for s in S], float)
    syl = [[syllables([w["form"] for w in v]) for v in morph[s]] for s in S]
    syl_pv = np.array([np.mean([a for a, _ in x]) for x in syl])
    heavy = np.array([sum(b for _, b in x) / sum(a for a, _ in x) for x in syl])
    scal = {"loglet": np.log(nlet), "logver": np.log(nver), "wpv": nwor / nver,
            "meccan": np.array([meta[s]["type"] == "Meccan" for s in S], float),
            "order": np.array([meta[s]["order"] for s in S], float),
            "syl_pv": syl_pv, "heavy": heavy}

    def shares(counters, keys):
        M = np.array([[c[k] for k in keys] for c in counters], float)
        return M / M.sum(axis=1, keepdims=True).clip(min=1)

    let = [Counter(ch for v in text[s] for w in v for ch in w) for s in S]
    wrd = [Counter(w for v in text[s] for w in v) for s in S]
    tot = sum(wrd, Counter())
    fw_keys = [w for w, _ in tot.most_common(60)]
    pos = [Counter(w["pos"] for v in morph[s] for w in v if w["pos"]) for s in S]
    pos_keys = [k for k, n in sum(pos, Counter()).most_common() if n >= 50]
    roo = [Counter(w["root"] for v in morph[s] for w in v if w["root"]) for s in S]
    roo_keys = [k for k, _ in sum(roo, Counter()).most_common(300)]
    rhy = [Counter(v[-1][-1] for v in text[s]) for s in S]
    blocks = {"let": shares(let, list(core.LETTERS)),
              "fw": np.array([[c[k] for k in fw_keys] for c in wrd], float) / nwor[:, None],
              "pos": shares(pos, pos_keys),
              "root": np.array([[c[k] for k in roo_keys] for c in roo], float) / nwor[:, None],
              "rhy": shares(rhy, list(core.LETTERS))}
    return {"S": S, "nlet": nlet, "scal": scal, "blocks": blocks, "syl": syl, "meta": meta,
            "text": text, "morph": morph}


def pcs(M, rows, k):
    """Leading k principal axes of a block, fitted on the given rows; scores for all rows."""
    mu, sd = M[rows].mean(0), M[rows].std(0)
    keep = sd > 0
    Z = (M[:, keep] - mu[keep]) / sd[keep]
    _, _, vt = np.linalg.svd(Z[rows], full_matrices=False)
    return Z @ vt[:k].T


def table(F, rows, with_scal=("loglet", "logver", "wpv", "meccan", "order", "syl_pv", "heavy")):
    """Feature table [114, n] and names: scalars, then the leading axes of each block."""
    names, cols = [], []
    for k in with_scal:
        names.append(k)
        cols.append(F["scal"][k])
    for b, k in (("let", 4), ("fw", 4), ("pos", 4), ("root", 4), ("rhy", 3)):
        P = pcs(F["blocks"][b], rows, k)
        for j in range(k):
            names.append(f"{b}{j + 1}")
            cols.append(P[:, j])
    return np.column_stack(cols), names


if __name__ == "__main__":
    F = build()
    m = F["morph"]
    for s, v in [(1, 1), (2, 0), (112, 0)]:
        forms = [w["form"] for w in m[s][v]]
        print(s, " ".join(forms), "->", cv(forms), syllables(forms))
    print("syl/verse S.2 %.1f  S.26 %.1f  S.68 %.1f | heavy share S.2 %.2f S.68 %.2f" % (
        F["scal"]["syl_pv"][1], F["scal"]["syl_pv"][25], F["scal"]["syl_pv"][67], F["scal"]["heavy"][1], F["scal"]["heavy"][67]))
    X, names = table(F, np.arange(114))
    print(len(names), names)
