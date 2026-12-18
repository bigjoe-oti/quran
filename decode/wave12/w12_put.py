#!/usr/bin/env python3
"""decode/wave12/w12_put.py - record reader A's marks for a run of items.
usage: w12_put.py FIRST LAST < lines of "id<TAB>dir<TAB>how<TAB>note"
Every id from FIRST to LAST that has no line on stdin is recorded as read and marked B with the
sheet's own construction hint (the plain case: the thing pointed at stands just before the word).
Appends to results/w12_read_a.tsv; refuses an id that is already recorded."""
import json
import sys
from pathlib import Path

RES = Path(__file__).resolve().parent / "results"
first, last = int(sys.argv[1]), int(sys.argv[2])
hint = {it["id"]: it["how_hint"] for it in json.load(open(RES / "w12_items.json", encoding="utf-8"))}
out = RES / "w12_read_a.tsv"
done = {int(x.split("\t")[0]) for x in out.read_text(encoding="utf-8").splitlines()} if out.exists() else set()
given = {}
for line in sys.stdin.read().splitlines():
    if line.strip():
        i, d, h, *note = line.split("\t")
        given[int(i)] = (d, h, note[0] if note else "")
assert all(first <= i <= last for i in given), "an id outside the run"
assert not (done & set(range(first, last + 1))), "already recorded"
with open(out, "a", encoding="utf-8") as f:
    for i in range(first, last + 1):
        d, h, note = given.get(i, ("B", hint[i], ""))
        assert d in "BFSU" and h in "PNK"
        f.write(f"{i}\t{d}\t{h}\t{note}\n")
print("recorded", first, "to", last, "| not plain:", len(given))
