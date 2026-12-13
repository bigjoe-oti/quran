#!/usr/bin/env python3
"""decode/riwayat_diff.py - which words make two transmissions differ in the counted letters of a surah.
Untrusted input: standard library only, run with `python3 -I`."""
import difflib, json, sys
riw_dir = sys.argv[1]
SK = {chr(c): chr(c) for c in range(0x0621, 0x064B)}
SK.update({"ة": "ه", "ى": "ي", "ے": "ي", "ئ": "ي", "ؤ": "و", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ـ": ""})
def load(name, sura):
    rows = json.load(open(f"{riw_dir}/{name}.json", encoding="utf-8"))
    out = []
    for r in rows:
        if int(r.get("sura_no") or r.get("sora")) == sura:
            for w in r["aya_text"].replace(" ", " ").split():
                sk = "".join(SK.get(ch, "") for ch in w)
                if sk:
                    out.append((sk, w, r["aya_no"]))
    return out
for sura, letters, others in ((19, "كهيعص", ("warsh", "doori", "bazzi")), (36, "يس", ("warsh", "doori", "bazzi")), (42, "حمعسق", ("warsh",)), (50, "ق", ("warsh",))):
    A = load("hafs", sura)
    for other in others:
        B = load(other, sura)
        ca = sum(ch in letters for sk, _, _ in A for ch in sk); cb = sum(ch in letters for sk, _, _ in B for ch in sk)
        print(f"\nS.{sura} letters {letters}: hafs {ca}, {other} {cb}  (words {len(A)} vs {len(B)})")
        sm = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in B], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            a = A[i1:i2]; b = B[j1:j2]
            da = sum(ch in letters for sk, _, _ in a for ch in sk); db = sum(ch in letters for sk, _, _ in b for ch in sk)
            if da != db:
                print(f"   verse {a[0][2] if a else b[0][2]}: hafs {' '.join(x[1] for x in a)!s}  |  {other} {' '.join(x[1] for x in b)!s}   (counted {da} vs {db})")
