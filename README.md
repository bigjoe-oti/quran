# The Opening Letters of the Quran, Re-counted from the Text

**الحروف المقطعة · الطبعة الثانية**

Live site: [quranmath.vercel.app](https://quranmath.vercel.app)

Fourteen letters of the Arabic alphabet open 29 of the Quran's 114 surahs. This site reports what can be counted about them and how each count compares with chance.

## Second edition, December 2026

The first edition (March 2026) printed 35 findings as "mathematical signatures of intentional design". In May 2026 every one of them was checked again, the counts against the text itself. One finding stands. The others were corrected, set aside as arithmetic only, withdrawn, or kept as a reading that counting cannot settle.

This edition keeps all 35 on the page. Each card shows its verdict, the figure the first edition printed and the figure the text gives.

| Verdict | Findings | Meaning |
|---|---|---|
| Holds | 1 | The main statement stands after re-checking |
| Corrected | 14 | Something real is there, but its size or its meaning changed |
| Arithmetic only | 4 | The sum is right, but it measures nothing in the text |
| Withdrawn | 15 | The figures do not come out of the text |
| A reading | 1 | An interpretation that counting can neither confirm nor refute |

It also adds what new counting found in December 2026: 10 cards, one open question (the number 19), a selection of the tests that found nothing, and a note on where the question stands. The 10 cards are not 10 separate findings: the first four describe one pattern, the sentence that follows the letters, from four sides. A review on 12 December 2026 counted every figure on the new cards again with separate code and corrected two counts and several chance figures; the Method page lists the changes.

The main new count: in 22 of the 29 surahs, the first or second word after the letters is a word for the revelation from a list of five carried over from the May audit (the Book, the Recitation, the Reminder, the sending-down, the signs). Among the 32 other long surahs this happens in 2. A wider list, drawn up after seeing what the first one missed, gives 26 of 29 against 3 of 32.

Every tab and every card has its own link (for example `#new`, `#n1` for the first new finding, `#f22` for finding 22 of the first edition).

## What the site does not claim

No count here proves what an author intended, and none says what the letters mean. The site reports what can be counted and repeated, shows where its first edition was wrong, and leaves questions of meaning to readers and scholars.

No human specialist has reviewed the study yet. The scripts were written, and the re-counts, readings and reviews were done, with AI models.

## How the counting is done

- **Text.** The Tanzil "simple clean" text in the Hafs reading: 114 surahs, 6,236 verses. Letters are folded to the 28 of the alphabet (أ إ آ count as ا, ة as ه, ى ئ as ي, ؤ as و; the hamza on the line is not counted). With the basmala counted the text has 331,259 letters; without it, 329,131.
- **Chance.** Each count is repeated on shuffled labels or on random stand-ins with a fixed random seed. For tests on the alphabet, the count is made on every one of the 40,116,600 ways to choose 14 letters from 28.
- **Long surahs.** Most surahs without letters are short, and short texts behave differently. Comparisons are made among the 61 long surahs: the 29 with letters and the 32 others at least as long as the shortest of them (Surah 68, 1,305 letters).
- **Words and roots.** Word-level counts use the morphology of the Quranic Arabic Corpus, version 0.4.
- **Time.** The text does not date its surahs. Where a card speaks of time it uses the traditional order of revelation and says so.
- **Misses.** Tests are written down before they are run, and the ones that found nothing are listed on the site with their figures.

The site's Method page gives the same account in full.

## Sources

- Quran text: [Tanzil Project](https://tanzil.net), simple clean and Uthmani editions (Creative Commons Attribution 3.0).
- Morphology: [Quranic Arabic Corpus](https://corpus.quran.com), version 0.4 (GNU General Public License).
- The eight transmissions compared on two cards: the texts of the [King Fahd Glorious Quran Printing Complex](https://qurancomplex.gov.sa).
- Order of revelation and the Meccan and Medinan labels: Tanzil's surah metadata.

## The code

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 6 |
| Styling | Tailwind CSS 3 and one stylesheet |
| Charts | Hand-written SVG, no chart library |
| Hosting | Vercel, deployed from `main`, with Vercel Analytics |
| Type | Righteous, Advent Pro, Reem Kufi, IBM Plex Sans Arabic, Amiri |

```
src/
├── App.jsx                       # shell: tabs, page links, card index, card grid
├── index.css                     # theme and layout
├── main.jsx                      # entry point
├── components/
│   ├── MasterCanvas.jsx          # overview: verdict tally and the map of letters and surahs
│   ├── FindingCard.jsx           # one finding: verdict, statement, chart, first edition vs re-count
│   ├── MethodPanel.jsx           # how the counting is done
│   ├── EditionCharts.jsx         # charts drawn for the second edition
│   ├── MiscCharts.jsx            # charts kept from the first edition
│   ├── AnalyticsCharts.jsx       # the Fourier chart
│   ├── ExactPolygon.jsx, RotatingCuboctahedron.jsx
│   ├── Header.jsx, Footer.jsx, Defs.jsx
├── constants/
│   ├── panels.jsx                # the cards: 35 first-edition findings and the new ones
│   ├── facts.js                  # chart data written by a script from the text (do not edit by hand)
│   └── data.jsx                  # theme tokens, verdicts, stored chart values
├── context/TooltipContext.jsx
└── utils/math.js
```

`src/constants/facts.js` is generated: a script reads the text and writes the counts the charts plot. The counting scripts of the second edition are in `decode/`, with `forensic/quran_forensic.py`, the loader they share; [`decode/README.md`](decode/README.md) says how to run them. The texts they read are downloaded from their sources, and the records of the May 2026 audit are kept outside this repository.

The first-edition files `ARCHITECTURE.md`, `IDE_DEPLOYMENT_PROMPT.md` and `QuranMuqattaatAnalysis.jsx` were removed from this repository on 13 December 2026, because their figures are superseded by this edition. They remain in its history, up to commit `cabb5f2`.

### Run it locally

```bash
git clone https://github.com/bigjoe-oti/quran
cd quran
npm install
npm run dev       # development server on localhost:5173
npm run build     # production bundle in dist/
```

## Corrections

If a figure on the site does not match your own count of the text, open an issue on this repository with the surah, the letter or word, and your count.

## Credit

Designed and built by **Yousef Ali, J. Servo LLC** (2026) · [www.jservo.com](https://www.jservo.com)
