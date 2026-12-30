import React from 'react';
import { T, VERDICTS } from '../constants/data';
import { CORPUS, CENSUS } from '../constants/facts';

const BODY = '"Advent Pro", "Amiri", sans-serif';
const LABEL = '#8FA9C4';
const num = n => n.toLocaleString('en-US');

const MEANING = {
  NEW: 'Counted in December 2026, with its limits, and with a chance figure where one can fairly be given.',
  HOLDS: 'The main statement stands after re-checking. Small fixes are noted on the card.',
  CORRECTED: 'Something real is there, but its size or its meaning changed.',
  ARITHMETIC: 'The sum is right, but it measures nothing in the text.',
  WITHDRAWN: 'The figures do not come out of the text.',
  OPEN: 'Neither shown nor ruled out.',
  MISS: 'Tested the same way as the findings; came out at chance level, or the claim did not hold.',
  READING: 'An interpretation, not a count. Counting can neither confirm nor refute it.',
};

const Sheet = ({ title, children, wide }) => (
  <section className="rounded-2xl border p-5 md:p-6 mb-6" style={{ background: T.panel, borderColor: T.border, breakInside: 'avoid', columnSpan: wide ? 'all' : undefined }}>
    <h2 className="text-xl leading-tight mb-3" style={{ color: T.gold, fontFamily: '"Righteous", display' }}>{title}</h2>
    <div className={`text-[16px] leading-[1.7] flex flex-col gap-3 ${wide ? '' : 'max-w-[72ch]'}`}
         style={{ color: 'rgba(232,238,246,0.92)', fontFamily: BODY }}>{children}</div>
  </section>
);

const A = ({ href, children }) => (
  <a href={href} target="_blank" rel="noreferrer" className="underline underline-offset-2 hover:text-white" style={{ color: T.teal }}>{children}</a>
);

// The Quran's own letters, kept in their left-to-right place inside an English sentence.
const Ar = ({ children }) => <bdi lang="ar" style={{ fontFamily: '"Amiri", serif', fontSize: '1.15em' }}>{children}</bdi>;

// How the numbers on this site are produced, and what the site does not claim.
export const MethodPanel = () => (
  <div className="flex flex-col gap-6">
    <div className="max-w-3xl">
      <h1 className="text-[28px] md:text-4xl mb-3" style={{ color: T.gold, fontFamily: '"Righteous", display' }}>How the counting is done</h1>
      <p className="ar-note text-[15.5px]" lang="ar" style={{ color: T.goldLt }}>
        كل عدٍّ في هذا الموقع مأخوذ من نص المصحف نفسه ويمكن تكراره. تُقارَن الأرقام بالمصادفة، ويُعرض مع النتائج مختارات مما جُرّب ولم يثبت.
        ولم يراجع هذه الدراسة حتى الآن أحد من أهل الاختصاص. وقد كُتبت برامج العدّ باستخدام نماذج الذكاء الاصطناعي، وبها أيضاً جرت إعادة العدّ وقراءة الآيات في سياقها والمراجعة.
      </p>
    </div>

    <div className="md:columns-2 gap-6">
      <Sheet title="The text">
        <p>
          Every count is made on the Tanzil "simple clean" text of the Quran in the Hafs reading: 114 surahs, {num(CORPUS.verses)} verses.
          Letters are folded to the 28 of the alphabet: <Ar>أ إ آ</Ar> count as <Ar>ا</Ar>, <Ar>ة</Ar> as <Ar>ه</Ar>, <Ar>ى ئ</Ar> as <Ar>ي</Ar>,
          and <Ar>ؤ</Ar> as <Ar>و</Ar>. The hamza on the line (<Ar>ء</Ar>) is not counted. This edition of the text carries no vowel marks.
        </p>
        <p>
          The basmala that heads 112 surahs is counted (19 letters each), which gives {num(CORPUS.letters)} letters; without it the text
          has {num(CORPUS.letters - 112 * 19)}. Where a card uses another spelling it says so: the card on the number 19 uses the Uthmani
          spelling, and two cards compare eight transmissions of the text. Where a card gives a spread in per cent, it is the coefficient
          of variation taken with the population standard deviation.
        </p>
      </Sheet>

      <Sheet title="Chance">
        <p>
          A count means little until it is set against chance. For each test the same count is repeated on shuffled labels or on random
          stand-ins, with the random seed fixed so that a run can be repeated. For the test of the 14 letters against the alphabet, the
          count is made on every one of the {num(CENSUS.total)} ways to choose 14 letters from 28. The other tests use tens of thousands
          of random tries or more, or an exact formula.
        </p>
        <p>
          The p-value on a card is the share of those tries that did at least as well as the real text. It is one-sided, and it is not
          corrected for the number of tests run. Most tests were written down before they were run, but after these openings
          and the first edition's claims about them had been read, so written first does not mean blind. Where a figure comes
          from a follow-up added after a first result, or a test was chosen after seeing the data, the card says so. Surahs that
          share an opener are not separate cases; where that changes a figure, the card gives the count per opener as well.
        </p>
        <p>
          The December search stored about 250 chance figures, from roughly 60 separate tests. By the strictest correction for 250, a
          figure has to be below about 0.0002 to stand on its own. The statement after the letters (N1) passes that bar, also when
          counted once per opener, and so does the first word (N2), which is the grammar of the same sentence: one finding, not two.
          "That" against "this" (N3) passes when each use counts as one case, and when each opener or surah does; counted by
          distinct wording it does not. Its nine uses are mostly one formula repeated, so it is read as part of the same finding
          as N1. The density of <Ar>آية</Ar> passes on one of its two tests, but that test was written after the pattern had been
          seen. The other findings (the kept wordings, the written shapes, the abjad order, the timing, the closing, the rhyme, the
          number 19) do not pass it singly and are best read as descriptions or leads. The tests that found nothing are shown only
          in part.
        </p>
      </Sheet>

      <Sheet title="Long surahs">
        <p>
          Most surahs without letters are short, and short texts behave differently: their letter mix is narrower and more scattered.
          So most comparisons are made among the 61 long surahs: the 29 with letters and the 32 others that are at least as long as the
          shortest of them (Surah 68, 1,305 letters). Where a card compares with all 85 other surahs, or uses all 114, it says so. Two
          first-edition findings, the entropy gap and the PCA separation, disappear once length is matched.
        </p>
      </Sheet>

      <Sheet title="Words, roots and time">
        <p>
          Counts of words, roots and word classes use the morphology of the Quranic Arabic Corpus (version 0.4), which tags every word
          of the same text.
        </p>
        <p>
          The text does not date its surahs. Where a card speaks of time it uses the traditional order of revelation, or the traditional
          Meccan and Medinan labels, and says so. The finding on time is also checked against a clock taken from the text alone, the
          average length of a surah's verses, which is a weaker measure.
        </p>
      </Sheet>

      <Sheet title="From script to chart">
        <p>
          Every chart that plots surahs or letters (the dot strips, the scatters, the letter census, the map on the first page) draws
          data that a script writes straight from the text, and the script checks itself against the May audit before it writes anything.
          The first edition drew several charts from values typed in by hand, which is how wrong figures went unseen.
        </p>
        <p>
          The tables and count bars on the cards are typed from the output of each test. Three charts kept from the first edition
          still draw stored values: the spread of articulation scores and the Fourier peaks, both of which were run again, and the
          brainwave bands, which are the usual EEG bands and not a count from the text.
        </p>
        <p>
          The counting scripts of the second edition are public, with a note that says where to download the texts and how to run
          every count: <A href="https://github.com/bigjoe-oti/quran/tree/main/decode">the scripts and how to run them</A>. On
          13 December 2026 a run from a fresh copy gave the same results as the ones the cards were written from.
        </p>
      </Sheet>

      <Sheet title="Who has checked this study">
        <p>
          No human specialist has reviewed it yet, in the Quranic sciences, in Arabic or in statistics. The scripts were written with
          AI models, and the re-counts, the readings and the reviews of this study were done with them too. A review by a
          specialist is welcome.
        </p>
      </Sheet>

      <Sheet title="What this site does not claim">
        <p>
          No count here proves what an author intended, and none says what the letters mean. The site reports what can be counted and
          repeated, shows where its first edition was wrong, and leaves questions of meaning to readers and scholars.
        </p>
        <p>
          The cards on the classical names of the <Ar>حم</Ar> surahs, on brainwave studies and on sound lie outside the text. They are
          kept as pointers to what others have written, with the corrections the audit made.
        </p>
      </Sheet>

      <Sheet title="Corrections of 12 December 2026">
        <p>
          Every figure on the new cards was counted again by separate code, written by AI models from the wording of the cards
          alone, and the statistics were reviewed by an AI model too. All but two of the counts came out the same. What changed:
        </p>
        <ul className="list-disc pl-5 flex flex-col gap-2">
          <li>
            N2: 17 of the 85 surahs without letters open with an oath, not 15 (Surahs 51 and 52 were missed), which leaves 53 for
            "anything else", not 55. One chance figure is 0.005, not 0.006. The headline counts did not change.
          </li>
          <li>
            N9: the wider list gives 5 of 32, not 6: one match, in 34:54, was false. The card now says that words are matched as
            written, not by meaning.
          </li>
          <li>
            N10: surahs that share an opener share the verse division, so the chance figure is now given per opener (0.30). The
            statement that the division follows sound is withdrawn.
          </li>
          <li>
            N3: the chance figure is now given three ways, from 7 × 10⁻⁸ to 0.03, by what counts as one case. It is now read as
            part of the finding in N1, not as a result of its own.
          </li>
          <li>
            N1 and card 22: the narrow list is no longer called blind. The cards now say that N1 counts a first-edition finding
            again, and how many windows were run.
          </li>
          <li>
            N11: the plain-spelling figure is 0.03, not 0.06, so that it uses the same chance model as the headline.
          </li>
          <li>
            N4 to N8, N12 and N13: wording brought in line with the counts: what is a description, what is a lead, and what
            rests on a choice.
          </li>
          <li>
            Added later the same day: card N14, a sweep of every layer of the text at once, and a second chance figure on N11
            (0.025). The three strongest results of the sweep were counted again independently before the card was written; none
            is a new finding.
          </li>
          <li>
            13 December 2026: the outside sources cited on cards 26, 27, 29 and 31 were checked. The three sayings on card 26
            are in the text of Abu Ubaid's book. The study on card 27 is published as cited; its text was not read. The 2022
            review on cards 29 and 31 says what the cards say, and the 12.67% is now described as its source describes it. The
            p = 0.001 of the first edition was not found. The Arabic of N14 and N11 was corrected after a second read. The counting
            scripts of this edition were made public, with a note on how to run them. Later the same day: the watchword report
            mentioned on card 26 was read in the text of al-Tirmidhi's book, and the grade the first edition printed with it is
            al-Albani's, not al-Tirmidhi's. The 63% on card 13 became 62% when the random sets were raised from 100,000 to
            2,000,000. Card 30 now names published sources for the resonance of nasal sounds: about 250 to 300 Hz, where it
            had said near 250.
          </li>
          <li>
            14 December 2026: cards 29 and 31 were corrected again, after the first edition's own sources were read. Its
            review is a 2025 one that kept 22 studies of 236, not the 2022 one with 13 articles that this edition had named,
            and it rates 20 of the 22 at high risk of bias. The p = 0.001 was found: it is from a 2023 study, a different one
            from the 2012 paper behind the 12.67%, and the first edition's text names both. The lines here that said "13
            articles, not 22" and "not found" were this edition's mistakes.
          </li>
          <li>
            16 December 2026: card N15 was added, a search by number. Nine searches set the letters' values and counts against
            34 constants and looked for exact relations between them. Each was written and tested on a scrambled system, run
            on the real letters, and judged against thousands of stand-in systems. The real letters come out at chance level
            in all nine. Before the card was published a second model audited the scripts and found five of the first ten
            searches unsound or too weak. Four were changed, read again and run again; the fifth was withdrawn, because it
            could not be made fair to common letters, and no figure of it is used. The scripts are public with the others, in
            the folder decode/wave11, and each says what was changed in it. The same day the look of the site was made
            calmer: quieter colours, no glow and no moving decoration. No wording and no figure changed with it.
          </li>
          <li>
            17 December 2026: the Overview and card N13 now name the search by number, and card N15 gained one worked
            example of a joined number. The bar at the top was redrawn: a shorter name block and larger tabs, each in the
            colour of the verdict it lists. On the Overview, pointing at a surah on the map no longer shifts the page, and
            the box that reads the surah out keeps one size. No figure changed.
          </li>
          <li>
            18 December 2026: card N16 was added, a reading of every far pointing word in the text (<Ar>ذلك، تلك</Ar> and
            their joined forms, 523 places) by two readers working apart, both AI models, under rules written down before the reading; cards
            N1 and N13 now point to it. A new page, Word Counts, was added beside the letters: four cards on word counts that
            are widely repeated (angels and devils, "day" and "month", Jesus and Adam) and on the rule called{' '}
            <Ar>واو الثمانية</Ar>. Each word was counted three ways with the rules written down first, and counted a second
            time independently; fifteen of the written forms were also compared across the eight transmissions, surah by
            surah. The scripts are public with the others, in the
            folders decode/wave12 and decode/wave13, and so are the two readers' tables of marks, one line for each of the 523 places. On this page the meanings of two verdicts, "New count" and "Found nothing",
            were widened to cover cards that carry no chance figure. No earlier figure changed.
          </li>
          <li>
            30 December 2026: card N16 now says how the first reader's marks were made: 69 were typed, and the other 454 were
            filled in automatically as pointing back. The second reader wrote a note at every place and marked all 454 the same
            way. Cards N13, N16 and W4, the introductions to New Findings and Word Counts, and this page now say plainly that the
            readers, the second counts and the reviews were the work of AI models; the entry of 12 December had called one of
            them a referee. Card N3 says in words what its chart already showed: at 18:49 and 45:29 the book is a record of
            deeds. The site now states that no human specialist has reviewed the study, and that its scripts, too, were written
            with AI models. No figure changed.
          </li>
        </ul>
      </Sheet>

      <Sheet title="The verdicts" wide>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-8 gap-y-5">
          {Object.entries(VERDICTS).map(([k, v]) => (
            <div key={k} className="flex flex-col items-start gap-1.5">
              <span className="text-[11.5px] px-2 py-0.5 rounded border shrink-0 whitespace-nowrap"
                    style={{ background: `${v.color}1F`, borderColor: `${v.color}77`, color: T.text, fontWeight: 600 }}>
                <b style={{ color: v.color === T.red ? '#E28E97' : v.color === T.blue ? '#7AA7DC' : v.color }}>{v.glyph}</b> {v.label}
              </span>
              <span className="text-[14.5px] leading-snug" style={{ color: T.dim }}>{MEANING[k]}</span>
            </div>
          ))}
        </div>
      </Sheet>

      <Sheet title="Dates">
        <div className="grid grid-cols-[112px_1fr] gap-x-4 gap-y-2 text-[15.5px]">
          <span className="font-mono text-[12px] pt-0.5" style={{ color: LABEL }}>March 2026</span>
          <span>First edition: 35 findings, published as "mathematical signatures".</span>
          <span className="font-mono text-[12px] pt-0.5" style={{ color: LABEL }}>May 2026</span>
          <span>Audit: every figure counted again from the text. Most headline numbers failed.</span>
          <span className="font-mono text-[12px] pt-0.5" style={{ color: LABEL }}>December 2026</span>
          <span>Second edition: each finding carries its verdict, and the new counts are added.</span>
          <span className="font-mono text-[12px] pt-0.5" style={{ color: LABEL }}>12 Dec 2026</span>
          <span>Review: the new counts made again by separate code. The corrections are listed on this page.</span>
        </div>
      </Sheet>

      <Sheet title="Sources">
        <p>
          Quran text: Tanzil Project, <A href="https://tanzil.net">tanzil.net</A> (simple clean and Uthmani editions).
        </p>
        <p>
          Morphology: Quranic Arabic Corpus, version 0.4, <A href="https://corpus.quran.com">corpus.quran.com</A>, used under the GNU
          General Public License.
        </p>
        <p>
          The eight transmissions (Hafs, Shu'ba, Warsh, Qalun, al-Duri, al-Susi, al-Bazzi, Qunbul): the texts of the King Fahd Glorious
          Quran Printing Complex, <A href="https://qurancomplex.gov.sa">qurancomplex.gov.sa</A>.
        </p>
        <p>
          Order of revelation and the Meccan and Medinan labels: Tanzil's surah metadata.
        </p>
      </Sheet>
    </div>
  </div>
);
