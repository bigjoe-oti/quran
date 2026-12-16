#!/usr/bin/env python3
"""
decode/wave11/w11.py - shared ground for wave 11, the wide dive (2026-12-16). Quran-only.

What every module shares:
  * the text: Tanzil simple-clean through forensic/quran_forensic.py (28 bare letters). Two views:
      counts  the project's count of each letter per surah (unnumbered Basmala and the opening
              letters included), as on the site;
      body    the numbered verses with the opening letters taken out (decode/engine/core.py
              load_text), for everything that looks at places, words and verses, so that no
              measure can meet an opener through the opener's own letters;
  * the labels: 14 openers on 29 surahs, as in decode/engine/core.py (S.42 carries حمعسق);
  * stand-in worlds. A module names which it uses:
      letters  the 14 letters replaced by 14 drawn at random from the 28, in the same places
      within   the same 14 letters shuffled among their places
      surahs   the same openers, in the same order along the Book, put on 29 surahs drawn at
               random from the 61 long surahs
      deal     the 14 openers dealt again over the 14 slots (an opener and the surahs carrying it)
  * blind development, as in the engine: unless WAVE11_REAL=1 is set, the "observed" system is a
    fixed stand-in (a fixed random letter set, a fixed scramble of the slots). A module's grid is
    written and debugged on the stand-in, then run on the real letters. The stand-in keeps the
    real layout (which surahs, which openers repeat, how long each is), and some printed labels
    carry the real letters' names over stand-in numbers. One stand-in cannot show that a module
    is miscalibrated; calibrate.py runs a module on many. The ten modules were written one after
    another on 16 December 2026 and each was run on the real letters when it was ready, so the
    later modules were written with the earlier results known. Modules 4, 6, 8 and 10 were
    changed after an audit and run again, and module 5 was withdrawn; each says what changed.
  * one test per module: the best cell of the real system against the best cell of each world
    (min-p, engine core.minp_familywise), so the search itself is priced in.
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import os
import sys
from collections import Counter
from functools import reduce
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forensic"))
sys.path.insert(0, str(ROOT / "decode" / "engine"))
from quran_forensic import BASE_28, load_corpus  # noqa: E402
import core as eng  # noqa: E402  (decode/engine/core.py)

REAL = os.environ.get("WAVE11_REAL") == "1"
SEED = 42
RES = Path(__file__).parent / "results"
LETTERS = list(BASE_28)
LI = {c: i for i, c in enumerate(LETTERS)}
MUQ = list(eng.MUQ)
MUQ0 = np.array(MUQ) - 1
OPENER, OPENERS, SLOT_SURAHS = eng.OPENER, eng.OPENERS, eng.SLOT_SURAHS
M14 = list(eng.MUQ_LETTERS)
K14 = {c: k for k, c in enumerate(M14)}
REAL_MAP = np.array([LI[c] for c in M14])
POS_SLOTS = [np.array([K14[c] for c in OPENER[s]]) for s in MUQ]       # per letter-surah: places of its opener's letters
POS_OPENER = np.array([OPENERS.index(OPENER[s]) for s in MUQ])         # per letter-surah: which of the 14 openers
OP_SLOTS = [np.array([K14[c] for c in o]) for o in OPENERS]            # per opener: places of its letters
EAST = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
MAGH = "ابجدهوزحطيكلمنصعفضقرستثخذظغش"
NUMS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]
PHI = (1 + 5 ** 0.5) / 2
CONSTANTS = {   # the 34 of wave 10, unchanged
    "pi": math.pi, "e": math.e, "phi": PHI, "sqrt(phi)": PHI ** 0.5,
    "golden angle in degrees": 360 / PHI ** 2, "1/alpha (fine structure)": 137.035999,
    "sqrt(2)": 2 ** 0.5, "sqrt(3)": 3 ** 0.5, "sqrt(5)": 5 ** 0.5, "ln 2": math.log(2),
    "ln 10": math.log(10), "Euler's gamma": 0.5772156649015329, "zeta(3)": 1.2020569031595942,
    "Catalan": 0.915965594177219, "pi^2": math.pi ** 2, "sqrt(pi)": math.pi ** 0.5,
    "2 pi": 2 * math.pi, "e^2": math.e ** 2, "e^pi": math.e ** math.pi, "pi^e": math.pi ** math.e,
    "phi^2": PHI ** 2, "silver ratio": 1 + 2 ** 0.5, "plastic number": 1.324717957244746,
    "Feigenbaum delta": 4.66920160910299, "Feigenbaum alpha": 2.502907875095892,
    "Khinchin": 2.685452001065306, "Glaisher": 1.282427129100622, "2^sqrt(2)": 2 ** (2 ** 0.5),
    "cube root of 2": 2 ** (1 / 3), "e^gamma": math.exp(0.5772156649015329),
    "ln pi": math.log(math.pi), "sqrt(2 pi)": (2 * math.pi) ** 0.5, "omega": 0.5671432904097838,
    "proton/electron mass": 1836.15267343,
}
BODY_STATS = ("vwith", "wwith", "winit", "wfin", "vfin", "first", "last", "gap")
STAT_WORDS = {"cnt": "counted", "vwith": "verses that have it", "wwith": "words that have it", "winit": "words that begin with it",
              "wfin": "words that end with it", "vfin": "verses that end with it", "first": "place of its first use",
              "last": "place of its last use, from the end", "gap": "longest stretch without it"}


# ------------------------------------------------------------------------------------ text
def load():
    """Everything the modules read, built once from the text."""
    corpus, text = load_corpus(), eng.load_text()
    cnt = np.zeros((114, 28), dtype=np.int64)
    nverses = np.zeros(114, dtype=np.int64)
    for su in corpus.surahs:
        for ch, n in Counter("".join(a.rasm for a in su.ayaat)).items():
            cnt[su.index - 1, LI[ch]] = n
        nverses[su.index - 1] = len(su.ayaat)
    st = {k: np.zeros((114, 28), dtype=np.int64) for k in BODY_STATS}
    seq, wm, vm, words, verses = [], [], [], [], []
    for s in range(1, 115):
        vv = text[s]
        ww = [w for v in vv for w in v]
        q = np.array([LI[ch] for w in ww for ch in w], dtype=np.int8)
        n = len(q)
        mask = lambda chars: reduce(lambda a, b: a | b, (1 << LI[ch] for ch in chars))  # noqa: E731
        wmask = np.array([mask(w) for w in ww], dtype=np.uint32)
        vmask = np.array([mask("".join(v)) for v in vv], dtype=np.uint32)
        for c in range(28):
            pos = np.flatnonzero(q == c)
            if len(pos):
                st["first"][s - 1, c] = pos[0] + 1
                st["last"][s - 1, c] = n - pos[-1]
                st["gap"][s - 1, c] = max(pos[0], n - 1 - pos[-1], int((np.diff(pos) - 1).max()) if len(pos) > 1 else 0)
            else:
                st["gap"][s - 1, c] = n
            st["wwith"][s - 1, c] = int(((wmask >> c) & 1).sum())
            st["vwith"][s - 1, c] = int(((vmask >> c) & 1).sum())
        for key, items in (("winit", (w[0] for w in ww)), ("wfin", (w[-1] for w in ww)), ("vfin", (v[-1][-1] for v in vv))):
            for ch, k in Counter(items).items():
                st[key][s - 1, LI[ch]] = k
        seq.append(q)
        wm.append(wmask)
        vm.append(vmask)
        words.append(ww)
        verses.append(vv)
    nlet = cnt.sum(1)
    nbody = np.array([len(q) for q in seq])
    long_ = [s for s in range(1, 115) if nbody[s - 1] >= min(nbody[m - 1] for m in MUQ)]
    return SimpleNamespace(cnt=cnt, st=st, seq=seq, wm=wm, vm=vm, words=words, verses=verses, nlet=nlet, nbody=nbody,
                           nverses=nverses, nwords=np.array([len(w) for w in words]), long=np.array(long_) - 1)


def numbering(kind, d=None):
    """A number for each of the 28 letters."""
    if kind in ("east", "magh"):
        val = dict(zip(EAST if kind == "east" else MAGH, NUMS))
        return np.array([val[c] for c in LETTERS], dtype=np.int64)
    if kind == "abjad order":
        return np.array([EAST.index(c) + 1 for c in LETTERS], dtype=np.int64)
    if kind == "alphabet order":
        return np.arange(1, 29, dtype=np.int64)
    if kind == "small":
        return (numbering("east") - 1) % 9 + 1
    tot = d.cnt.sum(0)
    if kind == "rank in the Book":
        return (np.argsort(np.argsort(-tot)) + 1).astype(np.int64)
    if kind == "count in the Book":
        return tot.astype(np.int64)
    raise ValueError(kind)


# ----------------------------------------------------------------------------- stand-ins
def letter_maps(rng, n, kind="letters", base=None):
    if kind == "within":                                   # the observed letters, shuffled among their places
        return np.stack([base[rng.permutation(14)] for _ in range(n)])
    return np.stack([rng.permutation(28)[:14] for _ in range(n)])


def observed_map():
    """The real 14 letters, or (blind) a fixed stand-in set."""
    return REAL_MAP.copy() if REAL else np.random.default_rng(20261216).permutation(28)[:14]


def surah_sets(rng, n, d):
    return np.stack([np.sort(rng.choice(d.long, 29, replace=False)) for _ in range(n)])


def observed_surahs(d):
    return MUQ0.copy() if REAL else np.sort(np.random.default_rng(20261217).choice(d.long, 29, replace=False))


def deals(rng, n):
    return np.stack([rng.permutation(14) for _ in range(n)])


def observed_deal():
    return np.arange(14) if REAL else eng.decoy_slot_perm()


def banner(name):
    print(f"=== wave 11 · {name} | {'REAL LETTERS' if REAL else 'BLIND: a fixed stand-in in place of the real system'} ===")


def save(name, obj):
    RES.mkdir(exist_ok=True)
    path = RES / f"{name}{'' if REAL else '_blind'}.json"
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(f"saved {path.relative_to(ROOT)}")


def pmap(fn, jobs, procs=8):
    with mp.get_context("fork").Pool(procs) as p:
        return p.map(fn, jobs)


def jobs(n, per=None, procs=8, seed=1000):
    per = per or max(1, n // (procs * 4))
    return [(seed + k, min(per, n - k * per)) for k in range(math.ceil(n / per))]


def familywise(cells, real, null):
    """Prints every cell and returns the module's one figure. Larger = more extreme."""
    p, minp, fw = eng.minp_familywise(real, null)
    for name, r, pc, col in zip(cells, real, p, np.asarray(null, float).T):
        print(f"   {name:<62} real {r:10.4g} · worlds mean {col.mean():10.4g} · p = {pc:.4f}")
    print(f"   BEST CELL p = {minp:.4f} · worlds whose own best cell does as well: p = {fw:.4f}")
    return {"cells": {n: {"real": float(r), "world_mean": float(c.mean()), "p": float(pc)} for n, r, pc, c in zip(cells, real, p, np.asarray(null, float).T)},
            "min_p": minp, "familywise_p": fw}


# ---------------------------------------------------------------------- number machinery
def digsum(a):
    a = np.abs(a).copy()
    s = np.zeros_like(a)
    while a.any():
        s += a % 10
        a //= 10
    return s


_PT: dict = {}


def prime_tables():
    if not _PT:
        sieve = np.ones(6_000_001, dtype=bool)
        sieve[:2] = False
        for p in range(2, 2450):
            if sieve[p]:
                sieve[p * p::p] = False
        cum = np.cumsum(sieve[:400_001])
        _PT["below"] = np.concatenate([[0], cum[:-1]])            # primes below x
        _PT["nth"] = np.concatenate([[0], np.flatnonzero(sieve)])  # the x-th prime
    return _PT["below"], _PT["nth"]


def extend(v):
    """The numbers, then their digit sums, the count of primes below each, and the n-th prime of each."""
    below, nth = prime_tables()
    w = np.where((v > 0) & (v < len(below)), v, 0)
    return np.concatenate([v, digsum(v), below[w], nth[w]], -1)


UNARY = ("{}", "digit sum of [{}]", "number of primes below [{}]", "prime number [{}]")
_PAIRS: dict = {}


def pairs(var):
    key = var.tobytes()
    if key not in _PAIRS:
        i, j = np.triu_indices(len(var), 1)
        keep = var[i] | var[j]
        _PAIRS[key] = (i[keep], j[keep])
    return _PAIRS[key]


def exprs(v, var):
    """Every one- and two-number expression: (kind, i, j, value); kind 0 single, 1 ratio, 2 sum, 3 difference, 4 product."""
    v = v.astype(float)
    v[v <= 0] = np.nan
    i, j = pairs(var)
    one = np.flatnonzero(var)
    d = np.abs(v[i] - v[j])
    d[d == 0] = np.nan
    return [(0, one, one, v[one]), (1, i, j, v[i] / v[j]), (2, i, j, v[i] + v[j]), (3, i, j, d), (4, i, j, v[i] * v[j])]


class Targets:
    """A list of constants, each also as 1 ÷ constant, the decimal point free."""

    def __init__(self, consts, tols=(1e-3, 1e-4, 1e-5)):
        self.names, self.tols = list(consts), tols
        self.values = np.array([consts[n] for n in self.names])
        logs = np.log10(self.values)
        t = np.concatenate([logs % 1, (-logs) % 1])
        o = np.argsort(t)
        self.targ, self.tcon = t[o], np.concatenate([np.arange(len(logs))] * 2)[o]
        self.trec = (np.arange(len(t)) >= len(logs))[o]
        self.merged = []
        for tol in tols:
            d, iv = math.log10(1 + tol), []
            for x in self.targ:
                if iv and x - d <= iv[-1][1]:
                    iv[-1][1] = x + d
                else:
                    iv.append([x - d, x + d])
            self.merged.append((np.array([a for a, _ in iv]), np.array([b for _, b in iv])))

    def score(self, f):
        """f: fractional parts of log10 of the values. Hits per tolerance, best error per constant, valid values."""
        f = np.sort(f[np.isfinite(f)])
        if not len(f):
            return [0] * len(self.tols), np.full(len(self.names), np.inf), 0
        fs = np.concatenate([f - 1, f, f + 1])
        idx = np.searchsorted(fs, self.targ)
        d = np.minimum(np.abs(fs[idx] - self.targ), np.abs(fs[idx - 1] - self.targ))
        err = np.full(len(self.names), np.inf)
        np.minimum.at(err, self.tcon, 10 ** d - 1)
        hits = [int((np.searchsorted(fs, b, "right") - np.searchsorted(fs, a, "left")).sum()) for a, b in self.merged]
        return hits, err, len(f)

    def nearest(self, x):
        """For each value: its error to the nearest target, and that target's name."""
        f = np.log10(x) % 1
        d = np.abs(f[:, None] - self.targ[None, :])
        d = np.minimum(d, 1 - d)
        k = np.argmin(np.where(np.isfinite(d), d, 9), 1)
        err = 10 ** d[np.arange(len(f)), k] - 1
        names = []
        for xv, kk in zip(x, k):
            c = self.values[self.tcon[kk]]
            c = 1 / c if self.trec[kk] else c
            sh = round(math.log10(xv / c)) if np.isfinite(xv) and xv > 0 else 0
            names.append(("1 ÷ " if self.trec[kk] else "") + self.names[self.tcon[kk]] + (f" × 10^{sh}" if sh else ""))
        return err, names


LEVELS = ("one number", "+ ratios of two", "+ sums, differences, products", "+ digit sums and primes")


def level_scores(groups, targets, extra=None):
    """groups: list of (numbers, var mask). Scores at the four levels; extra: plain values added from level 2 on."""
    lv = [[], [], [], []]
    with np.errstate(invalid="ignore", divide="ignore"):
        for v, var in groups:
            e = [np.log10(x[3]) % 1 for x in exprs(v, var)]
            lv[0].append(e[0])
            lv[1] += e[:2]
            lv[2] += e
            lv[3] += [np.log10(x[3]) % 1 for x in exprs(extend(v), np.tile(var, 4))]
        if extra is not None:
            for k in (1, 2, 3):
                lv[k].append(np.log10(extra) % 1)
    return [targets.score(np.concatenate(x)) for x in lv]


def count_exprs(groups, extra=0):
    one = sum(int(var.sum()) for _, var in groups)
    two = sum(len(pairs(var)[0]) for _, var in groups)
    ext = sum(int(var.sum()) * 4 + 4 * len(pairs(np.tile(var, 4))[0]) for _, var in groups)
    return [one, one + two + extra, one + 4 * two + extra, ext + extra]


def top_exprs(groups, labels, targets, n, unary=False, only=None):
    """The n tightest alignments of one system, in words."""
    rows = []
    with np.errstate(invalid="ignore", divide="ignore"):
        for (v, var), lab in zip(groups, labels):
            if unary:
                v, var, lab = extend(v), np.tile(var, 4), [u.format(x) for u in UNARY for x in lab]
            for kind, i, j, x in exprs(v, var):
                if only is not None and kind not in only:
                    continue
                ok = np.flatnonzero(np.isfinite(x))
                err, names = targets.nearest(x[ok])
                for r in np.argsort(err)[:n]:
                    a, b = f"{lab[i[ok[r]]]} ({int(v[i[ok[r]]])})", f"{lab[j[ok[r]]]} ({int(v[j[ok[r]]])})"
                    rows.append((float(err[r]), a if kind == 0 else a + (" ÷ ", " + ", " − ", " × ")[kind - 1] + b, float(x[ok[r]]), names[r]))
    return [{"error_percent": 100 * e, "expression": ex, "value": x, "constant": c} for e, ex, x, c in sorted(rows)[:n]]


def constants_table(targets, real, dh, de, dn, nexpr):
    """The wave-10 table: alignments, constants reached, tightest, then one figure for the whole table.
    Alignments are judged as a share of the valid combinations (a zero count makes a combination invalid, and
    worlds with rarer letters have more zeros), so a world is never ahead or behind by having more to try.
    The two other rows, constants reached and tightest, are not shares: more valid combinations help there."""
    rh = np.array([h for h, _, _ in real])
    re = np.array([e for _, e, _ in real])
    rn = np.array([n for _, _, n in real])
    nd, out, cr, cd = len(dh), [], [], []
    for lv, name in enumerate(LEVELS):
        print(f"   {name}: {nexpr[lv]:,} combinations, valid: real {rn[lv]:,} · worlds mean {dn[:, lv].mean():,.0f}")
        row = {"level": name, "combinations": nexpr[lv], "tolerances": []}
        for ti, tol in enumerate(targets.tols):
            ncr, ncd = int((re[lv] <= tol).sum()), (de[:, lv] <= tol).sum(1)
            rr, dr = rh[lv, ti] / max(rn[lv], 1), dh[:, lv, ti] / np.maximum(dn[:, lv], 1)
            ph = (int((dr >= rr - 1e-15).sum()) + 1) / (nd + 1)
            pc = (int((ncd >= ncr).sum()) + 1) / (nd + 1)
            print(f"      within {100 * tol:g}%: alignments real {rh[lv, ti]:>7} = {100 * rr:.4f}% of valid · worlds mean {100 * dr.mean():.4f}% · p = {ph:.3f}"
                  f"  |  constants reached real {ncr:>2} · worlds mean {ncd.mean():5.1f} · p = {pc:.3f}")
            row["tolerances"].append({"tol": tol, "real": int(rh[lv, ti]), "real_share": float(rr), "world_mean_share": float(dr.mean()), "p": ph,
                                      "constants_real": ncr, "constants_world_mean": float(ncd.mean()), "p_constants": pc})
            cr += [rr, ncr]
            cd += [dr, ncd]
        br, bd = re[lv].min(), de[:, lv].min(1)
        pb = (int((bd <= br).sum()) + 1) / (nd + 1)
        print(f"      tightest: real {100 * br:.6f}% off · worlds median {100 * np.median(bd):.6f}% · p = {pb:.3f}")
        row["tightest"] = {"real_percent": 100 * br, "world_median_percent": 100 * float(np.median(bd)), "p": pb}
        cr.append(-br)
        cd.append(-bd)
        out.append(row)
    _, minp, fw = eng.minp_familywise(np.array(cr, float), np.stack([np.asarray(c, float) for c in cd], 1))
    pcn = np.array([(int((de[:, 3, c] <= re[3, c]).sum()) + 1) / (nd + 1) for c in range(len(targets.names))])
    _, _, fwc = eng.minp_familywise(-re[3], -de[:, 3])
    best = int(np.argmin(pcn))
    print(f"   WHOLE TABLE: best cell p = {minp:.4f} · worlds that do as well somewhere in their own table: p = {fw:.3f}")
    print(f"   CONSTANT BY CONSTANT (widest level): best is {targets.names[best]} at {100 * re[3, best]:.6f}% off, p = {pcn[best]:.4f} · "
          f"worlds whose own best constant does as well: p = {fwc:.3f}")
    return {"levels": out, "whole_table_p": fw, "per_constant_p": fwc, "best_constant": targets.names[best]}
