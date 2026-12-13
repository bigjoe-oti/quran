#!/usr/bin/env python3
"""decode/prep6.py - read the downloaded transmission files (untrusted input: standard library
only, run with `python3 -I`, paths as arguments) and write decode/wave6_inputs.json: for each
of the eight transmissions and each of the 29 letter-surahs, the first three verses as that
transmission numbers them, reduced to bare letters."""
import json
import sys

riw_dir, dst = sys.argv[1:3]
MUQ = [2, 3, 7, 10, 11, 12, 13, 14, 15, 19, 20, 26, 27, 28, 29, 30, 31, 32, 36, 38, 40, 41, 42, 43, 44, 45, 46, 50, 68]
SK = {chr(c): chr(c) for c in range(0x0621, 0x064B)}
SK.update({"ة": "ه", "ى": "ي", "ے": "ي", "ئ": "ي", "ؤ": "و", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ء": "", "ـ": ""})
out = {}
for name in ("hafs", "shouba", "warsh", "qaloon", "doori", "soosi", "bazzi", "qumbul"):
    rows = json.load(open(f"{riw_dir}/{name}.json", encoding="utf-8"))
    per = {}
    for r in rows:
        s = int(r.get("sura_no") or r.get("sora"))
        if s in MUQ and int(r["aya_no"]) <= 3:
            words = ["".join(SK.get(ch, "") for ch in w) for w in str(r["aya_text"]).replace(" ", " ").split()]
            per.setdefault(str(s), []).append([w for w in words if w])
    out[name] = {"verses": len(rows), "first": per}
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
print("written", dst)
