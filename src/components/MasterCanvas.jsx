import React from 'react';
import { useTooltip } from '../context/TooltipContext';
import Defs from './Defs';
import { T, HAMIN, RING_GUIDE, VERDICTS } from '../constants/data';
import { polar, iso } from '../utils/math';
import { LETTERS28, OPENINGS, LONG_OTHERS, CORPUS } from '../constants/facts';

const cx = 500, cy = 500;
const TABS_METHOD = 5;   // the Method tab
const ONE = new Set([38, 50, 68]);
const BODY = '"Advent Pro", "Amiri", sans-serif';
const KUFI = '"Reem Kufi", sans-serif';
const QURAN = '"Amiri", serif';   // the Quran's own letters, set in naskh
const LABEL = '#8FA9C4';
const num = n => n.toLocaleString('en-US');
const at = (i, n) => -90 + (i * 360) / n;   // first mark at the top, then clockwise
const FIRST_WORD = { pointing: 'a pointing word (that, those, thus)', noun: 'a bare noun', oath: 'an oath', other: 'a sentence that stands alone' };
const HIT = { background: 'rgba(208, 180, 109,0.2)', color: T.goldLt, borderRadius: 4, padding: '0 5px' };
const HIT_WIDE = { color: T.goldLt, borderRadius: 4, padding: '0 5px', boxShadow: `inset 0 0 0 1.5px ${T.gold}` };
const BTN = 'text-[13px] px-3 py-1.5 rounded-lg border transition-colors hover:bg-white/5 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#80D4E0]';

// The four parts of the readout, each drawn for one surah.
const Opener = ({ o }) => (
  <span className="readout-opener block text-[44px] leading-none whitespace-nowrap" lang="ar" style={{ color: T.gold, fontFamily: QURAN, fontWeight: 700 }}>{o.opener}</span>
);
const Ident = ({ o }) => {
  const state = o.narrow ? { text: 'Opens on the revelation ·\u00A0narrow list', color: T.gold }
    : o.wide ? { text: 'Opens on the revelation ·\u00A0wide list only', color: T.goldLt }
    : { text: 'Does not open on the revelation', color: T.red };
  return (
    <>
      <div className="text-lg leading-tight" style={{ color: T.text, fontFamily: '"Righteous", display' }}>Surah {o.s}</div>
      <div className="text-[13px] flex items-start gap-1.5" style={{ color: T.dim, fontFamily: BODY, fontWeight: 600 }}>
        <i className="inline-block w-2 h-2 mt-[6px] rounded-full shrink-0" style={{ background: o.narrow || !o.wide ? state.color : 'transparent', border: `2px solid ${state.color}` }}/>
        {state.text}
      </div>
    </>
  );
};
const Words = ({ o }) => (
  <p className="readout-words leading-relaxed pb-3 border-b" dir="rtl" lang="ar" style={{ color: T.text, fontFamily: QURAN, borderColor: T.border }}>
    <span style={{ color: T.goldLt }}>{o.opener}</span>{' '}
    {o.words.split(' ').map((w, i) => (
      <React.Fragment key={i}><span style={o.wide && i === o.pos - 1 ? (o.narrow ? HIT : HIT_WIDE) : undefined}>{w}</span>{' '}</React.Fragment>
    ))}
    <span style={{ color: LABEL }}>…</span>
  </p>
);
const Facts = ({ o }) => (
  <dl className="grid grid-cols-[124px_1fr] gap-x-3 gap-y-1.5 text-[13.5px] leading-snug" style={{ fontFamily: BODY }}>
    {[
      ['First word', FIRST_WORD[o.cls]],
      ['Revelation word', o.wide ? `word ${o.pos} after the letters` : `not until word ${o.pos}`],
      ['Order of revelation', `${o.order} of 114, by tradition`],
      ['The letters', o.ownVerse ? `a verse of their own${o.rhyme ? ', rhyming with the next' : ''}` : 'inside a longer first verse'],
      ['At the close', o.close ? 'the last three verses name the Book again' : 'the last three verses do not name the Book'],
    ].map(([k, v]) => (
      <React.Fragment key={k}>
        <dt style={{ color: LABEL }}>{k}</dt>
        <dd style={{ color: T.text }}>{v}</dd>
      </React.Fragment>
    ))}
  </dl>
);

// Holds a part of the readout at the size of its largest version: every surah's version is laid out in the same cell,
// unseen, under the one that shows. So going from surah to surah changes the words and moves nothing.
const Sizers = React.memo(({ part: Part }) => OPENINGS.map(x => (
  <div key={x.s} aria-hidden="true" className="invisible [grid-area:1/1] min-w-0"><Part o={x}/></div>
)));
const Fixed = ({ part: Part, o, className = '' }) => (
  <div className={`grid ${className}`}>
    <Sizers part={Part}/>
    <div className="[grid-area:1/1] min-w-0"><Part o={o}/></div>
  </div>
);

// One surah read off the map: its opener, the words after it, and what the counts say about it.
const Readout = ({ o, onPrev, onNext }) => (
  <div className="readout rounded-xl border p-4" style={{ background: T.card, borderColor: `${T.gold}66` }} aria-live="polite">
    <div className="readout-head">
      <Fixed part={Opener} o={o} className="justify-self-start"/>
      <Fixed part={Ident} o={o} className="readout-id min-w-0"/>
      <div className="flex gap-1.5">
        <button type="button" onClick={onPrev} aria-label="Previous letter-surah" className={`${BTN} min-w-[44px] min-h-[44px] !text-xl`} style={{ color: T.text, borderColor: T.borderBr, fontFamily: BODY, fontWeight: 700 }}>‹</button>
        <button type="button" onClick={onNext} aria-label="Next letter-surah" className={`${BTN} min-w-[44px] min-h-[44px] !text-xl`} style={{ color: T.text, borderColor: T.borderBr, fontFamily: BODY, fontWeight: 700 }}>›</button>
      </div>
    </div>
    <Fixed part={Words} o={o} className="mt-3"/>
    <Fixed part={Facts} o={o} className="mt-3"/>
  </div>
);

// Overview: the correction notice, the tally of verdicts, and one map of the letters and the 29 surahs drawn from counts.
export const MasterCanvas = ({ tiles = [], onOpen = () => {} }) => {
  const { showTooltip, hideTooltip, moveTooltip } = useTooltip();
  const [sel, setSel] = React.useState(2);            // the surah shown in the readout
  const [guide, setGuide] = React.useState(2);        // the open entry of the reading guide
  const [large, setLarge] = React.useState(false);   // phones: the map at 2.4 times, panned by scrolling
  const mapBox = React.useRef(null);
  React.useEffect(() => {
    const b = mapBox.current;
    if (b && large) { b.scrollLeft = (b.scrollWidth - b.clientWidth) / 2; b.scrollTop = (b.scrollHeight - b.clientHeight) / 2; }
  }, [large]);
  const tip = text => ({ onMouseEnter: e => showTooltip(text, e), onMouseMove: moveTooltip, onMouseLeave: hideTooltip });
  // Pointing chooses a surah once the pointer has rested on it for a moment, so crossing the ring on the way to
  // somewhere else does not run through every surah under the pointer. A click or tap chooses at once.
  const rest = React.useRef(0);
  const point = s => { clearTimeout(rest.current); rest.current = setTimeout(() => setSel(s), 80); };
  const unpoint = () => clearTimeout(rest.current);
  React.useEffect(() => unpoint, []);
  const maxN = Math.max(...LETTERS28.map(l => l.n));
  const top3 = new Set([...LETTERS28].sort((a, b) => b.n - a.n).slice(0, 3).map(l => l.l));
  const opens = OPENINGS.filter(o => o.wide).length, strict = OPENINGS.filter(o => o.narrow).length;
  const wideOnly = OPENINGS.filter(o => o.wide && !o.narrow).map(o => o.s);
  const others = { narrow: LONG_OTHERS.filter(o => o.narrow).length, wide: LONG_OTHERS.filter(o => o.wide).length };
  const held = (tiles.find(t => t.verdict === 'HOLDS') || {}).n;
  const order = OPENINGS.map(o => o.s);
  const step = d => setSel(s => order[(order.indexOf(s) + d + order.length) % order.length]);
  const chosen = OPENINGS.find(o => o.s === sel);
  const hm0 = polar(cx, cy, 318, at(order.indexOf(40), 29) - 5), hm1 = polar(cx, cy, 318, at(order.indexOf(46), 29) + 5);

  return (
    <div className="w-full flex flex-col items-center gap-6 px-2 py-6">

      {/* ── Correction notice ─────────────────────────────────────── */}
      <div className="text-center max-w-4xl">
        <p className="text-[13px] font-mono mb-3" style={{ color: T.dim }}>Second edition · December 2026</p>
        <p className="text-[15px] md:text-lg mb-2" style={{ color: T.muted, fontFamily: '"Righteous", display' }}>
          <span className="line-through" style={{ textDecorationColor: 'rgba(217, 113, 124,0.85)', textDecorationThickness: '2px' }}>
            Mathematical Signatures of Intentional Design
          </span>
        </p>
        <h1 className="text-3xl md:text-[46px] leading-tight"
            style={{ color: '#E7CF91', fontFamily: '"Righteous", display', paddingBottom: '8px' }}>
          The Opening Letters,<br/>Re-counted from the Text
        </h1>
        <p className="text-lg mt-3" dir="rtl" lang="ar" style={{ color: T.goldLt, fontFamily: KUFI, textWrap: 'balance' }}>
          الحروف المقطعة · إعادة العدّ من النص · 29 سورة · 14 حرفاً
        </p>
        <p className="text-[16.5px] md:text-[17.5px] leading-relaxed mt-5 mx-auto max-w-[68ch]" style={{ color: 'rgba(232,238,246,0.92)', fontFamily: BODY }}>
          The first edition of this site (March 2026) printed 35 findings about the 14 letters that open 29 surahs.
          In May 2026 every one of them was checked again, the counts against the text itself. {held} {held === 1 ? 'stands' : 'stand'};
          the other {35 - held} were corrected, set aside as arithmetic only, withdrawn, or kept as a reading that counting cannot settle.
          This edition shows, card by card, what was printed and what the text gives, and adds what new counting found.
          No human specialist has reviewed it yet; re-counts and reviews were done with AI models.
        </p>
      </div>

      {/* ── Tally of verdicts ─────────────────────────────────────── */}
      <div className="flex flex-col items-center gap-2.5">
        <div className="flex flex-wrap justify-center items-end gap-x-8 gap-y-4">
          {[
            { title: 'What became of the 35 findings', list: tiles.filter(t => t.verdict !== 'NEW') },
            { title: 'Added in this edition', list: tiles.filter(t => t.verdict === 'NEW') },
          ].map(group => (
            <div key={group.title} className="flex flex-col items-center gap-2">
              <p className="text-[12.5px]" style={{ color: LABEL, fontFamily: BODY }}>{group.title}</p>
              <div className={group.list.length > 1 ? 'grid grid-cols-2 sm:flex sm:flex-wrap sm:justify-center gap-3' : 'flex justify-center'}>
                {group.list.map(t => {
                  const V = VERDICTS[t.verdict];
                  return (
                    <button key={t.verdict} type="button" onClick={() => onOpen(t.tab)}
                            className="flex items-center gap-3 rounded-xl px-4 py-2.5 border text-left transition-colors hover:bg-white/5
                                       focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#80D4E0]"
                            style={{ background: `linear-gradient(${V.color}0F, ${V.color}0F), ${T.card}`, borderColor: `${V.color}59` }}>
                      <span className="text-3xl tabular-nums" style={{ color: T.text, fontFamily: '"Righteous", display' }}>{t.n}</span>
                      <span className="flex flex-col">
                        <span className="text-[13.5px]" style={{ color: T.text, fontFamily: BODY, fontWeight: 600 }}>
                          <b style={{ color: V.color === T.red ? '#E28E97' : V.color === T.blue ? '#7AA7DC' : V.color }}>{V.glyph}</b> {t.label}
                        </span>
                        <span className="text-[11px]" style={{ color: LABEL, fontFamily: BODY }}>{t.sub}</span>
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
        <p className="text-[12.5px] text-center" style={{ color: LABEL, fontFamily: BODY }}>
          Also in this edition: one open question (the number 19), a selection of the tests that found nothing, a sweep of every layer of the text, a search by number that found no code, and a note on where the question stands.
        </p>
      </div>

      {/* ── Two-column layout ─────────────────────────────────────── */}
      <div className="w-full flex flex-col xl:flex-row gap-8 items-start justify-center mt-4">

        <div className="w-full xl:w-[720px] shrink-0">
          <div ref={mapBox} className={large ? 'overflow-auto rounded-2xl' : ''} style={large ? { aspectRatio: '1 / 1' } : undefined}>
          {/* overflowAnchor: the letter in the middle changes size with the surah; without this the browser takes it as its
              scroll anchor and slides the page to follow it. */}
          <svg viewBox="0 0 1000 1000" className="block" style={{ width: large ? '240%' : '100%', maxWidth: 'none', overflowAnchor: 'none' }}
               role="img" aria-label={`Map of the opening letters. Outer ring: the 28 letters, the 14 opening letters in gold, each with a bar for how often it is written. Inner ring: the 29 surahs that open with letters, each with its opener; ${strict} of them open on the revelation by the narrow list and ${opens} by the wide one.`}>
            <Defs/>
            <circle cx={cx} cy={cy} r="490" fill="url(#gBgR)" opacity=".95"/>
            <circle cx={cx} cy={cy} r="480" fill="url(#gTealR)" opacity=".75"/>

            {/* Ring A: the 28 letters · Ring B: how often each is written */}
            <circle cx={cx} cy={cy} r="440" fill="none" stroke="#0A1525" strokeWidth="58" opacity=".9"/>
            <circle cx={cx} cy={cy} r="336" fill="none" stroke={T.grid} strokeWidth="1"/>
            {LETTERS28.map((l, i) => {
              const a = at(i, 28), p = polar(cx, cy, 440, a);
              const b0 = polar(cx, cy, 337, a), b1 = polar(cx, cy, 337 + Math.max(1.5, 72 * l.n / maxN), a);
              const t1 = polar(cx, cy, 414, a), lab = polar(cx, cy, 392, a + 5.2);
              return (
                <g key={l.l} {...tip(`${l.l}: written ${num(l.n)} times${l.in ? ' · one of the 14' : ''}`)}>
                  <line x1={b0.x} y1={b0.y} x2={t1.x} y2={t1.y} stroke={T.grid} strokeWidth="1"/>
                  <line x1={b0.x} y1={b0.y} x2={b1.x} y2={b1.y} stroke={l.in ? T.gold : '#4D6F93'} strokeWidth="11"/>
                  {top3.has(l.l) && <text x={lab.x} y={lab.y + 4} textAnchor="middle" fontSize="13" fill={T.dim}
                                          style={{ fontFamily: 'ui-monospace, Menlo, monospace' }}>{num(l.n)}</text>}
                  <circle cx={p.x} cy={p.y} r="23" fill={l.in ? T.gold : '#13233D'} stroke={l.in ? T.goldLt : T.borderBr} strokeWidth="1.5"/>
                  <text x={p.x} y={p.y + 9} textAnchor="middle" fontSize="31" fontWeight="700" fill={l.in ? T.bg : LABEL}
                        style={{ fontFamily: QURAN }}>{l.l}</text>
                </g>
              );
            })}

            {/* Ring C: the 29 surahs · Ring D: each surah's opener */}
            <circle cx={cx} cy={cy} r="265" fill="none" stroke="#0A1525" strokeWidth="60" opacity=".9"/>
            <path d={`M ${hm0.x} ${hm0.y} A 318 318 0 0 1 ${hm1.x} ${hm1.y}`} fill="none" stroke={T.blue} strokeWidth="3" strokeLinecap="round"/>
            {OPENINGS.map((o, i) => {
              const a = at(i, 29), p = polar(cx, cy, 265, a), d = polar(cx, cy, 301, a), t = polar(cx, cy, 212, a);
              const len = o.opener.replace(' ', '').length;
              const hm = HAMIN.has(o.s), one = ONE.has(o.s);
              return (
                <g key={o.s} style={{ cursor: 'pointer' }} onClick={() => { unpoint(); setSel(o.s); }} onMouseEnter={() => point(o.s)} onMouseLeave={unpoint}>
                  {o.s === sel && <>
                    <line x1={polar(cx, cy, 152, a).x} y1={polar(cx, cy, 152, a).y} x2={polar(cx, cy, 190, a).x} y2={polar(cx, cy, 190, a).y} stroke={T.goldLt} strokeWidth="1.5" opacity=".8"/>
                    <circle cx={p.x} cy={p.y} r="26" fill="none" stroke={T.text} strokeWidth="2.5"/>
                  </>}
                  <circle cx={p.x} cy={p.y} r="30" fill="transparent"/>
                  <circle cx={p.x} cy={p.y} r="19" fill={hm ? T.blue : '#13233D'} stroke={one ? T.gold : hm ? T.blue : T.teal} strokeWidth={one ? 3.5 : 1.5}/>
                  <text x={p.x} y={p.y + 5.5} textAnchor="middle" fontSize="16" fontWeight="700" fill={hm ? T.bg : T.text}>{o.s}</text>
                  {o.wide
                    ? <circle cx={d.x} cy={d.y} r={o.narrow ? 5.5 : 4.8} fill={o.narrow ? T.gold : 'none'} stroke={T.gold} strokeWidth={o.narrow ? 0 : 2.2}/>
                    : <text x={d.x} y={d.y + 6.5} textAnchor="middle" fontSize="19" fontWeight="900" fill={T.red}>✕</text>}
                  <text x={t.x} y={t.y + 7} textAnchor="middle" fontSize={len <= 2 ? 25 : len === 3 ? 21 : len === 4 ? 19 : 16}
                        fontWeight="700" fill={T.goldLt} style={{ fontFamily: QURAN }}>{o.opener}</text>
                </g>
              );
            })}

            {/* Core */}
            <circle cx={cx} cy={cy} r="150" fill={T.bg} stroke={T.gold} strokeWidth="1.5" opacity=".96"/>
            <circle cx={cx} cy={cy} r="138" fill="none" stroke={T.gold} strokeWidth="1" strokeDasharray="2,9" opacity=".6"/>
            <text x={cx} y={cy - 8} textAnchor="middle" fontSize={[0, 104, 104, 104, 84, 68, 60][chosen.opener.replace(' ', '').length] || 60} fontWeight="700" fill={T.gold}
                  style={{ fontFamily: QURAN }}>{chosen.opener}</text>
            <text x={cx} y={cy + 62} textAnchor="middle" fontSize="23" fill={T.text} style={{ fontFamily: '"Righteous", display' }}>Surah {chosen.s}</text>
            <text x={cx} y={cy + 90} textAnchor="middle" fontSize="15.5" fill={T.dim} style={{ fontFamily: BODY, fontWeight: 500 }}>
              {chosen.narrow ? 'opens on the revelation' : chosen.wide ? 'opens on it, wide list only' : 'does not open on it'}
            </text>
          </svg>
          </div>
          <div className={`flex justify-center mt-3 ${large ? '' : 'sm:hidden'}`}>
            <button type="button" onClick={() => setLarge(v => !v)} aria-pressed={large}
                    className="text-[13px] px-3 py-1.5 rounded-lg border transition-colors hover:bg-white/5
                               focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#80D4E0]"
                    style={{ color: T.text, borderColor: `${T.teal}88`, fontFamily: BODY, fontWeight: 600 }}>
              {large ? 'Fit the map to the screen' : 'Enlarge the map'}
            </button>
          </div>
          <div className="xl:hidden mt-3">
            <p className="text-[13px] mb-2 text-center" style={{ color: LABEL, fontFamily: BODY }}>Tap a surah on the map, or step through the 29 with the arrows.</p>
            <Readout o={chosen} onPrev={() => step(-1)} onNext={() => step(1)}/>
          </div>

          <div className="flex flex-wrap justify-center gap-x-5 gap-y-1.5 mt-3 text-[12.5px]" style={{ color: T.dim, fontFamily: BODY }}>
            <span className="flex items-center gap-1.5"><i className="inline-block w-2.5 h-2.5 rounded-full" style={{ background: T.gold }}/>opens on the revelation, narrow list ({strict} of 29)</span>
            <span className="flex items-center gap-1.5"><i className="inline-block w-2.5 h-2.5 rounded-full" style={{ border: `2px solid ${T.gold}` }}/>wide list only: Surahs {wideOnly.join(', ')}</span>
            <span className="flex items-center gap-1.5"><b style={{ color: T.red }}>✕</b>does not: Surahs 3, 29, 30</span>
            <span className="flex items-center gap-1.5"><i className="inline-block w-2.5 h-2.5 rounded-full" style={{ background: T.blue }}/>the seven <bdi style={{ fontFamily: QURAN }}>حم</bdi> (40 to 46)</span>
            <span className="flex items-center gap-1.5"><i className="inline-block w-3.5 h-3.5 rounded-full" style={{ border: `2.5px solid ${T.gold}`, background: '#13233D' }}/>one-letter openers: <bdi style={{ fontFamily: QURAN }}>ص ق ن</bdi></span>
          </div>
          {/* ── Four counts ───────────────────────────────────────────── */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-6">
            {[
              { label: 'Surahs that open with letters', val: '29', sub: 'of 114' },
              { label: 'Letters used', val: '14', sub: 'half of the 28' },
              { label: 'Share of all letters in the text', val: `${CORPUS.fourteenShare}%`, sub: `${num(CORPUS.fourteenAll)} of ${num(CORPUS.letters)}` },
              { label: 'Open on the revelation', val: `${strict} of 29`, sub: `${opens} by the wider list` },
            ].map(({ label, val, sub }) => (
              <div key={label} className="flex flex-col items-center text-center rounded-xl px-3 sm:px-5 py-3 border" style={{ background: T.panel, borderColor: T.border }}>
                <span className="text-[11.5px]" style={{ color: LABEL, fontFamily: BODY }}>{label}</span>
                <span className="text-xl mt-0.5" style={{ color: T.text, fontFamily: '"Righteous", display' }}>{val}</span>
                <span className="text-[11px] font-mono mt-0.5" style={{ color: LABEL }}>{sub}</span>
              </div>
            ))}
          </div>
        </div>

        {/* ── Readout, the headline count, and the guide to the map ── */}
        <div className="flex-1 flex flex-col gap-4 min-w-0 w-full">
          <div className="hidden xl:block">
            <p className="text-[13px] mb-2" style={{ color: LABEL, fontFamily: BODY }}>Point at a surah on the map, or step through the 29 with the arrows.</p>
            <Readout o={chosen} onPrev={() => step(-1)} onNext={() => step(1)}/>
          </div>

          <div className="rounded-xl border p-4" style={{ background: T.panel, borderColor: `${T.teal}66` }}>
            <div className="text-[17px] mb-1.5" style={{ color: T.gold, fontFamily: '"Righteous", display' }}>After the letters: {strict} of 29, or {opens}</div>
            <p className="text-[14.5px] leading-relaxed" style={{ color: T.dim, fontFamily: BODY }}>
              In {strict} of the 29 surahs, the first or second word after the letters is a word for the revelation from a list of five carried
              over from the May audit: the Book, the Recitation, the Reminder, the sending-down, the signs. Among the 32 other long surahs this happens
              in {others.narrow}. A wider list, drawn up afterwards, gives {opens} of 29 against {others.wide} of 32. The count is made by a written rule and can be repeated.
            </p>
            <div className="flex flex-wrap gap-2 mt-3">
              <a href="#n1" className={BTN} style={{ color: T.bg, background: T.gold, borderColor: T.gold, fontFamily: BODY, fontWeight: 700 }}>Read this finding</a>
              <button type="button" onClick={() => onOpen(1)} className={BTN} style={{ color: T.text, borderColor: `${T.teal}88`, fontFamily: BODY, fontWeight: 600 }}>
                All new findings
              </button>
              <button type="button" onClick={() => onOpen(TABS_METHOD)} className={BTN} style={{ color: T.text, borderColor: T.borderBr, fontFamily: BODY, fontWeight: 600 }}>
                How the counting is done
              </button>
            </div>
          </div>

          <div className="rounded-xl border overflow-hidden" style={{ background: T.panel, borderColor: T.border }}>
            <p className="text-[13px] px-4 pt-3 pb-2" style={{ color: LABEL, fontFamily: BODY }}>How to read the map</p>
            {RING_GUIDE.map((ring, i) => {
              const on = guide === i;
              return (
                <div key={ring.ring} className="border-t" style={{ borderColor: T.border, background: on ? T.card : 'transparent' }}>
                  <button type="button" onClick={() => setGuide(on ? -1 : i)} aria-expanded={on}
                          className="w-full flex items-center gap-2.5 px-4 py-2.5 text-left hover:bg-white/5
                                     focus-visible:outline focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-[#80D4E0]">
                    <span className="text-[11px] font-mono font-bold px-2 py-0.5 rounded shrink-0"
                          style={{ background: `${ring.color}22`, color: T.text, border: `1px solid ${ring.color}77` }}>{ring.ring}</span>
                    <span className="text-[15px]" style={{ color: on ? T.gold : T.text, fontFamily: '"Righteous", "Amiri", display' }}>{ring.title}</span>
                    <span className="ml-auto text-[15px]" style={{ color: LABEL }} aria-hidden="true">{on ? '−' : '+'}</span>
                  </button>
                  {on && (
                    <div className="px-4 pb-3.5">
                      <p className="text-[14.5px] leading-relaxed" style={{ color: T.dim, fontFamily: BODY }}>{iso(ring.desc)}</p>
                      <p className="ar-note text-[14.5px] mt-2 pt-2 border-t border-white/5" lang="ar" style={{ color: 'rgba(232,238,246,0.9)' }}>{ring.arabicDesc}</p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

    </div>
  );
};
