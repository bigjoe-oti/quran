"""Third batch: Fourier bins and peaks, the pooled-rate check for the word aya, and the number of chance figures on record."""
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import MUQATTAAT_SURAHS, load_corpus  # noqa: E402

rng = np.random.default_rng(42)

# (b) bins above 4 sigma against local peaks above 4 sigma, on the first edition's own sequence
NM = {"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "ئ": "ي", "ؤ": "و"}
root = ET.parse(ROOT / "quran-simple-clean.xml").getroot()
parts = []
for s in root.findall("sura"):
    for a in s.findall("aya"):
        if "bismillah" in a.attrib:
            parts.append(a.get("bismillah"))
        parts.append(a.get("text"))
seq = np.array(list("".join(NM.get(c, c) for c in "".join(parts) if c not in {"ء", " ", "\n", "\t"})))
for L in "قنصم":
    psd = np.abs(np.fft.rfft((seq == L).astype(float))) ** 2
    psd[0] = 0
    z = (psd - psd.mean()) / psd.std()
    above = z > 4
    peaks = int(np.sum(above[1:-1] & (z[1:-1] > z[:-2]) & (z[1:-1] >= z[2:])))
    top = np.argsort(-z)[:5]
    print(f"(b) {L}: written {int((seq == L).sum())} | bins above 4 sigma {int(above.sum())} | local peaks above 4 sigma {peaks} | top z {[round(float(z[k]), 2) for k in top]} at periods {[round(len(seq) / k, 2) for k in top]}")

# (f) the word aya: pooled rates, labels shuffled over surahs
corpus = load_corpus()
MUQ = set(MUQATTAAT_SURAHS)
length = np.array([s.char_count for s in corpus.surahs])
P61 = [int(i + 1) for i in np.where(length >= min(length[s - 1] for s in MUQ))[0]]
META = json.load(open(ROOT / "decode/wave3_inputs.json", encoding="utf-8"))["meta"]
lem, nw = defaultdict(Counter), Counter()
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, _form, _tag, feat = line.rstrip("\n").split("\t")
    s = int(loc[1:-1].split(":")[0])
    if feat.startswith("STEM") and "POS:INL" not in feat:
        nw[s] += 1
        for f in feat.split("|"):
            if f.startswith("LEM:"):
                lem[s][f[4:]] += 1
AYA = "'aAyap"
for nm, pool in (("the 61 long surahs", P61), ("Meccan long surahs", [s for s in P61 if META[str(s)]["type"] == "Meccan"])):
    k = np.array([lem[s][AYA] for s in pool], float)
    w = np.array([nw[s] for s in pool], float)
    g = np.array([s in MUQ for s in pool])

    def gap(m):
        return 1000 * k[m].sum() / w[m].sum() - 1000 * k[~m].sum() / w[~m].sum()

    ob = gap(g)
    nl = np.array([gap(rng.permutation(g)) for _ in range(20_000)])
    print(f"(f) {nm}: {int(g.sum())} with letters, {int((~g).sum())} without | pooled {1000 * k[g].sum() / w[g].sum():.2f} vs {1000 * k[~g].sum() / w[~g].sum():.2f} | "
          f"gap {ob:.2f}, p = {(np.sum(nl >= ob) + 1) / 20_001:.4f}")

# (g) chance figures stored by the December search
def leaves(o, path=""):
    if isinstance(o, dict):
        for kk, v in o.items():
            yield from leaves(v, f"{path}/{kk}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, o


def is_p(path):
    last = path.rsplit("/", 1)[-1].split("[")[0]
    parts = path.split("/")
    return (last == "p" or last.startswith("p_") or last.endswith("_p") or last in ("corrected_p", "naive", "fair", "null_rate")
            or (len(parts) > 2 and parts[-2] == "p"))


total, small, tiny, per = 0, 0, 0, {}
names = Counter()
for f in sorted((ROOT / "decode").glob("wave*_results.json")):
    d = json.load(open(f, encoding="utf-8"))
    ps = [(p, v) for p, v in leaves(d) if is_p(p) and isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1]
    per[f.name] = (len(ps), sum(v < 0.05 for _, v in ps), sum(v < 0.05 / 300 for _, v in ps))
    total += len(ps)
    small += sum(v < 0.05 for _, v in ps)
    tiny += sum(v < 0.05 / 300 for _, v in ps)
    names.update(p.rsplit("/", 1)[-1].split("[")[0] for p, _ in ps)
print("(g) stored chance figures:", total, "| below 0.05:", small, "| below 0.05/300:", tiny)
for kf, v in per.items():
    print("   ", kf, v)
print("    key names:", dict(names))
