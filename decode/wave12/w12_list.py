#!/usr/bin/env python3
"""
decode/wave12/w12_list.py - twelfth wave (2026-12-18): which way does "that" point?
Quran-only. No chance figure: this is a census by reading.

Note added 2026-12-30: both readers are AI models. The first typed 69 marks and w12_put.py filled in
the other 454 as B; the second marked every item. The rules below are unchanged.

Question. Right after the letters, nine surahs open with a far pointing word and a name of
the Book (2:2 "ذلك الكتاب"; "تلك آيات ..." in 10, 12, 13, 15, 26, 27, 28, 31). Does the far
pointing word, anywhere in the text, point at something that has not yet been said?

Units. Every word the morphology file tags as a pointing word with the lemma ذلك (ذلك, تلك,
ذلكم, ذلكما, ذلكن, with or without a joined و ف أ ب ل ك), plus تلكم / تلكما and ذانك.
أولئك (plural, 204 uses) is not covered.

Reading rules, DECLARED BEFORE ANY ITEM WAS READ. Each reader gives every item two marks.

  dir - what the word points at:
    B  back: the thing was said earlier in the text, in the same verse or the verses before
       it (a statement, an event, a thing, a person, a group, a place, a time).
    F  forward: the thing is said only after the pointing word; nothing before it in the
       text can be what is meant.
    S  scene: the thing is present in the scene of the speech and was not named or
       described in the text before the pointing word.
    U  unclear: the reader cannot choose; the note says between which marks.
  For items joined to ك (كذلك, "like that"): mark what "that" is, by the same four marks.
  A thing counts as "said earlier" when it was described without being named.
  When "that" could be read both as resuming what was said and as introducing what
  follows, mark U and name both.

  how - the construction:
    P  the word stands alone (subject, object, after a preposition): "ذلك بأنهم", "بعد ذلك".
    N  the word is directly followed by a noun carrying ال that names the same thing:
       "ذلك اليوم", "ذلك الفوز العظيم", "تلك الجنة".
    K  joined to ك: "كذلك", "وكذلك".

  A reader may open more of the surah than the item shows. Nothing outside the Quran's text
  is used. The nine surah openings are marked like every other item; what they come out as
  is reported separately, because for them "earlier in the text" is the letters themselves.

Writes results/w12_items.json and results/w12_items.txt (local, not published).
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forensic"))
from quran_forensic import MUQATTAAT_SURAHS, load_corpus  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
BWF = dict(zip("AbtvjHxd*rzs$SDTZEgfqklmnhwyYp'><&}|{`", "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإؤئآاا"))
LEMMAS = {"*a`lik", "tilokum", "*a`nik"}
PLAIN = re.compile(r"^[وفأ]?[بلك]?(ذلك|ذلكم|ذلكما|ذلكن|تلك|تلكم|تلكما|ذانك)$")
HARAKAT = re.compile(r"[ً-ْٰـ]")


def ar(b):
    return "".join(BWF.get(c, "") for c in b)


# ---- the morphology file, word by word ----------------------------------------------------
Q = defaultdict(lambda: defaultdict(dict))
for line in open(ROOT / "forensic/phase3d_data/qac-morphology.txt", encoding="utf-8"):
    if not line.startswith("("):
        continue
    loc, form, _tag, feat = line.rstrip("\n").split("\t")
    s, v, w, _ = (int(x) for x in loc[1:-1].split(":"))
    c = Q[s][v].setdefault(w, {"form": "", "lem": None, "pos": None, "feat": "", "pre": [], "det": False})
    c["form"] += form
    if feat.startswith("PREFIX"):
        c["pre"].append(form)
        if "Al+" in feat:
            c["det"] = True
    if feat.startswith("STEM"):
        c["feat"] = feat
        for f in feat.split("|"):
            if f.startswith("POS:"):
                c["pos"] = f[4:]
            elif f.startswith("LEM:"):
                c["lem"] = f[4:]

corpus = load_corpus()
TEXT = {(a.surah, a.aya): HARAKAT.sub("", a.raw).split() for su in corpus.surahs for a in su.ayaat}


def clip(words, n, tail=True):
    if len(words) <= n:
        return " ".join(words)
    return ("… " + " ".join(words[-n:])) if tail else (" ".join(words[:n]) + " …")


items, mismatch = [], []
for s in range(1, 115):
    for v in sorted(Q[s]):
        ws = [Q[s][v][w] for w in sorted(Q[s][v])]
        hits = [i for i, w in enumerate(ws) if w["pos"] == "DEM" and w["lem"] in LEMMAS]
        if not hits:
            continue
        plain = TEXT[(s, v)]
        spots = [i for i, t in enumerate(plain) if PLAIN.match(t)]
        if len(spots) != len(hits):
            mismatch.append((s, v, len(hits), len(spots)))
            continue
        for i, j in zip(hits, spots):
            w = ws[i]
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            joined_k = any(p.startswith("ka") for p in w["pre"])
            how = "K" if joined_k else ("N" if nxt is not None and nxt["det"] and nxt["pos"] in ("N", "PN", "ADJ") else "P")
            marked = plain[:j] + ["«" + plain[j] + "»"] + plain[j + 1:]
            before = []
            for back in (2, 1):
                if (s, v - back) in TEXT:
                    before.append(f"[{s}:{v - back}] " + clip(TEXT[(s, v - back)], 28))
            after = f"[{s}:{v + 1}] " + clip(TEXT[(s, v + 1)], 14, tail=False) if (s, v + 1) in TEXT else ""
            items.append({
                "id": len(items) + 1, "s": s, "v": v, "word": j + 1, "of": len(plain), "form": plain[j],
                "gender": w["feat"].split("|")[-1], "how_hint": how,
                "verse_first": j == 0, "letter_surah": s in MUQATTAAT_SURAHS,
                "before": before, "verse": " ".join(marked), "after": after,
            })

json.dump(items, open(OUT / "w12_items.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
with open(OUT / "w12_items.txt", "w", encoding="utf-8") as f:
    for it in items:
        f.write(f"#{it['id']}  {it['s']}:{it['v']}  word {it['word']} of {it['of']}  hint {it['how_hint']}\n")
        for b in it["before"]:
            f.write(f"    {b}\n")
        f.write(f"  > {it['verse']}\n")
        if it["after"]:
            f.write(f"    {it['after']}\n")
        f.write("\n")

print("items", len(items), "| verses where the two texts disagree on the count:", mismatch)
print("by form:", Counter(HARAKAT.sub("", it["form"]) for it in items).most_common())
print("by hint:", Counter(it["how_hint"] for it in items))
print("first word of its verse:", sum(it["verse_first"] for it in items))
