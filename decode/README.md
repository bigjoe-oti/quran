# Counting scripts

These are the scripts behind the second edition's numbers. Each one reads the text of the Quran, runs the tests named in its opening comment, and prints its counts, so anyone can run them and compare with the cards on the site.

The texts the scripts read are not in this repository. Download them from their sources (table below) and save them at the paths shown. The records and scripts of the May 2026 audit are not here either, with one exception: three tables of distances between the 114 surahs, which `wave1.py` and `wave2.py` read (see the end of this note).

## What you need

- Python 3.11 or later, with `numpy`, `scipy` and `scikit-learn` (`pip install numpy scipy scikit-learn`). The numbers on the site were produced with numpy 2.4, scipy 1.16 and scikit-learn 1.7.
- The files below. Paths are from the top folder of the repository.

| Save as | What it is | Where to get it |
|---|---|---|
| `quran-simple-clean.xml` | Tanzil Quran Text, Simple Clean, version 1.1, XML | https://tanzil.net/download/ |
| `decode/data_uthmani/quran-uthmani.xml` | Tanzil Quran Text, Uthmani, version 1.1, XML, with pause marks, sajdah signs and rub-el-hizb signs | https://tanzil.net/download/ |
| `decode/data_meta/quran-data.xml` | Tanzil metadata: the traditional order of revelation, and Meccan or Medinan | https://tanzil.net/res/text/metadata/quran-data.xml |
| `forensic/phase3d_data/qac-morphology.txt` | Quranic Arabic Corpus, morphology, version 0.4 | https://corpus.quran.com/download/ |
| `decode/data_riwayat/*.json` (eight files) | The King Fahd Complex text of eight transmissions | https://github.com/thetruetruth/quran-data-kfgqpc |

The eight transmission files are saved under short names:

| Save as | File in the source repository |
|---|---|
| `hafs.json` | `hafs/data/hafsData_v18.json` |
| `shouba.json` | `shouba/data/ShoubaData08.json` |
| `warsh.json` | `warsh/data/warshData_v10.json` |
| `qaloon.json` | `qaloon/data/QaloonData_v10.json` |
| `doori.json` | `doori/data/DooriData_v09.json` |
| `soosi.json` | `soosi/data/SoosiData09.json` |
| `bazzi.json` | `bazzi/data/BazziData_v07.json` |
| `qumbul.json` | `qumbul/data/QumbulData_v07.json` |

SHA-256 of the copies used, to check that you have the same files:

```
6749535e733f42821b5de1232004dc805bc9d3f4d4ce8c25e4d01930343d7790  quran-simple-clean.xml
c5052534d63d3856ce25413ff464d0b609f90169a202a1615aa8707efec81244  decode/data_uthmani/quran-uthmani.xml
8867c1d88191472adec9db694b3cd9f135b1a2ef580574d32cf888dcb22c5c7a  decode/data_meta/quran-data.xml
a1d12923815341face765083805d2148ed2d9f5cc3f7d6665219d887675d8c46  forensic/phase3d_data/qac-morphology.txt
5d8bb91726e482839d0057633cb1973031e4d706fa9604eea5e08892f20ba140  decode/data_riwayat/hafs.json
f105da3949e0b8092e3abcd23a539c9bef4c9b7474f15d29848471f150ade667  decode/data_riwayat/shouba.json
f05d0dc652fd46b38563cacb13242f76f80db4cc64d25873da0bce157253872f  decode/data_riwayat/warsh.json
18465c40ebeec40a92eb98745c9b89796ac6e31f6e93988883dfb6602faaea95  decode/data_riwayat/qaloon.json
169b949d6cedd93ddb21728c16057d5ac7faf673ac10e0f213bb5dec1dc90d7d  decode/data_riwayat/doori.json
81af638398efa88308803c06a961d7019daf2e87e822b8acae24df05a82aa81b  decode/data_riwayat/soosi.json
2ff11a126e0f15f161b88f83528c0b11d24f69f474baabf02d8864cd93ed15ce  decode/data_riwayat/bazzi.json
3a0377bd943def12711b15cc71a65214fb902a5df70240b87df13c7b516a7888  decode/data_riwayat/qumbul.json
```

A different checksum on a Tanzil file usually means a different download option. The scripts never change the downloaded files.

## How to run

Run everything from the top folder of the repository. The whole set takes about four minutes on a recent laptop.

1. Turn the downloads into the small input files the other scripts read. These three use the standard library only and are run with `-I`, because they read downloaded files.

```bash
python3 -I decode/uthmani_counts.py decode/data_uthmani/quran-uthmani.xml decode/uthmani_counts.json
python3 -I decode/prep3.py decode/data_meta/quran-data.xml decode/data_riwayat decode/wave3_inputs.json
python3 -I decode/prep6.py decode/data_riwayat decode/wave6_inputs.json
```

2. The waves, in order. Each prints its counts, and most write `decode/<name>_results.json`.

```bash
for w in wave1 wave1b wave2 wave2b wave3 wave3b wave3c wave4 wave4b wave5 wave5b wave6 wave7 wave7b; do
  python3 decode/$w.py
done
```

3. The numbers and chart data the site quotes. The last command rewrites `src/constants/facts.js`; `git diff` should then show no change to it.

```bash
python3 decode/site_facts.py
python3 decode/site_facts.py 0
python3 decode/site_data.py
```

`decode/site_checks_1.py`, `2` and `3` take no arguments and print a few further figures the cards quote.

4. The full sweep of card N14. Each stage runs on scrambled labels by default, which is how it was written and tested; `ENGINE_REAL=1` runs it on the real labels. Results go to `decode/engine/results/`.

```bash
for s in s1a_affinity s2_built s3_rhythm s4_order s5_fingerprint s7_nineteen; do
  python3 decode/engine/$s.py
  ENGINE_REAL=1 python3 decode/engine/$s.py
done
ENGINE_REAL=1 python3 decode/engine/s6_followups.py
ENGINE_REAL=1 python3 decode/engine/s8_arrangement.py
```

5. The search by number of card N15. It needs `quran-simple-clean.xml` only. Each module runs on a fixed stand-in system by default, which is how it was written and tested; `WAVE11_REAL=1` runs it on the real letters. A module prints its tables and its one figure, and writes `decode/wave11/results/<name>.json`. The modules use `numpy` only and run on eight processes.

```bash
for m in m1_wide m2_deep m3_numberings m4_exact m6_rules m7_skips m8_values m9_across m10_joined; do
  python3 decode/wave11/$m.py
  WAVE11_REAL=1 python3 decode/wave11/$m.py
done
```

`python3 decode/wave11/ledger.py` prints the nine figures side by side. `python3 decode/wave11/calibrate.py m6_rules 40` runs a module on 40 stand-in systems that have nothing designed into them; a sound module gives them figures spread evenly between 0 and 1. Its opening comment says which leans it can show and which it cannot. `m5_invariants.py` is in the folder but was withdrawn: it is not part of the loop and no figure of it is used.

6. The reading of the far pointing word, card N16. It needs `quran-simple-clean.xml` and the morphology file.

```bash
python3 decode/wave12/w12_list.py
python3 decode/wave12/w12_view.py
python3 decode/wave12/w12_tally.py
```

`w12_list.py` lists every far pointing word (523 places) and holds the reading rules in its opening comment. `w12_view.py` cuts a window of text around each place and writes the sheets both readers worked from; `python3 decode/wave12/w12_view.py show 20 17 18` prints whole verses. `w12_tally.py` sets the two readings side by side. The marks themselves are two tables, `decode/wave12/results/w12_read_a.tsv` and `w12_read_b.tsv`: one line for each place, with the direction, the construction and, where the reader wrote one, a short note. Both readers are AI models. The scripts above do not produce these two tables again, so they are kept in the repository; everything else in that folder is written by the scripts. `w12_put.py` is the tool the first reader's marks were recorded with: 69 marks were typed, each with a note, and the tool filled in the other 454 as pointing back. The second reader wrote a note at every place.

7. The word counts of the Word Counts page. The first two need `quran-simple-clean.xml` and the morphology file; the third reads the eight transmissions, uses the standard library only and is run with `-I`.

```bash
python3 decode/wave13/w13_counts.py
python3 decode/wave13/w13_waw.py
python3 -I decode/wave13/w13_across.py decode/data_riwayat
```

`w13_counts.py` counts each word by three rules written in its opening comment (every form, the singular only, the singular with no pronoun joined) and lists the 31 pairs. It still prints a chance column and an "expected by chance" line: they are unsound, no card quotes them, and the opening comment says why. `w13_waw.py` holds the checks of card W4: every word for eight, a search for lists whose items stand side by side with no و, and every verse that names gates. Its search finds candidate runs; which words make up a list, and where its eighth item falls, was decided by reading. `w13_across.py` counts fifteen written forms in each of the eight transmissions and compares them surah by surah.

What these searches can and cannot show:

- Each compares the real letters with stand-in systems. A figure near 1 means the real letters score as the stand-ins do. It does not mean that every single match was examined and dismissed: one match placed on purpose would sit unseen among the many that chance gives.
- A second model audited the ten scripts on 16 December 2026, after their first run on the real letters. Every figure reproduced. It found three searches unsound (modules 5, 6 and 8) and parts of two others (modules 4 and 10) unable to return a small figure whatever the text held. The five were changed and read again. The second reading found module 5 still unfair to common letters and module 6 still leaning under the Book's own arrangement. Module 5 was withdrawn: it was not run on the real letters in that form and no figure of it is used. Module 6 was changed once more and read a third time. Modules 4, 6, 8 and 10 were then run again on the real letters; their first results are not used. Each script's opening comment says what changed.
- The lean of module 6, measured before and after its last change on the same 100 random letter sets under the Book's arrangement: its deal table was at or below 0.05 for 10 of them before and for 6 after (5 is the fair number). `python3 decode/wave11/calibrate.py m6_rules 100 random 1 book` repeats the second count.
- Module 8 has a known lean, stated in its opening comment: its "within" table marks too many systems whose most frequent openers carry very small values. Its figure for the real letters is 1.000, so the lean does not bear on the result.
- Module 10 is not independent of module 1: a joined number keeps the leading digits of its first part. Its figure for the real letters (0.081, the lowest of the nine) comes from one near match of module 1 counted many times: with all 29 surahs together, 49 of the 62 joined numbers within 0.001% of a constant begin with 5446.
- In the constants tables, two of the three rows ("constants reached" and "tightest") favour systems with common letters, which have more valid combinations. The real letters are common, so this leans towards finding something.
- The modules were written one after another, each run on the real letters when it was ready, so the later ones were written with the earlier results known.
- Module 7's count at skip 1, the letters side by side, mostly measures the article ال.

## What is where

- `forensic/quran_forensic.py`: loads the text and reduces it to the 28 bare letters. Every count goes through it.
- `decode/wave1.py` to `decode/wave7b.py`: the tests of 9 to 11 December 2026. A file ending in `b` or `c` holds the attempts to knock down the wave before it, or follow-ups to it.
- `decode/site_facts.py`, `decode/site_data.py`, `decode/site_checks_1.py` to `3`: the figures and chart data the cards quote.
- `decode/engine/`: the full sweep. `core.py` holds the text loaders and the random stand-ins every result is compared with, `features.py` the measures per surah, and `s1a` to `s8` one stage each.
- `decode/wave11/`: the search by number of 16 December 2026. `w11.py` holds what the modules share (the text in two views, the stand-in systems, the matching of numbers to constants); `m1` to `m10` are the searches, each with its grid written out in its opening comment (nine are reported; `m5` was withdrawn and says why); `ledger.py` prints their figures together and `calibrate.py` tests a module on stand-in systems.
- `decode/wave12/`: the reading of the far pointing word of 18 December 2026 (card N16).
- `decode/wave13/`: the word counts of 18 December 2026 (cards W1 to W4).
- `decode/riwayat_diff.py`: a helper that lists the words by which two transmissions differ in a surah.

All random draws use fixed seeds (42 in the waves and the sweep; the modules of `decode/wave11` name theirs), so a run on the same files gives the same numbers.

## The three stored tables

`wave1.py` and `wave2.py` ask whether surahs with the same opener are closer to one another than other surahs. For that they read three tables computed in the May 2026 audit, each giving a distance between every pair of the 114 surahs:

- `forensic/phase3/burrows_delta_words.npz`: by the frequencies of the 100 most common words
- `forensic/phase7/phase7b_ncd_zlib.npz`: by how well two surahs compress together
- `forensic/phase8/phase8a_semantic_distance.npz`: by meaning, from a multilingual sentence-embedding model run on the verses

They are stored here as they were computed. The scripts that built them are not in this repository, so these three tables can be used but not rebuilt from here. The scripts read only the numeric array named `distance`.
