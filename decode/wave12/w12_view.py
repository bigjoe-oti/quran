#!/usr/bin/env python3
"""
decode/wave12/w12_view.py - the reading sheets for wave 12 (both readers use the same sheets).
Cuts each item of results/w12_items.json to a window around the pointing word and writes
results/w12_sheet_1.txt ... w12_sheet_5.txt. The window is wide enough for most items; a
reader who needs more opens the verses with:  python3 decode/wave12/w12_view.py show S V1 V2

  after a preposition or with a joined ب / ل : 14 words before, 5 after
  joined to ك                                : 26 words before, 10 after
  every other item                           : 30 words before, 8 after
  when fewer than 8 words of the verse stand before the word, the end of the previous
  verse (up to 24 words) is added, and for the first verse of a surah the surah's number.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import load_corpus  # noqa: E402

RES = Path(__file__).resolve().parent / "results"
HARAKAT = re.compile(r"[ً-ْٰـ]")
PREP = {"بعد", "قبل", "دون", "في", "من", "على", "عن", "مع", "بين", "إلى", "غير", "فوق", "وراء", "أجل", "مثل",
        "وبعد", "وفي", "ومن", "وعلى", "فمن", "وقبل"}
corpus = load_corpus()
TEXT = {(a.surah, a.aya): HARAKAT.sub("", a.raw).split() for su in corpus.surahs for a in su.ayaat}

if len(sys.argv) > 1 and sys.argv[1] == "show":
    s, v1, v2 = (int(x) for x in sys.argv[2:5])
    for v in range(v1, v2 + 1):
        if (s, v) in TEXT:
            print(f"[{s}:{v}] " + " ".join(TEXT[(s, v)]))
    sys.exit(0)

items = json.load(open(RES / "w12_items.json", encoding="utf-8"))
per = -(-len(items) // 5)
for n in range(5):
    with open(RES / f"w12_sheet_{n + 1}.txt", "w", encoding="utf-8") as f:
        for it in items[n * per:(n + 1) * per]:
            words = TEXT[(it["s"], it["v"])]
            j = it["word"] - 1
            bare = re.sub(r"^[وفأ]", "", it["form"])
            if it["how_hint"] == "K":
                b, a = 26, 10
            elif (j > 0 and words[j - 1] in PREP) or bare[0] in "بل":
                b, a = 14, 5
            else:
                b, a = 30, 8
            lo, hi = max(0, j - b), min(len(words), j + a + 1)
            win = (["…"] if lo > 0 else []) + words[lo:j] + ["«" + words[j] + "»"] + words[j + 1:hi] + (["…"] if hi < len(words) else [])
            f.write(f"#{it['id']} {it['s']}:{it['v']} {it['how_hint']}\n")
            if j < 8:
                prev = TEXT.get((it["s"], it["v"] - 1))
                if prev:
                    f.write("   ^ " + ("… " if len(prev) > 24 else "") + " ".join(prev[-24:]) + "\n")
                else:
                    f.write(f"   ^ (first verse of surah {it['s']})\n")
            f.write("   " + " ".join(win) + "\n")
print("sheets written:", per, "items each")
