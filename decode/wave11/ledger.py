#!/usr/bin/env python3
"""
decode/wave11/ledger.py - the nine module figures side by side, read from decode/wave11/results/.

A module's figure is the smallest of its table figures times the number of its tables. With nine modules the
smallest of nine such figures is itself expected to be small: the last line gives the chance that nine
searches which find nothing would show a smallest figure as low as the one seen. Module 5 was withdrawn (see
its own text) and is not listed.
"""
import json
from pathlib import Path

RES = Path(__file__).parent / "results"
MODULES = [("m1_wide", "values and counts against 34 constants, wider numbers"), ("m2_deep", "three numbers at a time; built-up constants"),
           ("m3_numberings", "seven ways of numbering the letters"), ("m4_exact", "divisors, named numbers, equalities"),
           ("m6_rules", "the opener from the surah's own numbers"),
           ("m7_skips", "the opener at equal skips"), ("m8_values", "the opener's value against its own surah"),
           ("m9_across", "exact relations between counts in different surahs"), ("m10_joined", "numbers written side by side")]

for mode, suffix in (("stand-in system (blind)", "_blind"), ("real letters", "")):
    figs = []
    print(f"\n{mode}")
    for name, what in MODULES:
        path = RES / f"{name}{suffix}.json"
        if not path.exists():
            print(f"   {name:<14} not run")
            continue
        p = json.loads(path.read_text(encoding="utf-8"))["module_p"]
        figs.append(p)
        print(f"   {name:<14} {p:.3f}   {what}")
    if figs:
        lo = min(figs)
        print(f"   smallest of {len(figs)}: {lo:.3f} · chance that {len(figs)} empty searches show one this small: {1 - (1 - lo) ** len(figs):.2f}")
