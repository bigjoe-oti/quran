"""
quran_forensic.py — Single Source of Truth Utility Module
==========================================================
Establishes the canonical loading, normalization, and feature-extraction
primitives used by all phases of the Quran Forensic Stylometry project.

Design principles:
- Deterministic. Same corpus + same code = same output.
- Single-spec normalization. No phase implements its own rasm normalizer.
- Cryptographic provenance: SHA-256 of corpus + module.
- Self-verifying: includes assertions against rasm_checksum.py outputs.

Provenance of input files (verified 2026-05-15):
  quran-simple-clean.xml   SHA-256: 6749535e733f42821b5de1232004dc805bc9d3f4d4ce8c25e4d01930343d7790
  quran-simple-clean.txt   SHA-256: 94778489a786a880b166a1d90b186cd34da2d0145842147875ef966b832ba01a
  quran-simple.txt         SHA-256: 1234dd96e812a60b614122c21ff3bb076a54f444f47821d2b7a7a9ed1983afd8

Canonical source: Tanzil Quran Text Repository (https://tanzil.net/)
  - 'simple-clean' = rasm-normalized, no diacritics
  - Verified against Medina Mushaf via Tanzil's three-step protocol
"""

from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable

# ---------------------------------------------------------------------------
# CANONICAL CONSTANTS
# ---------------------------------------------------------------------------

# Pinned default corpus path. Override only with explicit intent.
DEFAULT_CORPUS_PATH = Path(__file__).resolve().parents[1] / "quran-simple-clean.xml"
EXPECTED_CORPUS_SHA256 = "6749535e733f42821b5de1232004dc805bc9d3f4d4ce8c25e4d01930343d7790"
EXPECTED_TOTAL_RASM_CHARS = 331_259      # from rasm_checksum.py
EXPECTED_SURAH_COUNT = 114
EXPECTED_AYA_COUNT = 6_236

# The 28 canonical Arabic letters in Abjad order.
BASE_28: tuple[str, ...] = tuple("ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
BASE_28_SET: frozenset[str] = frozenset(BASE_28)

# Rasm normalization map: modern orthographic variants → 28-letter skeleton.
# Matches the project's rasm_checksum.py exactly.
NORMALIZATION_MAP: dict[str, str] = {
    "أ": "ا", "إ": "ا", "آ": "ا",
    "ة": "ه",
    "ى": "ي", "ئ": "ي",
    "ؤ": "و",
}

# Characters to strip outright (hamza, whitespace).
STRIP_CHARS: frozenset[str] = frozenset({"ء", " ", "\n", "\t"})

# The 14 Muqattaat letters (canonical order from the project).
MUQATTAAT_LETTERS: tuple[str, ...] = tuple("الم صركهيعطسحقن")
MUQATTAAT_LETTERS = tuple(ch for ch in MUQATTAAT_LETTERS if ch != " ")
assert len(MUQATTAAT_LETTERS) == 14, MUQATTAAT_LETTERS

# The 29 Muqattaat surah indices (1-based).
MUQATTAAT_SURAHS: tuple[int, ...] = (
    2, 3, 7, 10, 11, 12, 13, 14, 15, 19, 20,
    26, 27, 28, 29, 30, 31, 32, 36, 38,
    40, 41, 42, 43, 44, 45, 46, 50, 68,
)

# ---------------------------------------------------------------------------
# HASHING / PROVENANCE
# ---------------------------------------------------------------------------

def sha256_file(path: str | Path) -> str:
    """Return hex SHA-256 of the file's bytes."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_text(text: str) -> str:
    """Return hex SHA-256 of a UTF-8 encoded string."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

# ---------------------------------------------------------------------------
# NORMALIZATION
# ---------------------------------------------------------------------------

def normalize_to_rasm(raw_text: str) -> str:
    """
    Reduce raw Arabic to the 28-letter canonical rasm skeleton.

    Spec:
      1. Strip STRIP_CHARS (hamza, whitespace).
      2. Apply NORMALIZATION_MAP (orthographic variants → base letter).
      3. Discard any character not in BASE_28_SET.

    Deterministic. Idempotent. Same input → same output, always.
    """
    out: list[str] = []
    for ch in raw_text:
        if ch in STRIP_CHARS:
            continue
        base = NORMALIZATION_MAP.get(ch, ch)
        if base in BASE_28_SET:
            out.append(base)
    return "".join(out)

# ---------------------------------------------------------------------------
# CORPUS LOADER
# ---------------------------------------------------------------------------

@dataclass
class Aya:
    """A single verse with raw text and rasm-normalized text."""
    surah: int          # 1-based
    aya: int            # 1-based
    raw: str            # original aya text (excluding bismillah attribute)
    bismillah: str      # bismillah attribute text if present (Surah != 1), else ""
    rasm: str           # rasm-normalized: bismillah_attr + raw

    @property
    def combined_raw(self) -> str:
        """Raw text including bismillah for non-Fatiha surahs."""
        return self.bismillah + self.raw

@dataclass
class Surah:
    """A surah with its list of ayaat and convenient accessors."""
    index: int                    # 1-based
    name: str
    ayaat: list[Aya] = field(default_factory=list)

    @property
    def rasm(self) -> str:
        """All ayaat concatenated, rasm-normalized."""
        return "".join(a.rasm for a in self.ayaat)

    @property
    def char_count(self) -> int:
        return len(self.rasm)

    @property
    def aya_count(self) -> int:
        return len(self.ayaat)

    def counts(self) -> Counter[str]:
        return Counter(self.rasm)

@dataclass
class Corpus:
    """The full Quran corpus with metadata, surahs, and provenance."""
    source_path: str
    source_sha256: str
    surahs: list[Surah] = field(default_factory=list)

    @property
    def total_chars(self) -> int:
        return sum(s.char_count for s in self.surahs)

    @property
    def total_ayaat(self) -> int:
        return sum(s.aya_count for s in self.surahs)

    @property
    def full_text(self) -> str:
        return "".join(s.rasm for s in self.surahs)

    def letter_totals(self) -> Counter[str]:
        c: Counter[str] = Counter()
        for s in self.surahs:
            c.update(s.counts())
        return c

    def by_index(self, idx_1based: int) -> Surah:
        return self.surahs[idx_1based - 1]

def load_corpus(path: str | Path = DEFAULT_CORPUS_PATH,
                verify_sha256: bool = True) -> Corpus:
    """
    Parse Tanzil XML and build the full Corpus object.

    Bismillah handling matches the project's rasm_checksum.py:
    for every surah except S.1 (Al-Fatiha, where bismillah IS the first aya),
    the 'bismillah' attribute of aya 1 is prepended to the aya text BEFORE
    normalization. This adds 112 bismillahs to the rasm sequence (S.9 has none).
    """
    path = Path(path)
    sha = sha256_file(path)
    if verify_sha256 and sha != EXPECTED_CORPUS_SHA256:
        raise ValueError(
            f"Corpus SHA-256 mismatch.\n"
            f"  expected: {EXPECTED_CORPUS_SHA256}\n"
            f"  observed: {sha}\n"
            f"This means the file at {path} differs from the canonical pinned source."
        )

    tree = ET.parse(path)
    root = tree.getroot()

    corpus = Corpus(source_path=str(path), source_sha256=sha)
    for sura_el in root.findall("sura"):
        idx = int(sura_el.get("index"))
        name = sura_el.get("name", "")
        surah = Surah(index=idx, name=name)
        for aya_el in sura_el.findall("aya"):
            raw_text = aya_el.get("text", "") or ""
            bismillah = aya_el.get("bismillah", "") or ""
            include_bismillah = bool(bismillah) and idx != 1
            combined = (bismillah if include_bismillah else "") + raw_text
            rasm = normalize_to_rasm(combined)
            surah.ayaat.append(Aya(
                surah=idx,
                aya=int(aya_el.get("index")),
                raw=raw_text,
                bismillah=bismillah if include_bismillah else "",
                rasm=rasm,
            ))
        corpus.surahs.append(surah)
    return corpus

# ---------------------------------------------------------------------------
# FEATURE EXTRACTION PRIMITIVES (for downstream phases)
# ---------------------------------------------------------------------------

def char_ngrams(text: str, n: int) -> Counter[str]:
    """Return n-gram counts over a (rasm-normalized) sequence."""
    if n < 1 or len(text) < n:
        return Counter()
    return Counter(text[i:i+n] for i in range(len(text) - n + 1))

def transition_matrix(text: str) -> Counter[tuple[str, str]]:
    """Markov-1 letter transitions: count of (prev, curr) pairs."""
    return Counter(zip(text, text[1:]))

def words_from_raw(raw_text: str) -> list[str]:
    """
    Split on whitespace and strip diacritics-style chars to get word tokens.
    Operates on RAW text (preserves word boundaries), then normalizes each word
    to its rasm skeleton. Whitespace is the only delimiter.
    """
    words: list[str] = []
    for token in raw_text.split():
        norm = normalize_to_rasm(token)
        if norm:
            words.append(norm)
    return words

def aya_rhyme_endings(surah: Surah, k: int = 3) -> list[str]:
    """Last k characters of each ayah's rasm (proxy for rhyme/saj' pattern)."""
    out: list[str] = []
    for aya in surah.ayaat:
        if len(aya.rasm) >= k:
            out.append(aya.rasm[-k:])
    return out

# ---------------------------------------------------------------------------
# SELF-VERIFICATION
# ---------------------------------------------------------------------------

# These expected values come from rasm_checksum.py output (already verified).
EXPECTED_LETTER_TOTALS: dict[str, int] = {
    "ا": 59613, "ل": 38639, "ن": 27382, "م": 27071, "ي": 25862,
    "و": 25486, "ه": 17306, "ر": 12627, "ب": 11603, "ت": 10520,
    "ك": 10497, "ع":  9405, "ف":  8747, "ق":  7034, "س":  6124,
    "د":  5991, "ذ":  4932, "ح":  4364, "ج":  3317, "خ":  2497,
    "ش":  2124, "ص":  2072, "ض":  1686, "ز":  1599, "ث":  1414,
    "ط":  1273, "غ":  1221, "ظ":   853,
}

def self_verify(corpus: Corpus) -> dict:
    """
    Cross-check this module's outputs against rasm_checksum.py and the
    constants above. Returns a verification report.
    Raises AssertionError on failure.
    """
    report = {
        "source_path": corpus.source_path,
        "source_sha256": corpus.source_sha256,
        "surah_count": len(corpus.surahs),
        "aya_count": corpus.total_ayaat,
        "total_chars": corpus.total_chars,
        "checks": {},
    }
    report["checks"]["surah_count"] = (
        corpus.surahs and len(corpus.surahs) == EXPECTED_SURAH_COUNT
    )
    report["checks"]["aya_count"] = corpus.total_ayaat == EXPECTED_AYA_COUNT
    report["checks"]["total_chars"] = corpus.total_chars == EXPECTED_TOTAL_RASM_CHARS

    totals = corpus.letter_totals()
    letter_checks = {}
    for letter, expected in EXPECTED_LETTER_TOTALS.items():
        observed = totals.get(letter, 0)
        letter_checks[letter] = {"expected": expected, "observed": observed,
                                 "match": observed == expected}
    report["checks"]["letter_totals"] = all(c["match"] for c in letter_checks.values())
    report["letter_check_detail"] = letter_checks

    # Hard assertions
    assert report["checks"]["surah_count"], f"Surah count mismatch: {len(corpus.surahs)}"
    assert report["checks"]["aya_count"], f"Aya count mismatch: {corpus.total_ayaat}"
    assert report["checks"]["total_chars"], f"Total chars mismatch: {corpus.total_chars}"
    assert report["checks"]["letter_totals"], "Letter totals mismatch — see letter_check_detail"

    return report

# ---------------------------------------------------------------------------
# CORPUS CARD GENERATION
# ---------------------------------------------------------------------------

CORPUS_VERSIONS: dict[str, dict] = {
    "quran-simple-clean.xml": {
        "sha256": "6749535e733f42821b5de1232004dc805bc9d3f4d4ce8c25e4d01930343d7790",
        "description": "Tanzil simple-clean XML, rasm-only, structured per sura/aya with bismillah attributes",
        "role": "canonical analytical source",
    },
    "quran-simple-clean.txt": {
        "sha256": "94778489a786a880b166a1d90b186cd34da2d0145842147875ef966b832ba01a",
        "description": "Tanzil simple-clean plain text, pipe-delimited sura|aya|text",
        "role": "alternate verification source",
    },
    "quran-simple.txt": {
        "sha256": "1234dd96e812a60b614122c21ff3bb076a54f444f47821d2b7a7a9ed1983afd8",
        "description": "Tanzil simple plain text with diacritics, pipe-delimited",
        "role": "diacritic-preserving reference (not used for rasm pipeline)",
    },
}

def generate_corpus_card(corpus: Corpus, output_path: str | Path) -> dict:
    """Generate corpus_card.json — the forensic provenance record."""
    totals = corpus.letter_totals()
    card = {
        "schema_version": 1,
        "generated_by": "quran_forensic.py",
        "module_sha256": sha256_file(Path(__file__).resolve()),
        "canonical_source": {
            "name": "Tanzil Quran Text Repository",
            "url": "https://tanzil.net/",
            "verification": "Three-step protocol against the Medina Mushaf",
            "files": CORPUS_VERSIONS,
        },
        "analyzed_file": {
            "path": corpus.source_path,
            "sha256": corpus.source_sha256,
            "expected_sha256": EXPECTED_CORPUS_SHA256,
            "match": corpus.source_sha256 == EXPECTED_CORPUS_SHA256,
        },
        "normalization_spec": {
            "method": "Rasm Uthmani 28-letter skeleton",
            "base_alphabet": list(BASE_28),
            "normalization_map": NORMALIZATION_MAP,
            "strip_chars": sorted(STRIP_CHARS),
            "bismillah_policy": (
                "For surahs 2..114 EXCEPT 9, prepend the 'bismillah' attribute "
                "of aya 1 to that aya's text before normalization. For Surah 1, "
                "bismillah is already in aya 1's text (no duplication). For Surah 9, "
                "no bismillah exists."
            ),
        },
        "metadata": {
            "surah_count": len(corpus.surahs),
            "aya_count": corpus.total_ayaat,
            "total_rasm_chars": corpus.total_chars,
        },
        "letter_totals": {ch: totals.get(ch, 0) for ch in BASE_28},
        "muqattaat": {
            "letters": list(MUQATTAAT_LETTERS),
            "surahs_1based": list(MUQATTAAT_SURAHS),
        },
        "per_surah": [
            {
                "index": s.index,
                "name": s.name,
                "aya_count": s.aya_count,
                "char_count": s.char_count,
                "is_muqattaat": s.index in MUQATTAAT_SURAHS,
            }
            for s in corpus.surahs
        ],
    }
    Path(output_path).write_text(
        json.dumps(card, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return card

# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 60)
    print("  PHASE 0 — FORENSIC BASELINE")
    print("=" * 60)

    print(f"\nLoading canonical corpus: {DEFAULT_CORPUS_PATH}")
    corpus = load_corpus()
    print(f"  SHA-256: {corpus.source_sha256}")
    print(f"  Surahs : {len(corpus.surahs)}")
    print(f"  Ayaat  : {corpus.total_ayaat:,}")
    print(f"  Chars  : {corpus.total_chars:,}")

    print(f"\nRunning self-verification against rasm_checksum.py constants...")
    report = self_verify(corpus)
    all_ok = all(report["checks"].values())
    print(f"  Surah count match : {report['checks']['surah_count']}")
    print(f"  Aya   count match : {report['checks']['aya_count']}")
    print(f"  Total chars match : {report['checks']['total_chars']}")
    print(f"  Letter totals match (all 28): {report['checks']['letter_totals']}")
    print(f"\n  OVERALL: {'✓ PASS' if all_ok else '✗ FAIL'}")

    card_path = Path(__file__).resolve().parent / "corpus_card.json"
    print(f"\nWriting corpus card: {card_path}")
    card = generate_corpus_card(corpus, card_path)
    print(f"  Module SHA-256: {card['module_sha256']}")
    print(f"  Card written  : {card_path.stat().st_size:,} bytes")

    print("\nPhase 0 complete.")

if __name__ == "__main__":
    main()
