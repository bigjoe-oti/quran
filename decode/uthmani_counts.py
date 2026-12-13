#!/usr/bin/env python3
"""decode/uthmani_counts.py - read the downloaded Tanzil Uthmani XML (untrusted input:
standard library only, run with `python3 -I`, path given as argument) and write
per-surah character counts to decode/uthmani_counts.json."""
import json
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

src, dst = sys.argv[1], sys.argv[2]
raw = open(src, encoding="utf-8").read()
assert "<!DOCTYPE" not in raw and "<!ENTITY" not in raw, "unexpected XML declarations"
root = ET.fromstring(raw.encode("utf-8"))
out = {"source": "Tanzil Quran Text (Uthmani, Version 1.1), tanzil.net, CC BY 3.0, read verbatim",
       "body": {}, "basmala": {}, "verses": {}}
inv = Counter()
n_aya = 0
for s in root.iter("sura"):
    i = s.get("index")
    body = Counter()
    for a in s.iter("aya"):
        n_aya += 1
        body.update(a.get("text"))
        if a.get("bismillah"):
            out["basmala"][i] = dict(Counter(a.get("bismillah")))
        if int(a.get("index")) <= 3:
            out["verses"].setdefault(i, []).append(a.get("text"))
    out["body"][i] = dict(body)
    inv.update(body)
print(f"surahs {len(out['body'])}, verses {n_aya}, surahs with a basmala heading {len(out['basmala'])}")
print("character inventory (body text):")
for ch, n in sorted(inv.items(), key=lambda x: -x[1]):
    print(f"  U+{ord(ch):04X} {unicodedata.name(ch, '?'):<45} {n:>7}")
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
