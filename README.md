<a href="https://quranmath.vercel.app"><img src="public/og-image.jpg" alt="The Opening Letters, Re-counted from the Text: a ring map of the 28 letters and the 29 surahs that open with disconnected letters" width="100%"></a>

# The Opening Letters of the Quran, Re-counted from the Text

**الحروف المقطعة · إعادة العدّ من النص · الطبعة الثانية**

Fourteen letters of the Arabic alphabet open 29 of the Quran's 114 surahs. This project counts what can be counted about them, compares the counts with chance where a fair comparison can be made, and publishes the results with their limits. This is the second edition (December 2026); it also shows which claims of the first edition (March 2026) failed.

**[Live site](https://quranmath.vercel.app)** · **[Method](https://quranmath.vercel.app/#method)** · **[Run the counts](decode/README.md)** · **[Article](https://jservo.com/jservo-ai-blog/muqattaat-quran-opening-letters/)**

**Review status.** No human specialist has reviewed this study yet. The scripts were written, and the re-counts, readings and reviews were done, with AI models. A review by a specialist in the Quranic sciences, in Arabic or in statistics is welcome.

## The main count

In 22 of the 29 surahs, the first or second word after the letters is one of five words for the revelation: the Book (كتاب), the Recitation (قرآن), the Reminder (الذكر), the sending-down (تنزيل) or the signs (آيات). There are 32 other surahs at least as long as the shortest of the 29; in 2 of them one of these words is among the first two, the basmala aside.

What limits it:

- **The list is not blind.** It comes from a list written in May 2026 to re-test a first-edition claim about these same openings. A wider list, drawn up after seeing what the first one missed, gives 26 of 29 against 3 of 32.
- **The two-word window was one of seven tried**, and it gave the strongest figure. The weakest, the first word alone, gives 13 of 29 against 1 of 32.
- **Surahs that share an opener are not separate cases.** The 29 surahs have 14 different openers; الم, for example, opens six of them. Counting an opener only when all its surahs fit, the result is 9 of 14 openers against 2 of 32 surahs.
- **Words are matched by form, not by meaning**: the five words by their spelling, the wider list by root.

The full account is on [card N1](https://quranmath.vercel.app/#n1).

## What the site shows

### The first edition, checked again

The first edition (March 2026) printed 35 findings as "mathematical signatures of intentional design". In May 2026 every one of them was checked again, the counts against the text itself. All 35 stay on the site; each card shows its verdict and, where there was a figure to check, what was printed and what the text gives.

| Verdict | Findings | Meaning |
|---|---:|---|
| Holds | 1 | The main statement stands after re-checking |
| Corrected | 14 | Something real is there, but its size or its meaning changed |
| Arithmetic only | 4 | The sum is right, but it measures nothing in the text |
| Withdrawn | 15 | The figures do not come out of the text |
| A reading | 1 | An interpretation that counting can neither confirm nor refute |

### Added in December 2026

| Cards | What they cover |
|---|---|
| [N1 to N10, N16](https://quranmath.vercel.app/#new) | Eleven new cards, not eleven separate findings. N1 to N4 and N16 describe one pattern, the sentence that follows the letters, from five sides, and N1 is finding 22 of the first edition counted again |
| [N11](https://quranmath.vercel.app/#n11) | The number 19, still an open question |
| [N12](https://quranmath.vercel.app/#n12), [N14](https://quranmath.vercel.app/#n14), [N15](https://quranmath.vercel.app/#n15) | What found nothing: a selection of tests, a full sweep of the text, and a search by number |
| [N13](https://quranmath.vercel.app/#n13) | Where this leaves the question |
| [W1 to W4](https://quranmath.vercel.app/#words) | Beside the letters: widely repeated word counts in the Quran (such as "day" 365 times), whether equal counts are usual in the text, and the claimed rule of the "and" of eight (واو الثمانية) |

Every tab and every card has its own link: `#new` for a tab, `#n1` for a new finding, `#f22` for finding 22 of the first edition.

## What it does not claim

No count here proves intent or design, and none says what the letters mean. The site reports what can be counted and repeated, shows where its first edition was wrong, and leaves questions of meaning to readers and scholars.

## How the counting is done

- **Text.** The Tanzil "simple clean" text, in the transmission of Hafs from Asim: 114 surahs, 6,236 verses. Letters are folded to the 28 of the alphabet: أ إ آ are counted as ا, and ة as ه, and ى ئ as ي, and ؤ as و; the hamza on the line is not counted. With the basmala that heads 112 surahs counted, the text has 331,259 letters; without it, 329,131. The card on the number 19 uses the Uthmani spelling, and some cards compare eight transmissions.
- **Chance.** Where a count is compared with chance, it is set against shuffled labels or random stand-ins under a fixed random seed, or against an exact formula. For the test of the 14 letters against the alphabet, the count is made on every one of the 40,116,600 ways to choose 14 letters from 28.
- **Number of tests.** The December search stored about 250 chance figures from roughly 60 separate tests. The figures on the cards are one-sided and not corrected for that number. The Method page says which would pass a strict correction; most of the new findings, taken singly, would not.
- **Long surahs.** Most surahs without letters are short, and short texts behave differently. Most comparisons are made among the 61 long surahs: the 29 with letters and the 32 others at least as long as the shortest of them (Surah 68, 1,305 letters).
- **Words and roots.** Word-level counts use the morphology of the Quranic Arabic Corpus, version 0.4.
- **Time.** The text does not date its surahs. Where a card speaks of time it uses the traditional order of revelation and says so.
- **Order of work.** Most tests were written down before they were run, but after the openings and the first edition's claims had been read, so they were not blind. A selection of the tests that found nothing is on the site with its figures.

The [Method page](https://quranmath.vercel.app/#method) gives the full account and a dated list of the corrections made since 12 December 2026.

## Run it yourself

**The counts.** The scripts are in [`decode/`](decode/). They need Python 3.11 or later with `numpy`, `scipy` and `scikit-learn`. The texts they read are not in this repository: [`decode/README.md`](decode/README.md) says where to download them, gives a checksum for each, and lists the commands in order.

**The site.** It needs Node.js 18, 20, or 22 and later. It builds without the downloaded texts: the chart data is already in `src/constants/facts.js`.

```bash
git clone https://github.com/bigjoe-oti/quran
cd quran
npm install
npm run dev       # development server on localhost:5173
npm run build     # production bundle in dist/
```

## Repository layout

| Path | Contents |
|---|---|
| `src/constants/panels.jsx` | The text of every card |
| `src/constants/facts.js` | Chart data, written from the text by `decode/site_data.py`; not edited by hand |
| `src/constants/data.jsx` | Theme colours, verdicts and stored chart values |
| `src/components/` | The overview map, the cards, the charts and the Method page |
| `decode/` | The counting scripts of the second edition |
| `forensic/` | The text loader the scripts share, and three distance tables from the May 2026 audit |

The site is built with React 18, Vite 6 and Tailwind CSS 3. The charts are hand-written SVG, with no chart library. Vercel deploys it from `main`, with Vercel Analytics.

The other records of the May 2026 audit are kept outside this repository. Three first-edition files (`ARCHITECTURE.md`, `IDE_DEPLOYMENT_PROMPT.md` and `QuranMuqattaatAnalysis.jsx`) were removed on 13 December 2026 because this edition supersedes their figures; they remain in the history, up to commit `cabb5f2`. A fourth, `patch_panels.py`, was removed on 30 December 2026 for the same reason and remains in the history up to commit `5b497a6`.

## Sources

- **Quran text:** [Tanzil Project](https://tanzil.net), simple clean and Uthmani editions (Creative Commons Attribution 3.0).
- **Morphology:** [Quranic Arabic Corpus](https://corpus.quran.com), version 0.4 (GNU General Public License).
- **Eight transmissions** (Hafs, Shu'ba, Warsh, Qalun, al-Duri, al-Susi, al-Bazzi and Qunbul): the texts of the [King Fahd Glorious Quran Printing Complex](https://qurancomplex.gov.sa), from the copies in [quran-data-kfgqpc](https://github.com/thetruetruth/quran-data-kfgqpc).
- **Order of revelation, and the Meccan and Medinan labels:** Tanzil's surah metadata.

## Corrections and reviews

If a figure does not match your own count of the text, [open an issue](https://github.com/bigjoe-oti/quran/issues) with the surah, the letter or word, and your count. Specialists who would like to review the study can use the same page.

## Credit

A study by **Yousef Ali**, 2026.

[Built & Engineered By J. SERVO LLC.](https://jservo.com)
