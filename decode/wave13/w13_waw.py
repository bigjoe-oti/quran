#!/usr/bin/env python3
"""
decode/wave13/w13_waw.py - thirteenth wave, second part (2026-12-18): واو الثمانية.
Quran-only.

The theory as it circulates: the text puts a و before the eighth item of a count, and before
the word eight. Its usual examples: 9:112, 66:5, 18:22, 69:7, and 39:71 against 39:73.

What is checked, DECLARED BEFORE THE SWEEP WAS RUN:
  1  every word for eight (eight, eighth, eighty): does it carry a joined و, and what does
     that و join?
  2  every list whose items stand side by side with no و (found by machine so that the
     examples are not hand-picked): a run of nouns or adjectives in the same case, state
     (with ال / with tanwin / neither) and number, none carrying a joined و or ف, with at
     most two other words between one item and the next. The machine only finds candidates;
     every run of five or more is read, and the position of the first و is decided by
     reading, not by the machine's count.
  3  as a yardstick: for machine runs of each length, how often the run is closed by a
     matching item that does carry و. If short lists are closed by و as often as a list of
     seven, the و has nothing to do with eight.
  4  39:71 against 39:73 turns on the number of gates. Every verse that puts a number on
     gates (أبواب) is listed; a number that is not in the text is outside this study.

Writes results/w13_waw.json (local, not published).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import load_corpus  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
corpus = load_corpus()
HARAKAT = re.compile(r"[ً-ْٰـ]")
TEXT = {(su.index, a.aya): HARAKAT.sub("", a.raw) for su in corpus.surahs for a in su.ayaat}

words = {}
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    c = words.setdefault((s, v, w), {"form": "", "pos": None, "lem": None, "case": None, "al": False, "indef": False,
                                     "num": "S", "conj": None, "prep": False})
    c["form"] += form
    parts = feat.split("|")
    if parts[0] == "PREFIX":
        tag = parts[1]
        if tag in ("w:CONJ+", "f:CONJ+", "w:REM+", "f:REM+", "w:CIRC+", "w:SUP+", "f:SUP+", "w:COM+", "f:RSLT+", "f:CAUS+"):
            c["conj"] = tag
        elif tag == "Al+":
            c["al"] = True
        elif tag in ("bi+", "ka+", "ta+", "l:P+", "w:P+"):
            c["prep"] = True
    elif parts[0] == "STEM":
        for f in parts[1:]:
            if f.startswith("POS:"):
                c["pos"] = f[4:]
            elif f.startswith("LEM:"):
                c["lem"] = f[4:]
            elif f in ("NOM", "ACC", "GEN"):
                c["case"] = f
            elif f == "INDEF":
                c["indef"] = True
            elif f in ("MP", "FP", "P"):
                c["num"] = "P"
            elif f in ("MD", "FD"):
                c["num"] = "D"
seq = sorted(words)
pos_of = {k: i for i, k in enumerate(seq)}


def key(c):
    """The run key of a list item, or None when the word cannot be one."""
    if c["pos"] not in ("N", "ADJ") or c["case"] is None or c["prep"]:
        return None
    return (c["case"], "al" if c["al"] else ("indef" if c["indef"] else "bare"), c["num"])


# ---- 1: every word for eight ---------------------------------------------------------------
print("1. every word for eight")
eight = []
for k in seq:
    c = words[k]
    if c["lem"] in ("vama`niyap", "vama`niY", "vaAmin", "vama`niyn"):
        eight.append({"at": f"{k[0]}:{k[1]}", "form": c["form"], "joined": c["conj"], "verse": TEXT[k[:2]]})
        print(f"  {k[0]}:{k[1]}  {c['form']:16s} joined: {c['conj']}\n      {TEXT[k[:2]]}")

# ---- 2 and 3: lists with no و between the items --------------------------------------------
runs = []
used = set()
for i, k in enumerate(seq):
    if k in used:
        continue
    kk = key(words[k])
    if kk is None or words[k]["conj"]:
        continue
    items, j, closed = [k], i, None
    while True:
        nxt = None
        for step in range(1, 4):
            if j + step >= len(seq) or seq[j + step][0] != k[0]:
                break
            c2 = words[seq[j + step]]
            if key(c2) == kk:
                nxt = j + step
                break
        if nxt is None:
            break
        if words[seq[nxt]]["conj"]:
            closed = (seq[nxt], words[seq[nxt]]["conj"])
            break
        items.append(seq[nxt])
        j = nxt
    used.update(items)
    runs.append({"items": items, "closed": closed, "key": kk})

by_len = Counter()
closed_len = Counter()
for r in runs:
    n = min(len(r["items"]), 8)
    by_len[n] += 1
    if r["closed"] and r["closed"][1].startswith("w"):
        closed_len[n] += 1
print("\n3. machine runs by length (8 = eight or more): how many, and how many are closed by a matching item with و")
for n in sorted(by_len):
    print(f"   length {n}: {by_len[n]:5d} runs, closed by و: {closed_len[n]:4d} ({closed_len[n] / by_len[n]:.0%})")

print("\n2. every machine run of five or more, for reading")
long_runs = []
for r in sorted(runs, key=lambda r: -len(r["items"])):
    if len(r["items"]) < 5:
        continue
    a, b = r["items"][0], r["items"][-1]
    end = r["closed"][0] if r["closed"] else b
    verses = sorted({kx[:2] for kx in r["items"]} | {end[:2]})
    rec = {"from": f"{a[0]}:{a[1]}", "to": f"{end[0]}:{end[1]}", "machine_length": len(r["items"]), "key": list(r["key"]),
           "items": [words[x]["form"] for x in r["items"]], "closed_by": (words[r["closed"][0]]["form"] if r["closed"] else None),
           "text": " | ".join(TEXT[v] for v in verses)}
    long_runs.append(rec)
    print(f"  {rec['from']}-{rec['to']}  machine length {rec['machine_length']}  {r['key']}  closed by: {rec['closed_by']}")
    print("     items:", " , ".join(rec["items"]))
    print("     ", rec["text"])

# ---- 4: gates with a number ----------------------------------------------------------------
print("\n4. every verse with the word gates (أبواب / باب), to see where a number stands on it")
gates = []
for (s, v), t in TEXT.items():
    if re.search(r"أبواب", t):
        gates.append(f"{s}:{v}")
        print(f"  {s}:{v}  {t}")

json.dump({"eight": eight, "runs_by_length": {str(n): [by_len[n], closed_len[n]] for n in sorted(by_len)}, "long_runs": long_runs, "gates": gates},
          open(OUT / "w13_waw.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
