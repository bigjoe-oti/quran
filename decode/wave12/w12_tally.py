#!/usr/bin/env python3
"""
decode/wave12/w12_tally.py - put the two readings of wave 12 side by side.
Reads results/w12_items.json, w12_read_a.tsv (first reader) and w12_read_b.tsv (second reader,
blind to the first); both readers are AI models. Prints each reader's counts, where they agree, every item on which they
differ, and the count for the surah openings apart from the rest. Writes results/w12_tally.json.
An "opening" is a pointing word that is the first word of a surah's text once the letters, if
any, are set aside. Marks: B back, F forward, S scene, U unclear (see w12_list.py).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import MUQATTAAT_SURAHS, load_corpus  # noqa: E402

RES = Path(__file__).resolve().parent / "results"
items = json.load(open(RES / "w12_items.json", encoding="utf-8"))
LETTERS = {"الم", "المص", "الر", "المر", "كهيعص", "طه", "طسم", "طس", "يس", "ص", "حم", "عسق", "ق", "ن"}
HARAKAT = re.compile(r"[\u064B-\u0652\u0670\u0640]")
FIRST = {}  # surah -> (verse, word number) of the first word of its text, letters and pause marks set aside
for su in load_corpus().surahs:
    ws = [(a.aya, n + 1, w) for a in su.ayaat for n, w in enumerate(HARAKAT.sub("", a.raw).split())]
    ws = [x for x in ws if x[2] not in "ۛۚۖۗۙۘ"]
    k = 0
    while su.index in MUQATTAAT_SURAHS and ws[k][2] in LETTERS:
        k += 1
    FIRST[su.index] = ws[k][:2]


def opening(it):
    return FIRST[it["s"]] == (it["v"], it["word"])


def read(name):
    rows = {}
    for line in (RES / name).read_text(encoding="utf-8").splitlines():
        if line.strip():
            i, d, h, *note = line.split("\t")
            rows[int(i)] = (d.strip(), h.strip(), note[0] if note else "")
    assert sorted(rows) == list(range(1, len(items) + 1)), name
    return rows


A, B = read("w12_read_a.tsv"), read("w12_read_b.tsv")
op = {it["id"] for it in items if opening(it)}
print("items", len(items), "| surah openings:", [(it["s"], it["v"], it["form"]) for it in items if it["id"] in op])
out = {"items": len(items), "openings": sorted(op)}
for name, R in (("A", A), ("B", B)):
    rest = Counter(R[i][0] for i in R if i not in op)
    here = Counter(R[i][0] for i in op)
    print(f"reader {name}: all {dict(Counter(r[0] for r in R.values()))} | outside the openings {dict(rest)} | openings {dict(here)}")
    out[name] = {"outside": dict(rest), "openings": dict(here)}
same = [i for i in A if A[i][0] == B[i][0]]
print(f"same direction mark: {len(same)} of {len(items)}")
both_b = sum(1 for i in A if i not in op and A[i][0] == B[i][0] == "B")
either = sorted(i for i in A if i not in op and (A[i][0] != "B" or B[i][0] != "B"))
print(f"outside the openings: both readers B on {both_b} of {len(items) - len(op)}; at least one reader not B on {len(either)}")
by_id = {it["id"]: it for it in items}
for i in either:
    it = by_id[i]
    print(f"  #{i} {it['s']}:{it['v']} {it['form']}  A={A[i][0]} ({A[i][2][:60]})  B={B[i][0]} ({B[i][2][:60]})")
print("openings:")
for i in sorted(op):
    it = by_id[i]
    print(f"  #{i} {it['s']}:{it['v']} {it['form']}  A={A[i][0]}  B={B[i][0]} ({B[i][2][:80]})")
how = Counter((A[i][1], B[i][1]) for i in A)
print("construction, A against B:", dict(how))
out.update({"same_dir": len(same), "both_back_outside": both_b, "not_back_outside": either,
            "forward_any": sorted(i for i in A if "F" in (A[i][0], B[i][0]))})
json.dump(out, open(RES / "w12_tally.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
