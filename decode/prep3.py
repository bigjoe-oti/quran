#!/usr/bin/env python3
"""decode/prep3.py - read downloaded files (untrusted input: standard library only, run with
`python3 -I`, paths as arguments) and write decode/wave3_inputs.json:
  meta    : revelation order and period per surah (Tanzil metadata, cc-by)
  riwayat : per-surah character counts for eight transmissions (King Fahd Complex data)"""
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

meta_xml, riw_dir, dst = sys.argv[1:4]
raw = open(meta_xml, encoding="utf-8").read()
assert "<!DOCTYPE" not in raw and "<!ENTITY" not in raw
out = {"meta": {}, "riwayat": {}, "verses": {}}
for s in ET.fromstring(raw.encode("utf-8")).iter("sura"):
    out["meta"][s.get("index")] = {"order": int(s.get("order")), "type": s.get("type"), "ayas": int(s.get("ayas"))}
KEEP = set(chr(c) for c in range(0x0621, 0x064B)) | {"ے", "ٱ", "ٰ"}
for name in ("hafs", "shouba", "warsh", "qaloon", "doori", "soosi", "bazzi", "qumbul"):
    rows = json.load(open(f"{riw_dir}/{name}.json", encoding="utf-8"))
    per = defaultdict(Counter)
    for r in rows:
        per[str(int(r.get("sura_no") or r.get("sora")))].update(ch for ch in r["aya_text"] if ch in KEEP)
    out["riwayat"][name] = {s: dict(c) for s, c in per.items()}
    out["verses"][name] = len(rows)
    print(name, "surahs", len(per), "verses", len(rows))
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
