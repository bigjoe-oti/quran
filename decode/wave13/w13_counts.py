#!/usr/bin/env python3
"""
decode/wave13/w13_counts.py - thirteenth wave (2026-12-18): words said to mirror each other.
Quran-only.

Text and unit. The 6,236 numbered verses as the morphology file gives them; one word = its
stem with whatever is joined to it. The basmala is counted where it is a numbered verse (1:1)
or part of one (27:30); the 112 unnumbered ones hold none of the words below.

Three counting rules, DECLARED BEFORE ANY COUNT WAS TAKEN:
  A  every form: all words whose dictionary form is the word, singular, dual and plural, with
     any joined particle or pronoun. The verdict rests on this rule.
  B  singular only.
  C  singular with no pronoun joined after it (يوم but not يومهم).
A claim HOLDS when it comes out under rule A. When it comes out only under B or C, the
verdict is "only by a chosen rule", and the rule is named.

The claims. The figures are the ones usually quoted for these counts; they are recalled, not
taken from a source:
  angels = devils (88 and 88) ; day 365 ; days 30 ; month 12 ; Jesus = Adam (25 and 25) ;
  skies against earth ; the number 19 ; the number 7 ; al-Fatiha has 7 verses ; the basmala
  has 19 letters.

Control for "equal pairs". PAIRS below was fixed before counting: opposites and companions,
the claimed ones among them. For each pair and each rule: equal or not. Chance that a pair is
equal: among all noun-like words of the text whose count lies between half and twice the
first word's count, the share whose count is exactly the same (likewise for the second word;
the two shares are averaged). The sum over the pairs is the number of equal pairs to expect.

NOT USED (note added after the run and after an independent recount, 2026-12-18). The chance
column and the "expected by chance" line are still printed, and no card quotes them. They are
unsound: the shares come from single dictionary forms while several pairs combine forms; they
cover rule A only; a pair picked by hand because it is equal has no fair chance of this kind;
and one pair, summer and winter (1 and 1), supplies 0.73 of the 2.02 expected. What is
reported is the plain count: how many of the listed pairs are equal under each rule.

Writes results/w13_counts.json (local, not published).
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import load_corpus  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)

# word -> (lemmas as the morphology file spells them, parts of speech or None, gender or None)
W = {
    "day يوم": (["yawom"], None, None), "that-day يومئذ": (["yawoma}i*"], None, None),
    "month شهر": (["$ahor"], None, None), "year سنة": (["sanap", "siniyn"], None, None), "year عام": (["EaAm"], None, None),
    "night ليل": (["layol", "layolap"], None, None), "daytime نهار": (["nahaAr"], None, None),
    "angel ملك": (["malak"], None, None), "devil شيطان": (["$ayoTa`n"], None, None), "Iblis إبليس": (["<iboliys"], None, None),
    "Jesus عيسى": (["EiysaY"], None, None), "Adam آدم": (["A^dam"], None, None),
    "Messiah المسيح": (["masiyH"], None, None), "Mary مريم": (["maroyam"], None, None),
    "sky سماء": (["samaA^'"], None, None), "earth أرض": ([">aroD"], None, None),
    "this-world الدنيا": (["d~unoyaA"], None, None), "hereafter الآخرة": (["A^xir"], None, "F"),
    "life حياة": (["Hayaw`p"], None, None), "death موت": (["mawot"], None, None),
    "man رجل": (["rajul", "rijaAl"], None, None), "woman امرأة": (["{mora>at", "nisaA^'"], None, None),
    "garden جنة": (["jan~ap"], None, None), "fire نار": (["naAr"], None, None), "hell جهنم": (["jahan~am"], None, None),
    "sun شمس": (["$amos"], None, None), "moon قمر": (["qamar"], None, None),
    "good خير": (["xayor"], None, None), "evil شر": (["$ar~"], None, None),
    "faith إيمان": (["<iyma`n"], None, None), "unbelief كفر": (["kufor"], None, None),
    "believer مؤمن": (["mu&omin", "m~u&ominap", "m~u&omina`t"], None, None),
    "unbeliever كافر": (["kaAfir", "ka`firuwn", "kaAfirap", "kawaAfir"], None, None),
    "light نور": (["nuwr"], None, None), "darkness ظلمات": (["Zuluma`t"], None, None),
    "land بر": (["bar~"], {"N"}, None), "sea بحر": (["baHor"], None, None),
    "male ذكر": (["*akar"], None, None), "female أنثى": ([">unvaY`", ">unvayayon"], None, None),
    "heat حر": (["Har~"], None, None), "cold برد": (["barod"], None, None),
    "summer صيف": (["S~ayof"], None, None), "winter شتاء": (["$~itaA^'"], None, None),
    "benefit نفع": (["nafoE"], None, None), "harm ضر": (["Dar~", "Dur~"], None, None),
    "good-deed حسنة": (["Hasanap", "Hasana`t"], None, None), "bad-deed سيئة": (["say~i}ap", "say~i_#aAt"], None, None),
    "east مشرق": (["ma$oriq"], None, None), "west مغرب": (["magorib"], None, None),
    "right يمين": (["yamiyn"], None, None), "left شمال": (["$~imaAl", "$amaA^}il"], None, None),
    "truth حق": (["Haq~"], None, None), "falsehood باطل": (["ba`Til"], None, None),
    "guidance هدى": (["hudFY"], None, None), "error ضلال": (["Dala`l", "Dala`lap"], None, None),
    "rich غني": (["ganiY~"], None, None), "poor فقير": (["faqiyr"], None, None),
    "living حي": (["Hay~"], None, None), "dead ميت": (["m~ay~it", "m~ayot", "mayotap"], None, None),
    "reward ثواب": (["vawaAb"], None, None), "punishment عقاب": (["EiqaAb"], None, None),
    "many كثير": (["kaviyr", "kaviyrap"], None, None), "few قليل": (["qaliyl", "qaliylap"], None, None),
    "good-things طيب": (["Tay~ib", "Tay~ibap", "Tay~iba`t"], None, None), "bad-things خبيث": (["xabiyv", "xabiyvap", "xabiyva`t"], None, None),
    "strong قوي": (["qawiY~"], None, None), "weak ضعيف": (["DaEiyf"], None, None),
    "happy سعيد": (["saEiyd"], None, None), "wretched شقي": (["$aqiy~"], None, None),
    "certainty يقين": (["yaqiyn"], None, None), "doubt شك": (["$ak~"], None, None),
    "seven سبع": (["saboE", "saboEap"], None, None), "eight ثمانية": (["vama`niyap", "vama`niY", "vaAmin"], None, None),
}
PAIRS = [("angel ملك", "devil شيطان"), ("Jesus عيسى", "Adam آدم"), ("sky سماء", "earth أرض"), ("this-world الدنيا", "hereafter الآخرة"),
         ("life حياة", "death موت"), ("man رجل", "woman امرأة"), ("garden جنة", "fire نار"), ("sun شمس", "moon قمر"),
         ("night ليل", "daytime نهار"), ("good خير", "evil شر"), ("faith إيمان", "unbelief كفر"), ("believer مؤمن", "unbeliever كافر"),
         ("light نور", "darkness ظلمات"), ("land بر", "sea بحر"), ("male ذكر", "female أنثى"), ("heat حر", "cold برد"),
         ("summer صيف", "winter شتاء"), ("benefit نفع", "harm ضر"), ("good-deed حسنة", "bad-deed سيئة"), ("east مشرق", "west مغرب"),
         ("right يمين", "left شمال"), ("truth حق", "falsehood باطل"), ("guidance هدى", "error ضلال"), ("rich غني", "poor فقير"),
         ("living حي", "dead ميت"), ("reward ثواب", "punishment عقاب"), ("many كثير", "few قليل"), ("good-things طيب", "bad-things خبيث"),
         ("strong قوي", "weak ضعيف"), ("happy سعيد", "wretched شقي"), ("certainty يقين", "doubt شك")]

# ---- the morphology file, word by word ----------------------------------------------------
words = {}
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    c = words.setdefault((s, v, w), {"lem": None, "pos": None, "num": "S", "gen": None, "pron": False, "form": ""})
    c["form"] += form
    if feat.startswith("SUFFIX") and "PRON:" in feat:
        c["pron"] = True
    if feat.startswith("STEM"):
        parts = feat.split("|")
        for f in parts:
            if f.startswith("POS:"):
                c["pos"] = f[4:]
            elif f.startswith("LEM:"):
                c["lem"] = f[4:]
            elif f in ("MP", "FP", "P"):
                c["num"] = "P"
            elif f in ("MD", "FD"):
                c["num"] = "D"
        c["gen"] = "F" if any(f in ("F", "FS", "FP", "FD") for f in parts) else ("M" if any(f in ("M", "MS", "MP", "MD") for f in parts) else None)

by_lem = defaultdict(list)
for k, c in words.items():
    if c["lem"]:
        by_lem[c["lem"]].append((k, c))


def take(name):
    lems, pos, gen = W[name]
    out = []
    for lem in lems:
        assert by_lem[lem], f"no such lemma in the file: {lem}"
        out += [(k, c) for k, c in by_lem[lem] if (pos is None or c["pos"] in pos) and (gen is None or c["gen"] == gen)]
    return out


def counts(name):
    ws = take(name)
    a = len(ws)
    b = sum(1 for _, c in ws if c["num"] == "S")
    cc = sum(1 for _, c in ws if c["num"] == "S" and not c["pron"])
    return {"A": a, "B": b, "C": cc, "plural": sum(1 for _, c in ws if c["num"] == "P"), "dual": sum(1 for _, c in ws if c["num"] == "D")}


R = {name: counts(name) for name in W}
print(f"{'word':24s} {'A all':>6s} {'B sing':>6s} {'C bare':>6s} {'plural':>6s} {'dual':>5s}")
for name, c in R.items():
    print(f"{name:24s} {c['A']:6d} {c['B']:6d} {c['C']:6d} {c['plural']:6d} {c['dual']:5d}")

# ---- chance that a pair is equal -----------------------------------------------------------
pop = Counter()
for lem, ws in by_lem.items():
    n = sum(1 for _, c in ws if c["pos"] in ("N", "PN", "ADJ", "T"))
    if n:
        pop[lem] = n
vals = sorted(pop.values())


def share(c):
    near = [x for x in vals if c / 2 <= x <= 2 * c]
    return (sum(1 for x in near if x == c) - 1) / max(1, len(near) - 1) if c in near else sum(1 for x in near if x == c) / max(1, len(near))


print("\npairs (rule A / B / C):")
eq = {"A": [], "B": [], "C": []}
expect = 0.0
rows = []
for a, b in PAIRS:
    ca, cb = R[a], R[b]
    p = (max(0.0, share(ca["A"])) + max(0.0, share(cb["A"]))) / 2
    expect += p
    flags = "".join(r if ca[r] == cb[r] else "." for r in "ABC")
    for r in "ABC":
        if ca[r] == cb[r]:
            eq[r].append((a, b, ca[r]))
    rows.append({"a": a, "b": b, "A": [ca["A"], cb["A"]], "B": [ca["B"], cb["B"]], "C": [ca["C"], cb["C"]], "chance_equal_A": round(p, 4)})
    print(f"  {a:22s} {b:22s} A {ca['A']:4d} {cb['A']:4d} | B {ca['B']:4d} {cb['B']:4d} | C {ca['C']:4d} {cb['C']:4d} | equal: {flags} | chance {p:.3f}")
print(f"\nequal pairs of {len(PAIRS)}: rule A {len(eq['A'])}, rule B {len(eq['B'])}, rule C {len(eq['C'])}; expected by chance under rule A: {expect:.2f} (not used, see the opening note)")
for r in "ABC":
    print("  rule", r, eq[r])

# ---- the day, in every part ----------------------------------------------------------------
print("\nthe word day (يوم), by part:")
cells = Counter()
for _, c in take("day يوم"):
    cells[(c["num"], "with pronoun" if c["pron"] else "bare", c["pos"])] += 1
for k in sorted(cells):
    print("  ", k, cells[k])
print("   that-day (يومئذ):", R["that-day يومئذ"]["A"])

# ---- the numbers ---------------------------------------------------------------------------
seq = sorted(words)
nineteen = [k for i, k in enumerate(seq[:-1]) if words[k]["lem"] == "tisoEap" and words[seq[i + 1]]["lem"] in ("Ea$ar", "Ea$or", "Ea$arap", "Ea$orap") and seq[i + 1][:2] == k[:2]]
print("\nnineteen (تسعة عشر) as a number:", [f"{s}:{v}" for s, v, _ in nineteen])
print("seven, every form:", R["seven سبع"]["A"], "| verses:", sorted({f"{k[0]}:{k[1]}" for k, _ in take("seven سبع")}, key=lambda x: tuple(map(int, x.split(":")))))
corpus = load_corpus()
HARAKAT = re.compile(r"[ً-ْٰـ]")
basmala = HARAKAT.sub("", corpus.surahs[0].ayaat[0].raw)
print("al-Fatiha verses in this numbering:", len(corpus.surahs[0].ayaat))
print("basmala:", basmala, "| written letters:", len(basmala.replace(" ", "")), "| words:", len(basmala.split()))

json.dump({"counts": R, "pairs": rows, "equal": {r: eq[r] for r in eq}, "expected_equal_A": round(expect, 3),
           "day_parts": {" / ".join(k): n for k, n in cells.items()}, "nineteen": [list(k) for k in nineteen]},
          open(OUT / "w13_counts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
