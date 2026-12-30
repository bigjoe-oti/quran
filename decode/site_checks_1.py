"""Check the AI reviewers' unstored numbers before any of them goes on the site. Seed 42 throughout."""
import json
import random
import xml.etree.ElementTree as ET
from collections import Counter

import numpy as np

from pathlib import Path
XML = str(Path(__file__).resolve().parents[1] / "quran-simple-clean.xml")
NM = {"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "ئ": "ي", "ؤ": "و"}
L28 = set("ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
MUQ = [2, 3, 7, 10, 11, 12, 13, 14, 15, 19, 20, 26, 27, 28, 29, 30, 31, 32, 36, 38, 40, 41, 42, 43, 44, 45, 46, 50, 68]

root = ET.parse(XML).getroot()
raw_parts, letters = [], {}
for s in root.findall("sura"):
    si = int(s.get("index"))
    n = 0
    for a in s.findall("aya"):
        if "bismillah" in a.attrib:
            raw_parts.append(a.get("bismillah"))
            n += sum(1 for c in a.get("bismillah") if NM.get(c, c) in L28)
        raw_parts.append(a.get("text"))
        n += sum(1 for c in a.get("text") if NM.get(c, c) in L28)
    letters[si] = n
print("letters", sum(letters.values()))

# 1. what the first edition's 335,623 counts
seq = "".join(NM.get(c, c) for c in "".join(raw_parts) if c not in {"ء", " ", "\n", "\t"})
extra = Counter(c for c in seq if c not in L28)
print("first-edition sequence length", len(seq), "| not letters:", sum(extra.values()),
      {f"U+{ord(k):04X}": v for k, v in extra.items()})

# 2. tallest Nun peak, real and shuffled
def zmax(arr):
    psd = np.abs(np.fft.rfft((arr == "ن").astype(float))) ** 2
    psd[0] = 0
    z = (psd - psd.mean()) / psd.std()
    return float(z.max()), int(z.argmax())
arr = np.array(list(seq))
print("Nun real: z %.2f at bin %d" % zmax(arr))
rng = np.random.default_rng(42)
vals = sorted(zmax(rng.permutation(arr))[0] for _ in range(200))
print("Nun, 200 shuffles: min %.2f  5%% %.2f  median %.2f  95%% %.2f  max %.2f | at or above real: %d"
      % (vals[0], vals[10], np.median(vals), vals[189], vals[-1], sum(v >= zmax(arr)[0] for v in vals)))

# 3. a run of seven or more: 29 of 114, and 29 among the 61 long surahs
long61 = sorted(s for s, n in letters.items() if n >= letters[68])
print("long surahs:", len(long61), "places", long61[:3], "...", long61[-4:])
def longest_run(pos):
    pos = sorted(pos); best = cur = 1
    for a, b in zip(pos, pos[1:]):
        cur = cur + 1 if b == a + 1 else 1
        best = max(best, cur)
    return best
random.seed(42)
N = 200000
h114 = sum(longest_run(random.sample(range(1, 115), 29)) >= 7 for _ in range(N))
h61 = sum(longest_run(random.sample(long61, 29)) >= 7 for _ in range(N))
print("run >= 7: among 114 %.4f | among the 61 long %.4f" % (h114 / N, h61 / N))
print("real longest run of letter-surahs:", longest_run(MUQ))
