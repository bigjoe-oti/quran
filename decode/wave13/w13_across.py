#!/usr/bin/env python3
"""
decode/wave13/w13_across.py - thirteenth wave, third part (2026-12-18): do the counted words
come out the same in each of the eight transmissions?
Quran-only: the eight are the same Book as transmitted by Hafs, Shu'ba, Warsh, Qalun,
al-Duri, al-Susi, al-Bazzi and Qunbul. Untrusted input: standard library only.

    python3 -I decode/wave13/w13_across.py decode/data_riwayat

Each word is counted on its written skeleton (letters only, marks dropped, hamza seats and
ة ى folded), by a pattern that needs no vowels. Words that only the vowels tell apart (the
singular ملك, angel or king; سنة, year or custom) are left out: for them the per-surah count
of the written form is compared instead, which shows whether the written text differs at all.
"""
import json
import re
import sys

riw_dir = sys.argv[1]
SK = {chr(c): chr(c) for c in range(0x0621, 0x064B)}
SK.update({"ة": "ه", "ى": "ي", "ے": "ي", "ئ": "ي", "ؤ": "و", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ـ": ""})
NAMES = ("hafs", "shouba", "warsh", "qaloon", "doori", "soosi", "bazzi", "qumbul")
PATS = {
    "Jesus عيسى": r"^[وفبل]*ي?عيسي$",
    "Adam آدم": r"^[وفبل]*ي?[ءا]ا?دم$",
    "devil, singular شيطان": r"شيطن",
    "devils, plural شياطين": r"شيطين",
    "angels, plural ملائكة": r"مليك[هت]",
    "this world الدنيا": r"الدنيا$",
    "the hereafter الآخرة": r"ا?ل?لاخره$",
    "day, singular, nothing joined after": r"^[وفا]?[بلك]?(ال|ل)?يوم(ا)?$",
    "that day يومئذ": r"يوميذ",
    "days, plural أيام": r"^[وفا]?[بلك]?(ال|ل)?اي[اي]م(ا)?$",
    "two days يومين": r"^[وفبل]*يومين$",
    "month, singular شهر": r"^[وف]?[بلك]?(ال|ل)?شهر(ا)?$",
    "written form ملك / ملكين (angel, king or kingdom)": r"^[وفبل]*(ال)?ملك(ا|ين)?$",
    "written form سنة (year or custom)": r"^[وفبل]*(ال)?سنه$",
    "years, plural سنين": r"^[وفبل]*(ال)?سنين$",
}
res = {}
for name in NAMES:
    rows = json.load(open(f"{riw_dir}/{name}.json", encoding="utf-8"))
    toks = []
    for r in rows:
        for w in r["aya_text"].replace(" ", " ").split():
            sk = "".join(SK.get(ch, "") for ch in w)
            if sk:
                toks.append((sk, int(r.get("sura_no") or r.get("sora"))))
    res[name] = {k: [t for t in toks if re.search(p, t[0])] for k, p in PATS.items()}

print(f"{'':50s}" + "".join(f"{n:>8s}" for n in NAMES))
same = True
for k in PATS:
    vals = [len(res[n][k]) for n in NAMES]
    by_surah = []
    for n in NAMES:
        d = {}
        for _, s in res[n][k]:
            d[s] = d.get(s, 0) + 1
        by_surah.append(d)
    ok = all(d == by_surah[0] for d in by_surah)
    same = same and ok
    print(f"{k:50s}" + "".join(f"{v:8d}" for v in vals) + ("   same in every surah" if ok else "   <-- DIFFERS"))
print("devil, every form:", [len(res[n]["devil, singular شيطان"]) + len(res[n]["devils, plural شياطين"]) for n in NAMES])
print("all fifteen counts the same, surah by surah, in the eight transmissions:", same)
