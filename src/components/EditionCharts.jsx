import React from 'react';
import { T, MUQSURAHS, HAMIN } from '../constants/data';
import { useTooltip } from '../context/TooltipContext';
import { iso, stats } from '../utils/math';
import {
  QAF, NUN, SCREE, MAHAL, RUNS, PER_VERSE, OPENINGS, OTHERS_OPEN_ON_BOOK, THIS_THAT, PHRASES, SHAPES, NINETEEN,
  LETTERS28, SURAHS114, PCA114, LENGTH_CHECK, CORPUS,
} from '../constants/facts';

// Charts of the second edition. Every mark is drawn from src/constants/facts.js, which is generated from the text.

const W = 480, H = 270;
const INK = T.text, SOFT = T.dim, AXIS = '#8FA9C4', REST = '#4D6F93';
const SANS = '"Advent Pro", "Amiri", sans-serif';
const MONO = 'ui-monospace, SFMono-Regular, Menlo, "Amiri", monospace';
const QURAN = '"Amiri", serif';   // the Quran's own letters and words
const MUQ = new Set(MUQSURAHS);
const num = n => n.toLocaleString('en-US');

const useTip = () => {
  const { showTooltip, moveTooltip, hideTooltip } = useTooltip();
  return text => ({ onMouseEnter: e => showTooltip(text, e), onMouseMove: moveTooltip, onMouseLeave: hideTooltip });
};

const niceTicks = (lo, hi, n = 5) => {
  const raw = (hi - lo) / n, mag = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= raw);
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(6));
  return out;
};

const Chart = ({ title, note, children, h = H }) => (
  <svg viewBox={`0 0 ${W} ${h}`} className="w-full h-full" role="img" aria-label={`${title}. ${note || ''}`}>
    <text x="14" y="19" fill={INK} fontSize="12" fontWeight="700" style={{ fontFamily: SANS }}>{title}</text>
    {children}
    {note && <text x="14" y={h - 7} fill={SOFT} fontSize="9.5" style={{ fontFamily: SANS }}>{note}</text>}
  </svg>
);

const Legend = ({ items, y = 36 }) => {
  let x = 14;
  return (
    <g>
      {items.map(it => {
        const at = x;
        x += it.label.length * 5.1 + 24;
        return (
          <g key={it.label} transform={`translate(${at},${y})`}>
            {it.ring
              ? <circle cx="4" cy="-3.2" r="3.4" fill="none" stroke={it.color} strokeWidth="1.6"/>
              : <circle cx="4" cy="-3.2" r="3.8" fill={it.color}/>}
            <text x="12" y="0" fill={SOFT} fontSize="9.5" style={{ fontFamily: SANS }}>{it.label}</text>
          </g>
        );
      })}
    </g>
  );
};

// ── one dot per surah, stacked in bins: the whole distribution, nothing simulated ──────────────────────────────────
export const DotStrip = ({ title, note, rows, unit = '', lines = [], marks = [], legend, bins = 44, digits = 1 }) => {
  const tip = useTip();
  const x0 = 24, x1 = W - 22, base = 222, top = legend ? 70 : 58;
  const all = [...rows.map(r => r.v), ...marks.map(m => m.v), ...lines.map(l => l.v)];
  const lo = Math.min(...all), hi = Math.max(...all), pad = (hi - lo) * 0.05;
  const d0 = lo - pad, d1 = hi + pad;
  const sx = v => x0 + ((v - d0) / (d1 - d0)) * (x1 - x0);
  const bw = (x1 - x0) / bins;
  const count = {};
  const placed = [...rows].sort((a, b) => (a.hi ? 1 : 0) - (b.hi ? 1 : 0) || a.v - b.v).map(r => {
    const b = Math.min(bins - 1, Math.max(0, Math.floor((sx(r.v) - x0) / bw)));
    count[b] = (count[b] || 0) + 1;
    return { ...r, b, k: count[b] };
  });
  const maxK = Math.max(...Object.values(count));
  const rad = Math.min(3.6, bw / 2 - 0.5, (base - top) / (2 * maxK) - 0.45);
  const cx = d => x0 + (d.b + 0.5) * bw;
  const cy = d => base - rad - 1.5 - (d.k - 1) * (2 * rad + 0.9);
  const labelled = placed.filter(d => d.label).sort((a, b) => a.b - b.b);
  let last = -99, level = 0;
  labelled.forEach(d => { level = cx(d) - last < 40 ? level + 1 : 0; d.level = level; last = cx(d); });
  return (
    <Chart title={title} note={note}>
      {legend && <Legend items={legend}/>}
      <line x1={x0} y1={base} x2={x1} y2={base} stroke={T.borderBr} strokeWidth="1"/>
      {niceTicks(d0, d1, 6).map(v => (
        <g key={v}>
          <line x1={sx(v)} y1={base} x2={sx(v)} y2={base + 4} stroke={T.borderBr} strokeWidth="1"/>
          <text x={sx(v)} y={base + 15} fill={AXIS} fontSize="9" textAnchor="middle">{v}</text>
        </g>
      ))}
      {unit && <text x={x1} y={base + 28} fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>{unit}</text>}
      {lines.map(l => (
        <g key={l.label}>
          <line x1={sx(l.v)} y1={top - 8} x2={sx(l.v)} y2={base} stroke={l.color || SOFT} strokeWidth="1.2" strokeDasharray="4,4"/>
          <text x={sx(l.v) + (l.left ? -4 : 4)} y={top - 10} fill={SOFT} fontSize="9.5" textAnchor={l.left ? 'end' : 'start'}
                style={{ fontFamily: SANS }}>{l.label}</text>
        </g>
      ))}
      {placed.map(d => (
        <circle key={d.s} cx={cx(d)} cy={cy(d)} r={rad} fill={d.hi ? T.gold : REST} opacity={d.hi ? 1 : 0.85}
                stroke={d.hi ? T.bg : 'none'} strokeWidth=".6" {...tip(`Surah ${d.s}: ${d.v.toFixed(digits)} ${unit}`)}/>
      ))}
      {labelled.map(d => {
        const ly = cy(d) - rad - 5 - d.level * 12;
        return (
          <g key={`l${d.s}`}>
            {d.level > 0 && <line x1={cx(d)} y1={cy(d) - rad - 1} x2={cx(d)} y2={ly + 2} stroke={T.gold} strokeWidth=".7" opacity=".7"/>}
            <text x={cx(d)} y={ly} fill={INK} fontSize="9.5" fontWeight="700" textAnchor={cx(d) > W - 60 ? 'end' : 'middle'}
                  style={{ fontFamily: SANS }}>{d.label}</text>
          </g>
        );
      })}
      {marks.map(m => (
        <g key={m.label}>
          <circle cx={sx(m.v)} cy={base - 9} r="5" fill="none" stroke={T.red} strokeWidth="1.8" strokeDasharray="2.5,2"/>
          <text x={sx(m.v) + (sx(m.v) > W / 2 ? -9 : 9)} y={base - 6} fill="#E28E97" fontSize="9.5"
                textAnchor={sx(m.v) > W / 2 ? 'end' : 'start'} style={{ fontFamily: SANS }}>{m.label}</text>
        </g>
      ))}
    </Chart>
  );
};

export const QafStrip = () => (
  <DotStrip title="Qaf per 1,000 letters, one dot per surah" unit="Qaf per 1,000 letters"
            note="Dashed ring: the rate the first edition printed for Surah 50."
            rows={QAF.rates.map((v, i) => ({ s: i + 1, v, hi: [50, 113, 75].includes(i + 1),
              label: { 50: 'S.50', 113: 'S.113', 75: 'S.75' }[i + 1] }))}
            lines={[{ v: QAF.mean, label: `mean ${QAF.mean}`, left: true }]}
            marks={[{ v: 121.1, label: 'first edition: 121.1' }]}/>
);

export const NunStrip = () => (
  <DotStrip title="Nun per 1,000 letters, one dot per surah" unit="Nun per 1,000 letters"
            note="Dashed ring: the rate the first edition printed for Surah 68."
            rows={NUN.rates.map((v, i) => ({ s: i + 1, v, hi: [68, 56, 37, 15].includes(i + 1),
              label: { 68: 'S.68', 56: 'S.56' }[i + 1] }))}
            lines={[{ v: NUN.mean, label: `mean ${NUN.mean}`, left: true }]}
            marks={[{ v: 194.4, label: 'first edition: 194.4' }]}/>
);

// ── Qaf rate against Nun rate, all 114 surahs ───────────────────────────────────────────────────────────────────────
export const QafNunScatter = () => {
  const tip = useTip();
  const x0 = 46, x1 = W - 18, y0 = 222, y1 = 40;
  const qMax = Math.max(...QAF.rates) * 1.06, nMin = Math.min(...NUN.rates) - 6, nMax = Math.max(...NUN.rates) + 6;
  const sx = v => x0 + (v / qMax) * (x1 - x0), sy = v => y0 - ((v - nMin) / (nMax - nMin)) * (y0 - y1);
  const names = { 50: 'S.50 opens with ق', 68: 'S.68 opens with ن', 113: 'S.113: most Qaf', 56: 'S.56: most Nun' };
  return (
    <Chart title="Qaf rate against Nun rate, one dot per surah" note="Both per 1,000 letters. Gold: the two surahs named after the letters.">
      {niceTicks(0, qMax, 6).map(v => (
        <g key={`x${v}`}>
          <line x1={sx(v)} y1={y1} x2={sx(v)} y2={y0} stroke={T.grid} strokeWidth="1"/>
          <text x={sx(v)} y={y0 + 13} fill={AXIS} fontSize="9" textAnchor="middle">{v}</text>
        </g>
      ))}
      {niceTicks(nMin, nMax, 5).map(v => (
        <g key={`y${v}`}>
          <line x1={x0} y1={sy(v)} x2={x1} y2={sy(v)} stroke={T.grid} strokeWidth="1"/>
          <text x={x0 - 6} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{v}</text>
        </g>
      ))}
      <text x={x1} y={y0 + 26} fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>Qaf per 1,000 letters</text>
      <text x="12" y={(y0 + y1) / 2} fill={AXIS} fontSize="9" textAnchor="middle" transform={`rotate(-90,12,${(y0 + y1) / 2})`}
            style={{ fontFamily: SANS }}>Nun per 1,000 letters</text>
      {QAF.rates.map((q, i) => {
        const s = i + 1, n = NUN.rates[i], named = s === 50 || s === 68, peak = s === 113 || s === 56;
        return (
          <circle key={s} cx={sx(q)} cy={sy(n)} r={named ? 5 : peak ? 4.5 : 3} fill={named ? T.gold : peak ? 'none' : REST}
                  stroke={named ? T.bg : peak ? T.teal : 'none'} strokeWidth={peak ? 1.8 : 0.6} opacity={named || peak ? 1 : 0.8}
                  {...tip(`Surah ${s}: Qaf ${q}, Nun ${n} per 1,000`)}/>
        );
      })}
      {Object.entries(names).map(([s, label]) => {
        const q = QAF.rates[s - 1], n = NUN.rates[s - 1], right = sx(q) > W - 150;
        return <text key={s} x={sx(q) + (right ? -8 : 8)} y={sy(n) + 3} fill={INK} fontSize="9.5" fontWeight="700"
                     textAnchor={right ? 'end' : 'start'} style={{ fontFamily: SANS }}>{label}</text>;
      })}
    </Chart>
  );
};

// ── how much of the variation the components hold, running total ────────────────────────────────────────────────────
export const ScreeChart = () => {
  const tip = useTip();
  const x0 = 46, x1 = W - 24, y0 = 222, y1 = 46;
  const run = vs => vs.reduce((a, v) => [...a, (a[a.length - 1] || 0) + v], []);
  const cum = run(SCREE.std), raw = run(SCREE.raw);
  const need = cum.findIndex(v => v >= 90) + 1, needRaw = raw.findIndex(v => v >= 90) + 1;
  const sx = i => x0 + ((i - 1) / 13) * (x1 - x0), sy = v => y0 - (v / 100) * (y0 - y1);
  return (
    <Chart title="Share of the variation held by the first components"
           note={`29 surahs by 14 letters. Running total. 90% is reached at ${need} components, or at ${needRaw} without standardising.`}>
      <Legend items={[{ color: T.teal, label: 'each letter standardised' }, { color: T.blue, label: 'not standardised' }]}/>
      {[0, 25, 50, 75, 100].map(v => (
        <g key={v}>
          <line x1={x0} y1={sy(v)} x2={x1} y2={sy(v)} stroke={T.grid} strokeWidth="1"/>
          <text x={x0 - 6} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{v}%</text>
        </g>
      ))}
      <line x1={x0} y1={sy(90)} x2={x1} y2={sy(90)} stroke={SOFT} strokeWidth="1" strokeDasharray="4,4"/>
      <text x={x1} y={sy(90) - 4} fill={SOFT} fontSize="9.5" textAnchor="end" style={{ fontFamily: SANS }}>90%</text>
      <path d={raw.map((v, i) => `${i ? 'L' : 'M'}${sx(i + 1).toFixed(1)} ${sy(v).toFixed(1)}`).join(' ')} fill="none" stroke={T.blue} strokeWidth="2"/>
      {raw.map((v, i) => (
        <circle key={i} cx={sx(i + 1)} cy={sy(v)} r="3" fill={T.blue} stroke={T.card} strokeWidth="1.5" {...tip(`First ${i + 1}, not standardised: ${v.toFixed(1)}%`)}/>
      ))}
      <path d={cum.map((v, i) => `${i ? 'L' : 'M'}${sx(i + 1).toFixed(1)} ${sy(v).toFixed(1)}`).join(' ')} fill="none" stroke={T.teal} strokeWidth="2"/>
      {cum.map((v, i) => (
        <g key={i}>
          <circle cx={sx(i + 1)} cy={sy(v)} r="4" fill={i < 4 ? T.gold : T.teal} stroke={T.card} strokeWidth="2"
                  {...tip(`First ${i + 1}: ${v.toFixed(1)}%`)}/>
          <text x={sx(i + 1)} y={y0 + 13} fill={AXIS} fontSize="9" textAnchor="middle">{i + 1}</text>
        </g>
      ))}
      <circle cx={sx(4)} cy={sy(90)} r="5.5" fill="none" stroke={T.red} strokeWidth="1.8" strokeDasharray="2.5,2"/>
      <text x={sx(4) - 11} y={sy(90) - 7} fill="#E28E97" fontSize="9.5" textAnchor="end" style={{ fontFamily: SANS }}>first edition: 90% here</text>
      <text x={sx(4) + 9} y={sy(cum[3]) + 14} fill={INK} fontSize="10" fontWeight="700" style={{ fontFamily: SANS }}>{cum[3].toFixed(1)}% after four</text>
      <text x={sx(4) + 9} y={sy(raw[3]) + 14} fill={INK} fontSize="10" fontWeight="700" style={{ fontFamily: SANS }}>{raw[3].toFixed(1)}%</text>
      <text x={x1} y={y0 + 27} fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>number of components</text>
    </Chart>
  );
};

// ── the 28 letters ranked by how often each is written ─────────────────────────────────────────────────────────────
export const LetterCensus = () => {
  const tip = useTip();
  const rows = [...LETTERS28].sort((a, b) => b.n - a.n);
  const x0 = 44, x1 = W - 12, y0 = 204, y1 = 58, step = (x1 - x0) / rows.length, bw = step * 0.7;
  const top = 60000, sy = v => y0 - (v / top) * (y0 - y1);
  return (
    <Chart title="The 28 letters, ranked by how often each is written"
           note={`The 14 opening letters: ${num(CORPUS.fourteenAll)} of ${num(CORPUS.letters)} letters, ${CORPUS.fourteenShare}%.`}>
      <Legend items={[{ color: T.gold, label: 'one of the 14 opening letters' }, { color: REST, label: 'the other 14' }]}/>
      {[0, 20000, 40000, 60000].map(v => (
        <g key={v}>
          <line x1={x0} y1={sy(v)} x2={x1} y2={sy(v)} stroke={T.grid} strokeWidth="1"/>
          <text x={x0 - 6} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{num(v)}</text>
        </g>
      ))}
      {rows.map((l, i) => {
        const x = x0 + i * step + (step - bw) / 2;
        return (
          <g key={l.l} {...tip(`${l.l}: written ${num(l.n)} times (${(100 * l.n / CORPUS.letters).toFixed(2)}%) · rank ${i + 1} of 28${l.in ? ' · one of the 14' : ''}`)}>
            <rect x={x0 + i * step} y={y1} width={step} height={y0 - y1 + 24} fill="transparent"/>
            <path d={`M ${x} ${y0} V ${sy(l.n) + 2} Q ${x} ${sy(l.n)} ${x + 2} ${sy(l.n)} H ${x + bw - 2} Q ${x + bw} ${sy(l.n)} ${x + bw} ${sy(l.n) + 2} V ${y0} Z`}
                  fill={l.in ? T.gold : REST}/>
            <text x={x + bw / 2} y={y0 + 16} textAnchor="middle" fontSize="12" fontWeight={l.in ? 700 : 400} fill={l.in ? INK : AXIS}
                  style={{ fontFamily: QURAN }}>{l.l}</text>
            {i < 3 && <text x={x + bw / 2 + (i === 0 ? 0 : 3)} y={sy(l.n) - 5} textAnchor={i === 0 ? 'middle' : 'start'} fontSize="9" fill={INK}
                            style={{ fontFamily: MONO }}>{num(l.n)}</text>}
          </g>
        );
      })}
      <line x1={x0} y1={y0} x2={x1} y2={y0} stroke={T.borderBr} strokeWidth="1"/>
    </Chart>
  );
};

// shared by the two length-effect charts: three groups of surahs
const GROUPS3 = [
  { key: 'short', label: 'short surahs (53)', color: REST, r: 3, test: s => !s.long },
  { key: 'long', label: 'other long surahs (32)', color: T.teal, r: 3.6, test: s => s.long && !s.in },
  { key: 'in', label: 'opens with letters (29)', color: T.gold, r: 4, test: s => s.in },
];

// ── letter entropy against length: the gap is the short surahs ─────────────────────────────────────────────────────
export const EntropyLength = () => {
  const tip = useTip();
  const x0 = 46, x1 = W - 18, y0 = 214, y1 = 52;
  const xa = Math.log10(50), xb = Math.log10(32000), ya = 3.42, yb = 4.26;
  const sx = v => x0 + ((Math.log10(v) - xa) / (xb - xa)) * (x1 - x0), sy = v => y0 - ((v - ya) / (yb - ya)) * (y0 - y1);
  const cut = Math.min(...SURAHS114.filter(s => s.long).map(s => s.n)), e = LENGTH_CHECK.entropy;
  return (
    <Chart title="Letter entropy of each surah, against its length"
           note={`Means, bits per letter: with letters ${e.m29} · other long surahs ${e.m32} · short surahs ${PCA114.entropyShort}.`}>
      <Legend items={[...GROUPS3].reverse()}/>
      {[100, 1000, 10000].map(v => (
        <g key={v}>
          <line x1={sx(v)} y1={y1} x2={sx(v)} y2={y0} stroke={T.grid} strokeWidth="1"/>
          <text x={sx(v)} y={y0 + 13} fill={AXIS} fontSize="9" textAnchor="middle">{num(v)}</text>
        </g>
      ))}
      {[3.6, 3.8, 4.0, 4.2].map(v => (
        <g key={v}>
          <line x1={x0} y1={sy(v)} x2={x1} y2={sy(v)} stroke={T.grid} strokeWidth="1"/>
          <text x={x0 - 6} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{v.toFixed(1)}</text>
        </g>
      ))}
      <line x1={sx(cut)} y1={y1 - 2} x2={sx(cut)} y2={y0} stroke={SOFT} strokeWidth="1.2" strokeDasharray="5,4"/>
      <text x={sx(cut) - 6} y={y0 - 6} fill={SOFT} fontSize="9.5" textAnchor="end" style={{ fontFamily: SANS }}>shorter than Surah 68</text>
      <text x={sx(cut) + 6} y={y0 - 6} fill={SOFT} fontSize="9.5" style={{ fontFamily: SANS }}>long: {num(cut)} letters or more</text>
      {GROUPS3.map(g => SURAHS114.filter(g.test).map(s => (
        <circle key={s.s} cx={sx(s.n)} cy={sy(s.h)} r={g.r} fill={g.color} stroke={T.card} strokeWidth=".8"
                {...tip(`Surah ${s.s}: ${s.h} bits per letter · ${num(s.n)} letters`)}/>
      )))}
      <text x={x1} y={y0 + 27} fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>letters in the surah (log scale)</text>
      <text x="12" y={(y0 + y1) / 2} fill={AXIS} fontSize="9" textAnchor="middle" transform={`rotate(-90,12,${(y0 + y1) / 2})`}
            style={{ fontFamily: SANS }}>bits per letter</text>
    </Chart>
  );
};

// ── the 114 surahs on the first two components: long surahs sit together, short ones scatter ───────────────────────
export const PcaLength = () => {
  const tip = useTip();
  const x0 = 40, x1 = W - 16, y0 = 218, y1 = 50;
  const xs = SURAHS114.map(s => s.x), ys = SURAHS114.map(s => s.y);
  const xa = Math.min(...xs) - 0.5, xb = Math.max(...xs) + 0.5, ya = Math.min(...ys) - 0.5, yb = Math.max(...ys) + 0.5;
  const sx = v => x0 + ((v - xa) / (xb - xa)) * (x1 - x0), sy = v => y0 - ((v - ya) / (yb - ya)) * (y0 - y1);
  const c = PCA114.centres, d = LENGTH_CHECK.centroid;
  const cross = (pt, color) => (
    <g stroke={T.bg} strokeWidth="4.5" strokeLinecap="round">
      <path d={`M ${sx(pt[0]) - 6} ${sy(pt[1])} H ${sx(pt[0]) + 6} M ${sx(pt[0])} ${sy(pt[1]) - 6} V ${sy(pt[1]) + 6}`}/>
      <path d={`M ${sx(pt[0]) - 6} ${sy(pt[1])} H ${sx(pt[0]) + 6} M ${sx(pt[0])} ${sy(pt[1]) - 6} V ${sy(pt[1]) + 6}`} stroke={color} strokeWidth="2"/>
    </g>
  );
  return (
    <Chart title="The 114 surahs by letter mix, first two components"
           note={`Crosses: group centres. ${d.all[0].toFixed(2)} apart over all 114; letter-surahs and other long surahs ${PCA114.longGap[0].toFixed(2)} apart.`}>
      <Legend items={[...GROUPS3].reverse()}/>
      {niceTicks(xa, xb, 5).map(v => (
        <g key={v}>
          <line x1={sx(v)} y1={y1} x2={sx(v)} y2={y0} stroke={T.grid} strokeWidth={v === 0 ? 1.6 : 1}/>
          <text x={sx(v)} y={y0 + 13} fill={AXIS} fontSize="9" textAnchor="middle">{v}</text>
        </g>
      ))}
      {niceTicks(ya, yb, 4).map(v => (
        <g key={v}>
          <line x1={x0} y1={sy(v)} x2={x1} y2={sy(v)} stroke={T.grid} strokeWidth={v === 0 ? 1.6 : 1}/>
          <text x={x0 - 6} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{v}</text>
        </g>
      ))}
      {GROUPS3.map(g => SURAHS114.filter(g.test).map(s => (
        <circle key={s.s} cx={sx(s.x)} cy={sy(s.y)} r={g.r} fill={g.color} stroke={T.card} strokeWidth=".8"
                {...tip(`Surah ${s.s}: ${num(s.n)} letters · component 1 ${s.x}, component 2 ${s.y}`)}/>
      )))}
      {cross(c.short, REST)}{cross(c.longOthers, T.teal)}{cross(c.letters, T.gold)}
      <text x={x1} y={y0 + 27} fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>
        component 1 ({PCA114.share[0]}% of the variance)
      </text>
      <text x="12" y={(y0 + y1) / 2} fill={AXIS} fontSize="9" textAnchor="middle" transform={`rotate(-90,12,${(y0 + y1) / 2})`}
            style={{ fontFamily: SANS }}>component 2 ({PCA114.share[1]}%)</text>
    </Chart>
  );
};

// ── isolation of each letter-surah against its length ───────────────────────────────────────────────────────────────
export const IsolationScatter = () => {
  const tip = useTip();
  const x0 = 46, x1 = W - 20, y0 = 222, y1 = 44;
  const lx = MAHAL.map(m => Math.log10(m.letters)), ds = MAHAL.map(m => m.d);
  const xa = Math.min(...lx) - 0.06, xb = Math.max(...lx) + 0.06, ya = Math.min(...ds) - 0.25, yb = Math.max(...ds) + 0.35;
  const sx = v => x0 + ((v - xa) / (xb - xa)) * (x1 - x0), sy = v => y0 - ((v - ya) / (yb - ya)) * (y0 - y1);
  const n = lx.length, mx = lx.reduce((a, b) => a + b) / n, my = ds.reduce((a, b) => a + b) / n;
  const slope = lx.reduce((a, v, i) => a + (v - mx) * (ds[i] - my), 0) / lx.reduce((a, v) => a + (v - mx) ** 2, 0);
  const fit = v => my + slope * (v - mx);
  const names = { 50: 'S.50 ق', 38: 'S.38 ص', 68: 'S.68 ن', 19: 'S.19' };
  return (
    <Chart title="How far each letter-surah's letter mix sits from the rest" note="Dashed line: the trend with length. Short surahs sit further out.">
      {[1000, 2000, 5000, 10000, 20000, 50000].filter(v => Math.log10(v) > xa && Math.log10(v) < xb).map(v => (
        <g key={v}>
          <line x1={sx(Math.log10(v))} y1={y1} x2={sx(Math.log10(v))} y2={y0} stroke={T.grid} strokeWidth="1"/>
          <text x={sx(Math.log10(v))} y={y0 + 13} fill={AXIS} fontSize="9" textAnchor="middle">{num(v)}</text>
        </g>
      ))}
      {niceTicks(ya, yb, 4).map(v => (
        <g key={v}>
          <line x1={x0} y1={sy(v)} x2={x1} y2={sy(v)} stroke={T.grid} strokeWidth="1"/>
          <text x={x0 - 6} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{v}</text>
        </g>
      ))}
      <text x={x1} y={y0 + 27} fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>letters in the surah (log scale)</text>
      <text x="12" y={(y0 + y1) / 2} fill={AXIS} fontSize="9" textAnchor="middle" transform={`rotate(-90,12,${(y0 + y1) / 2})`}
            style={{ fontFamily: SANS }}>distance from the centre</text>
      <line x1={sx(xa)} y1={sy(fit(xa))} x2={sx(xb)} y2={sy(fit(xb))} stroke={SOFT} strokeWidth="1.2" strokeDasharray="5,4"/>
      {MAHAL.map((m, i) => {
        const one = [38, 50, 68].includes(m.s), s19 = m.s === 19;
        return (
          <circle key={m.s} cx={sx(lx[i])} cy={sy(m.d)} r={one ? 5.5 : 4} fill={one ? T.gold : s19 ? 'none' : REST}
                  stroke={one ? T.bg : s19 ? T.red : 'none'} strokeWidth={s19 ? 1.8 : 0.7}
                  {...tip(`Surah ${m.s}: distance ${m.d} (${m.z > 0 ? '+' : ''}${m.z}), ${num(m.letters)} letters`)}/>
        );
      })}
      {MAHAL.filter(m => names[m.s]).map(m => (
        <text key={m.s} x={sx(Math.log10(m.letters)) + 9} y={sy(m.d) + 3.5} fill={INK} fontSize="10" fontWeight="700"
              style={{ fontFamily: SANS }}>{names[m.s]}</text>
      ))}
    </Chart>
  );
};

// ── the 114 surahs in the order of the Book ─────────────────────────────────────────────────────────────────────────
const SurahStrip = ({ title, note, cls, legend, brackets = [] }) => {
  const tip = useTip();
  const x0 = 16, bw = (W - 32) / 114, base = 158;
  return (
    <Chart title={title} note={note} h={brackets.length ? H : 204}>
      <Legend items={legend}/>
      {Array.from({ length: 114 }, (_, i) => {
        const s = i + 1, c = cls(s);
        return (
          <g key={s} {...tip(c.tip)}>
            <rect x={x0 + i * bw + 0.5} y={base - c.h} width={bw - 1} height={c.h} rx="1" fill={c.col} opacity={c.o || 1}/>
            {c.glyph && <text x={x0 + (i + 0.5) * bw} y={base - c.h - 4} fill={c.col === T.red ? "#E28E97" : c.col} fontSize="8" textAnchor="middle">{c.glyph}</text>}
          </g>
        );
      })}
      <line x1={x0} y1={base + 0.5} x2={W - 16} y2={base + 0.5} stroke={T.borderBr} strokeWidth="1"/>
      {[1, 20, 40, 60, 80, 100, 114].map(s => (
        <text key={s} x={x0 + (s - 0.5) * bw} y={base + 13} fill={AXIS} fontSize="8.5" textAnchor="middle">{s}</text>
      ))}
      {brackets.map((b, i) => {
        const xa = x0 + (b.from - 1) * bw, xb = x0 + b.to * bw;
        return (
          <g key={b.label}>
            <path d={`M${xa},${base + 20} v5 H${xb} v-5`} fill="none" stroke={b.col} strokeWidth="1.4"/>
            <text x={(xa + xb) / 2} y={base + 39 + (i % 2) * 13} fill={SOFT} fontSize="9.5" textAnchor="middle"
                  style={{ fontFamily: SANS }}>{b.label}</text>
          </g>
        );
      })}
    </Chart>
  );
};

export const RunsStrip = () => (
  <SurahStrip title="Where the 29 letter-surahs sit in the Book"
              note="Surah numbers along the bottom. Brackets: runs of six or more in a row."
              legend={[{ color: T.gold, label: 'opens with letters' }, { color: T.blue, label: 'the seven حم' }, { color: REST, label: 'no letters' }]}
              cls={s => MUQ.has(s)
                ? { h: 78, col: HAMIN.has(s) ? T.blue : T.gold, tip: `Surah ${s}: opens with ${OPENINGS.find(o => o.s === s).opener}` }
                : { h: 14, col: REST, o: 0.7, tip: `Surah ${s}` }}
              brackets={RUNS.blocks.filter(b => b[2] >= 6).map(b => ({
                from: b[0], to: b[1], col: b[0] === 40 ? T.blue : T.gold,
                label: `${b[0]} to ${b[1]}: ${b[2]} in a row`,
              }))}/>
);

export const PatternStrip = () => {
  const open = new Set(OPENINGS.filter(o => o.wide).map(o => o.s)), others = new Set(OTHERS_OPEN_ON_BOOK);
  return (
    <SurahStrip title="Which surahs open on the revelation"
                note="A revelation word among the first two words (after the letters, where there are letters)."
                legend={[{ color: T.gold, label: `letters, opens on it (${open.size})` }, { color: T.red, label: `letters, does not (${29 - open.size})` },
                  { color: T.teal, label: `no letters, opens on it (${others.size})` }]}
                cls={s => MUQ.has(s)
                  ? (open.has(s) ? { h: 78, col: T.gold, tip: `Surah ${s}: letters, opens on the revelation` }
                    : { h: 78, col: T.red, glyph: '✕', tip: `Surah ${s}: letters, does not open on the revelation` })
                  : others.has(s) ? { h: 48, col: T.teal, tip: `Surah ${s}: no letters, opens on the revelation` }
                    : { h: 12, col: REST, o: 0.7, tip: `Surah ${s}` }}/>
  );
};

// ── letters per verse in Surahs 50 and 68 ───────────────────────────────────────────────────────────────────────────
export const PerVerseBars = () => {
  const tip = useTip();
  const base = 214, top = 62, sy = v => base - (v / 10) * (base - top);
  const panels = [
    { x: 30, data: PER_VERSE.qaf50, name: 'Qaf in each verse of Surah 50', claim: 7.73, letter: 'Qaf' },
    { x: 262, data: PER_VERSE.nun68, name: 'Nun in each verse of Surah 68', claim: 9.88, letter: 'Nun' },
  ];
  return (
    <Chart title="Counted verse by verse" note="Dashed line: the per-verse rate the first edition gave for part of the surah.">
      {panels.map(p => {
        const bw = 200 / p.data.length;
        return (
          <g key={p.name}>
            <text x={p.x} y="44" fill={SOFT} fontSize="10" style={{ fontFamily: SANS }}>{p.name}</text>
            {[0, 5, 10].map(v => (
              <g key={v}>
                <line x1={p.x} y1={sy(v)} x2={p.x + 200} y2={sy(v)} stroke={v ? T.grid : T.borderBr} strokeWidth="1"/>
                <text x={p.x - 5} y={sy(v) + 3} fill={AXIS} fontSize="9" textAnchor="end">{v}</text>
              </g>
            ))}
            {p.data.map((v, i) => (
              <rect key={i} x={p.x + i * bw + 0.5} y={sy(v)} width={bw - 1} height={base - sy(v)} rx="1" fill={T.teal}
                    {...tip(`Verse ${i + 1}: ${v} ${p.letter}`)}/>
            ))}
            <line x1={p.x} y1={sy(p.claim)} x2={p.x + 200} y2={sy(p.claim)} stroke={T.red} strokeWidth="1.5" strokeDasharray="5,4"/>
            <text x={p.x + 200} y={sy(p.claim) - 5} fill="#E28E97" fontSize="9.5" textAnchor="end" style={{ fontFamily: SANS }}>
              first edition: {p.claim} per verse
            </text>
            <text x={p.x + 100} y={base + 14} fill={AXIS} fontSize="9" textAnchor="middle" style={{ fontFamily: SANS }}>
              verses 1 to {p.data.length} · most in one verse: {Math.max(...p.data)}
            </text>
          </g>
        );
      })}
    </Chart>
  );
};

// ── "that" and "this" with the names of the Book ────────────────────────────────────────────────────────────────────
export const ThisThatViz = () => {
  const tip = useTip();
  const col = w => (w === 'book' ? T.gold : w === 'recitation' ? T.teal : REST);
  const what = { book: 'the Book', recitation: 'the Recitation', deeds: 'a record of deeds' };
  const row = (items, y, gap) => items.map((t, i) => {
    const x = 116 + i * gap;
    return (
      <g key={t.ref} {...tip(`${t.ref}: ${what[t.what]}${t.after ? ', right after the letters' : ''}`)}>
        <circle cx={x} cy={y} r="6" fill={col(t.what)} stroke={t.after ? INK : 'none'} strokeWidth="1.8"/>
        <text x={x + 2} y={y + 13} fill={AXIS} fontSize="7.5" textAnchor="end" transform={`rotate(-58,${x + 2},${y + 13})`}
              style={{ fontFamily: MONO }}>{t.ref}</text>
      </g>
    );
  });
  const far = THIS_THAT.filter(t => t.far), near = THIS_THAT.filter(t => !t.far);
  return (
    <Chart title="Pointing at the Book: every use in the text" note="Ringed: the statement right after the letters. Numbers: surah and verse.">
      <Legend items={[{ color: T.gold, label: 'the Book' }, { color: T.teal, label: 'the Recitation' }, { color: REST, label: 'a record of deeds' }]}/>
      <text x="96" y="86" fill={T.goldLt} fontSize="21" fontWeight="700" textAnchor="end" style={{ fontFamily: QURAN }}>ذلك · تلك</text>
      <text x="96" y="101" fill={SOFT} fontSize="10" textAnchor="end" style={{ fontFamily: SANS }}>that: {far.length} uses</text>
      {row(far, 84, 26)}
      <text x={116 + far.length * 26} y="88" fill={INK} fontSize="10.5" fontWeight="700" style={{ fontFamily: SANS }}>
        all {far.filter(t => t.after).length} follow the letters
      </text>
      <text x="96" y="176" fill={T.goldLt} fontSize="21" fontWeight="700" textAnchor="end" style={{ fontFamily: QURAN }}>هذا</text>
      <text x="96" y="191" fill={SOFT} fontSize="10" textAnchor="end" style={{ fontFamily: SANS }}>this: {near.length} uses</text>
      {row(near, 174, 17)}
      <text x={W - 16} y="154" fill={INK} fontSize="10.5" fontWeight="700" textAnchor="end" style={{ fontFamily: SANS }}>
        {near.filter(t => t.after).length} follow the letters
      </text>
    </Chart>
  );
};

// ── the 17 written shapes, read right to left ───────────────────────────────────────────────────────────────────────
export const ShapeGroups = () => {
  const tip = useTip();
  const cw = (W - 28) / SHAPES.length;
  return (
    <Chart title="The 17 written shapes, commonest letter on top" note="Gold: one of the 14. Unused shapes: ب ت ث, د ذ and و. In the ف ق shape the 14 take the second letter.">
      {SHAPES.map((g, i) => {
        const ls = [...g.letters].sort((a, b) => b.n - a.n), x = W - 14 - (i + 0.5) * cw, used = ls.some(l => l.in);
        return (
          <g key={i}>
            <rect x={x - cw / 2 + 1.5} y="34" width={cw - 3} height="186" rx="5" fill={used ? 'rgba(208, 180, 109,0.06)' : 'rgba(90,122,150,0.07)'}
                  stroke={T.border} strokeWidth=".8"/>
            {ls.map((l, j) => (
              <g key={l.l} {...tip(`${l.l}: written ${num(l.n)} times`)}>
                {l.in && <circle cx={x} cy={62 + j * 56} r="12" fill={T.gold}/>}
                <text x={x} y={67 + j * 56} textAnchor="middle" fontSize="17.5" fontWeight="700" fill={l.in ? T.bg : AXIS}
                      style={{ fontFamily: QURAN }}>{l.l}</text>
              </g>
            ))}
          </g>
        );
      })}
    </Chart>
  );
};

// ── place of each letter-surah in the traditional order of revelation ───────────────────────────────────────────────
export const TimeViz = () => {
  const tip = useTip();
  const x0 = 132, x1 = W - 20, sx = o => x0 + ((o - 1) / 113) * (x1 - x0);
  const single = new Set([38, 50, 68]), once = new Set([7, 13, 19, 20, 27, 36]);
  const lanes = [
    { y: 82, name: 'One letter', sub: 'ص ق ن', col: T.gold, test: s => single.has(s) },
    { y: 130, name: 'Other openers used once', sub: '6 surahs', col: T.teal, test: s => once.has(s) },
    { y: 178, name: 'Openers shared by several', sub: '20 surahs', col: T.blue, test: s => !single.has(s) && !once.has(s) },
  ];
  return (
    <Chart title="When each letter-surah came, by the traditional list" note="Place 1 is the earliest, 114 the latest. Shaded: places 38 to 66, with 20 of the 29. The short early surahs carry none.">
      <rect x={sx(38)} y="56" width={sx(66) - sx(38)} height="146" fill={T.teal} opacity=".08"/>
      {lanes.map(l => (
        <g key={l.name}>
          <text x={x0 - 12} y={l.y + 1} fill={INK} fontSize="10" fontWeight="700" textAnchor="end" style={{ fontFamily: SANS }}>{l.name}</text>
          <text x={x0 - 12} y={l.y + 14} fill={SOFT} fontSize="10.5" textAnchor="end" style={{ fontFamily: SANS }}>{l.sub}</text>
          <line x1={x0} y1={l.y + 14} x2={x1} y2={l.y + 14} stroke={T.grid} strokeWidth="1"/>
          {OPENINGS.filter(o => l.test(o.s)).map(o => (
            <g key={o.s} {...tip(`Surah ${o.s} (${o.opener}): place ${o.order}`)}>
              <rect x={sx(o.order) - 1.6} y={l.y - 12} width="3.2" height="26" rx="1.2" fill={l.col}/>
              {single.has(o.s) && <text x={sx(o.order)} y={l.y - 17} fill={T.goldLt} fontSize="16" fontWeight="700" textAnchor="middle"
                                        style={{ fontFamily: QURAN }}>{o.opener}</text>}
            </g>
          ))}
        </g>
      ))}
      <line x1={x0} y1="206" x2={x1} y2="206" stroke={T.borderBr} strokeWidth="1"/>
      {[1, 20, 40, 60, 80, 100, 114].map(v => (
        <text key={v} x={sx(v)} y="219" fill={AXIS} fontSize="9" textAnchor="middle">{v}</text>
      ))}
      <text x={x1} y="233" fill={AXIS} fontSize="9" textAnchor="end" style={{ fontFamily: SANS }}>place in the traditional order of revelation</text>
    </Chart>
  );
};

// ── the 14 opener totals and the number 19 ──────────────────────────────────────────────────────────────────────────
export const NineteenTiles = () => {
  const tip = useTip();
  const tw = (W - 28 - 36) / 7, th = 84;
  return (
    <Chart title="Opener totals, Uthmani spelling, basmala counted" note="Gold: a multiple of 19. Without the basmala only ق and المر fit.">
      {NINETEEN.rows.map((r, i) => {
        const x = 14 + (i % 7) * (tw + 6), y = 34 + Math.floor(i / 7) * (th + 8), ok = r.rem === 0;
        return (
          <g key={r.o} {...tip(ok ? `${r.o}: ${num(r.n)} = 19 × ${r.n / 19}` : `${r.o}: ${num(r.n)}, remainder ${r.rem}`)}>
            <rect x={x} y={y} width={tw} height={th} rx="6" fill={ok ? 'rgba(208, 180, 109,0.12)' : 'rgba(21,32,56,0.7)'}
                  stroke={ok ? T.gold : T.border} strokeWidth={ok ? 1.6 : 1}/>
            <text x={x + tw / 2} y={y + 27} textAnchor="middle" fontSize="20" fontWeight="700" fill={ok ? T.goldLt : SOFT}
                  style={{ fontFamily: QURAN }}>{r.o}</text>
            <text x={x + tw / 2} y={y + 49} textAnchor="middle" fontSize="12" fontWeight="700" fill={INK} style={{ fontFamily: MONO }}>{num(r.n)}</text>
            <text x={x + tw / 2} y={y + 67} textAnchor="middle" fontSize="8.5" fill={ok ? T.goldLt : AXIS} style={{ fontFamily: MONO }}>
              {ok ? `✓ 19 × ${r.n / 19}` : `rem ${r.rem}`}
            </text>
          </g>
        );
      })}
    </Chart>
  );
};

// ── HTML pieces: ledgers, bars and lists ────────────────────────────────────────────────────────────────────────────
export const Recount = ({ rows, foot }) => (
  <div className="w-full text-left" style={{ fontFamily: SANS }}>
    <div className="grid grid-cols-[1.3fr_1fr_1fr] gap-x-3 text-[11.5px] pb-1.5 border-b" style={{ color: AXIS, borderColor: T.borderBr }}>
      <span/><span>First edition</span><span>Counted from the text</span>
    </div>
    {rows.map(r => (
      <div key={r.k} className="grid grid-cols-[1.3fr_1fr_1fr] gap-x-3 py-2 border-b items-baseline" style={{ borderColor: `${T.border}99` }}>
        <span className="text-[14px] leading-snug" style={{ color: SOFT }}>{iso(r.k)}</span>
        <span className={`text-[14px] leading-snug ${r.ok ? '' : 'line-through decoration-[#D9717C]'}`}
              style={{ color: r.ok ? SOFT : '#E28E97', fontFamily: MONO }}>{r.was}</span>
        <span className="text-[13px] leading-snug font-semibold" style={{ color: INK, fontFamily: MONO }}>{iso(r.now)}</span>
      </div>
    ))}
    {foot && <div className="text-[13px] leading-snug mt-2.5" style={{ color: SOFT }}>{iso(foot)}</div>}
  </div>
);

export const CountBars = ({ rows, legend, foot }) => (
  <div className="w-full flex flex-col gap-3 text-left" style={{ fontFamily: SANS }}>
    {legend && (
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-[12.5px]" style={{ color: SOFT }}>
        {legend.map(l => (
          <span key={l.label} className="flex items-center gap-1.5">
            <i style={{ width: 10, height: 10, borderRadius: 2, background: l.color, display: 'inline-block' }}/>{l.label}
          </span>
        ))}
      </div>
    )}
    {rows.map(r => (
      <div key={r.label}>
        <div className="text-[14px] leading-snug" style={{ color: INK }}>{iso(r.label)}</div>
        {r.bars.map((b, i) => (
          <div key={i} className="flex items-center gap-2.5 mt-1">
            <div className="flex-1 h-[9px] rounded-sm overflow-hidden" style={{ background: '#101C33', border: `1px solid ${T.border}` }}>
              <div style={{ width: `${(100 * b.k) / b.n}%`, height: '100%', background: b.color, borderRadius: 2 }}/>
            </div>
            <span className="text-[13px] tabular-nums w-[84px] text-right shrink-0 whitespace-nowrap" style={{ color: SOFT, fontFamily: MONO }}>{b.k} of {b.n}</span>
          </div>
        ))}
      </div>
    ))}
    {foot && <div className="text-[13px] leading-snug" style={{ color: SOFT }}>{iso(foot)}</div>}
  </div>
);

// ── one row to a surah: a dot on a shared scale, the counted mean and the first edition's figure as lines ────────────
const TRACK = { background: '#101C33', border: `1px solid ${T.border}` };
const DASH = (color, on = 4, off = 3) => `repeating-linear-gradient(to bottom, ${color} 0 ${on}px, transparent ${on}px ${on + off}px)`;
const SIDE_L = 44, SIDE_R = 54;

export const ValueRows = ({ rows, min, max, ticks, digits = 2, dot, meanOf, claim, foot }) => {
  const at = v => `${(100 * (v - min)) / (max - min)}%`;
  const mean = stats(rows.map(r => r.v)).mean;
  const lines = [
    { v: mean, color: AXIS, label: `${meanOf}: ${mean.toFixed(digits)}` },
    { v: claim.v, color: T.red, label: claim.label },
  ];
  return (
    <div className="w-full text-left" style={{ fontFamily: SANS }}>
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-[12.5px] mb-3.5" style={{ color: SOFT }}>
        <span className="flex items-center gap-1.5">
          <i style={{ width: 10, height: 10, borderRadius: '50%', background: T.gold, display: 'inline-block' }}/>{dot}
        </span>
        {lines.map(l => (
          <span key={l.label} className="flex items-center gap-1.5">
            <i style={{ width: 2, height: 13, background: DASH(l.color, 3, 2), display: 'inline-block' }}/>{l.label}
          </span>
        ))}
      </div>
      <div className="relative">
        {rows.map(r => (
          <div key={r.label} className="flex items-center h-[26px]">
            <span className="shrink-0 text-[13px]" style={{ width: SIDE_L, color: SOFT, fontFamily: MONO }}>{r.label}</span>
            <div className="relative flex-1 h-[9px] rounded-sm" style={TRACK} aria-hidden="true">
              <i className="absolute rounded-full" style={{ left: at(r.v), top: '50%', width: 11, height: 11, zIndex: 2,
                transform: 'translate(-50%,-50%)', background: T.gold, boxShadow: `0 0 0 2px ${T.card}` }}/>
            </div>
            <span className="shrink-0 text-[13px] tabular-nums text-right" style={{ width: SIDE_R, color: INK, fontFamily: MONO }}>
              {r.v.toFixed(digits)}
            </span>
          </div>
        ))}
        <div className="absolute pointer-events-none" style={{ top: 0, bottom: 0, left: SIDE_L, right: SIDE_R, zIndex: 1 }} aria-hidden="true">
          {lines.map(l => (
            <i key={l.label} className="absolute" style={{ left: at(l.v), top: -3, bottom: -3, width: 2, marginLeft: -1, background: DASH(l.color) }}/>
          ))}
        </div>
      </div>
      <div className="relative h-[18px] mt-1.5" style={{ marginLeft: SIDE_L, marginRight: SIDE_R }} aria-hidden="true">
        {ticks.map(v => (
          <span key={v} className="absolute text-[11.5px] tabular-nums" style={{ left: at(v), transform: 'translateX(-50%)', color: AXIS, fontFamily: MONO }}>{v}</span>
        ))}
      </div>
      {foot && <div className="text-[13px] leading-snug mt-2" style={{ color: SOFT }}>{iso(foot)}</div>}
    </div>
  );
};

// ── one row to a measure: the real letters as a dot, the stand-in sets as a band, on one shared scale ────────────────
const BAND_L = 72, BAND_R = 62;
export const BandRows = ({ groups, min, max, ticks, dot, band, line, foot }) => {
  const at = v => `${(100 * (Math.min(max, Math.max(min, v)) - min)) / (max - min)}%`;
  const tip = useTip();
  return (
    <div className="w-full text-left" style={{ fontFamily: SANS }}>
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-[12.5px] mb-3" style={{ color: SOFT }}>
        <span className="flex items-center gap-1.5">
          <i style={{ width: 10, height: 10, borderRadius: '50%', background: T.gold, display: 'inline-block' }}/>{dot}
        </span>
        <span className="flex items-center gap-1.5">
          <i style={{ width: 18, height: 9, borderRadius: 2, background: 'rgba(143,169,196,0.34)', display: 'inline-block' }}/>{band}
        </span>
        <span className="flex items-center gap-1.5">
          <i style={{ width: 2, height: 13, background: DASH(AXIS, 3, 2), display: 'inline-block' }}/>{line}
        </span>
      </div>
      {groups.map(g => (
        <div key={g.title} className="mb-3">
          <div className="text-[14px] leading-snug mb-1" style={{ color: INK }}>{g.title}</div>
          <div className="relative">
            {g.rows.map(r => (
              <div key={r.label} className="flex items-center h-[26px]"
                   {...tip(`${r.label}: the opening letters ${r.text}; stand-in sets ${r.rest}`)}>
                <span className="shrink-0 text-[12.5px] leading-tight" style={{ width: BAND_L, color: SOFT, fontFamily: MONO }}>{r.label}</span>
                <div className="relative flex-1 h-[9px] rounded-sm" style={TRACK} aria-hidden="true">
                  <i className="absolute" style={{ left: at(r.lo), width: `calc(${at(r.hi)} - ${at(r.lo)})`, top: 0, bottom: 0,
                    background: 'rgba(143,169,196,0.34)', borderRadius: 2 }}/>
                  <i className="absolute rounded-full" style={{ left: at(r.v), top: '50%', width: 11, height: 11, zIndex: 2,
                    transform: 'translate(-50%,-50%)', background: T.gold, boxShadow: `0 0 0 2px ${T.card}` }}/>
                </div>
                <span className="shrink-0 text-[12.5px] tabular-nums text-right" style={{ width: BAND_R, color: INK, fontFamily: MONO }}>{r.text}</span>
              </div>
            ))}
            <div className="absolute pointer-events-none" style={{ top: 0, bottom: 0, left: BAND_L, right: BAND_R, zIndex: 1 }} aria-hidden="true">
              <i className="absolute" style={{ left: at(1), top: -3, bottom: -3, width: 2, marginLeft: -1, background: DASH(AXIS) }}/>
            </div>
          </div>
        </div>
      ))}
      <div className="relative h-[18px]" style={{ marginLeft: BAND_L, marginRight: BAND_R }} aria-hidden="true">
        {ticks.map(v => (
          <span key={v} className={`absolute text-[11.5px] tabular-nums ${Math.abs(v - 1) < 0.15 && v !== 1 ? 'hidden min-[480px]:inline' : ''}`}
                style={{ left: at(v), transform: 'translateX(-50%)', color: AXIS, fontFamily: MONO }}>{v === 1 ? 'average' : `${v}×`}</span>
        ))}
      </div>
      {foot && <div className="text-[13px] leading-snug mt-2" style={{ color: SOFT }}>{iso(foot)}</div>}
    </div>
  );
};
const CLS = {
  pointing: { label: 'pointing word', glyph: '☞', color: T.gold },
  noun: { label: 'bare noun', glyph: '◆', color: T.teal },
  oath: { label: 'oath', glyph: '✦', color: T.purple },
  other: { label: 'a sentence that stands alone', glyph: '○', color: AXIS },
};
const HIT = { background: 'rgba(208, 180, 109,0.2)', color: T.goldLt, borderRadius: 3, padding: '0 3px' };
const HIT_WIDE = { color: T.goldLt, borderRadius: 3, padding: '0 3px', boxShadow: `inset 0 0 0 1px ${T.gold}` };   // wide list only

const OpeningRow = ({ o, tail }) => (
  <div className="flex items-baseline gap-2.5 py-1.5 border-b" style={{ borderColor: `${T.border}99` }}>
    <span className="w-9 text-[12.5px] tabular-nums shrink-0" style={{ color: AXIS, fontFamily: MONO }}>S.{o.s}</span>
    <span title={CLS[o.cls].label} className="w-4 shrink-0 text-[13.5px]" style={{ color: CLS[o.cls].color }}>{CLS[o.cls].glyph}</span>
    {tail && <span className="text-[13px] shrink-0" style={{ color: SOFT, fontFamily: SANS }}>{tail}</span>}
    <span dir="rtl" className="flex-1 text-right text-[19px] leading-snug" style={{ fontFamily: QURAN, color: SOFT }}>
      <b style={{ color: T.gold }}>{o.opener}</b>{' '}
      {o.words.split(' ').map((w, i) => <span key={i}><span style={o.wide && i === o.pos - 1 ? (o.narrow ? HIT : HIT_WIDE) : undefined}>{w}</span>{' '}</span>)}
    </span>
  </div>
);

export const OpeningsTable = () => (
  <div className="w-full" style={{ fontFamily: SANS }}>
    <div className="flex flex-wrap gap-x-5 gap-y-1 mb-3 text-[13px]" style={{ color: SOFT }}>
      <span style={{ color: INK }}>First word after the letters:</span>
      {Object.values(CLS).map(c => (
        <span key={c.label} className="flex items-center gap-1.5"><span style={{ color: c.color }}>{c.glyph}</span>{c.label}</span>
      ))}
      <span className="flex items-center gap-1.5"><span style={HIT}>كلمة</span>revelation word among the first two, narrow list</span>
      <span className="flex items-center gap-1.5"><span style={HIT_WIDE}>كلمة</span>wide list only</span>
    </div>
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-x-8">
      {OPENINGS.map(o => <OpeningRow key={o.s} o={o}/>)}
    </div>
  </div>
);

export const ExceptionsList = () => (
  <div className="w-full" style={{ fontFamily: SANS }}>
    {OPENINGS.filter(o => !o.wide).map(o => <OpeningRow key={o.s} o={o} tail={`first revelation word: word ${o.pos}`}/>)}
    <div className="text-[13px] leading-snug mt-3" style={{ color: SOFT }}>
      The first four words after the letters. All three open with الم, and all three begin a sentence that stands alone.
    </div>
  </div>
);

const PHRASE_AR = {
  'signs of the Book / Recitation': 'آيات الكتاب · آيات القرآن',
  'sending-down of the Book': 'تنزيل الكتاب',
  'the wise Book / Recitation': 'الكتاب الحكيم · القرآن الحكيم',
  'the clear Book / a clear recitation': 'الكتاب المبين · قرآن مبين',
  'an Arabic recitation': 'قرآنا عربيا',
};

export const PhraseRows = () => (
  <div className="w-full flex flex-col gap-4 text-left" style={{ fontFamily: SANS }}>
    {Object.entries(PHRASES).map(([k, hits], i) => (
      <div key={k}>
        {i === 3 && (
          <div className="text-[13px] pt-3 mb-3 border-t" style={{ color: SOFT, borderColor: T.border }}>
            Two more wordings were checked. They are not kept for that place:
          </div>
        )}
        <div className="flex items-baseline justify-between gap-3">
          <span className="text-[14px]" style={{ color: SOFT }}>{k}</span>
          <span dir="rtl" className="text-[20px] leading-none" style={{ fontFamily: QURAN, color: T.goldLt }}>{PHRASE_AR[k]}</span>
        </div>
        <div className="flex flex-wrap items-center gap-1.5 mt-1.5">
          {hits.map(h => (
            <span key={h.ref} className="text-[11.5px] px-1.5 py-0.5 rounded tabular-nums"
                  style={{ fontFamily: MONO, color: h.after ? T.bg : SOFT, background: h.after ? T.gold : 'transparent',
                    border: `1px solid ${h.after ? T.gold : T.borderBr}` }}>{h.ref}</span>
          ))}
          <span className="text-[13px] ml-1" style={{ color: INK }}>{hits.filter(h => h.after).length} of {hits.length} after the letters</span>
        </div>
      </div>
    ))}
    <div className="text-[13px] leading-snug" style={{ color: SOFT }}>
      Filled: the statement right after the letters. Outlined: anywhere else in the text.
    </div>
  </div>
);

// A chance figure on a log scale: 1 at the left (chance does as well every time), 1 in 100,000 at the right.
const P_END = 1e-5;
const pAt = p => (100 * Math.log10(p)) / Math.log10(P_END);
const pText = p => String(p);
const pOf = m => (m.n ? Math.max(m.n[0], 1) / m.n[1] : m.v);   // "0 of 20,000" is drawn at 1 in 20,000, with a mark for "or rarer"
const MARK = '#DCE7F3';

const PStrip = ({ marks, strict, tip }) => (
  <div className="relative h-[14px] rounded-sm my-1.5" style={TRACK} aria-hidden="true">
    <i className="absolute inset-y-0 left-0 rounded-l-sm" style={{ width: `${pAt(0.05)}%`, background: 'rgba(143,169,196,0.17)' }}/>
    {[0.1, 0.01, 0.001, 0.0001].map(v => (
      <i key={v} className="absolute inset-y-0" style={{ left: `${pAt(v)}%`, width: 1, background: `${T.border}` }}/>
    ))}
    <i className="absolute" style={{ left: `${pAt(0.05)}%`, top: -3, bottom: -3, width: 1.5, marginLeft: -0.75, background: AXIS }}/>
    {strict && <i className="absolute" style={{ left: `${pAt(strict)}%`, top: -3, bottom: -3, width: 2, marginLeft: -1, background: DASH(T.gold, 3, 2) }}/>}
    {marks.map((m, i) => {
      const x = pAt(pOf(m)), x0 = m.was ? pAt(m.was) : null;
      const said = m.n ? `${m.k}: ${m.n[0].toLocaleString('en-US')} of ${m.n[1].toLocaleString('en-US')}`
        : m.was ? `${m.k}: p = ${pText(m.was)} alone, ${pText(m.v)} after correction` : `${m.k}: p = ${pText(m.v)}`;
      return (
        <span key={i} data-p={m.n ? m.n.join('/') : m.v} data-was={m.was} {...tip(said)}>
          {m.was && <i className="absolute" style={{ left: `${Math.min(x, x0)}%`, width: `${Math.abs(x - x0)}%`, top: '50%', height: 1.5,
            marginTop: -0.75, background: MARK, opacity: 0.55 }}/>}
          {m.was && <i className="absolute rounded-full" style={{ left: `${x0}%`, top: '50%', width: 9, height: 9, transform: 'translate(-50%,-50%)',
            background: '#101C33', border: `1.5px solid ${MARK}` }}/>}
          <i className="absolute rounded-full" style={{ left: `${x}%`, top: '50%', width: 9, height: 9, transform: 'translate(-50%,-50%)',
            background: MARK, boxShadow: '0 0 0 1.5px #101C33' }}/>
          {m.n && m.n[0] === 0 && <i className="absolute not-italic text-[12px] leading-none" style={{ left: `calc(${x}% + 8px)`, top: '50%',
            transform: 'translateY(-54%)', color: MARK }}>›</i>}
        </span>
      );
    })}
  </div>
);

// A list of things tried. Where a line carries chance figures (p), they are also drawn on one shared scale.
export const PlainList = ({ items, glyph = '✕', color = AXIS, foot, strict, tallyNote }) => {
  const tip = useTip();
  const marks = items.flatMap(it => it.p || []);
  const drawn = marks.length > 0;
  const atChance = marks.filter(m => pOf(m) >= 0.05).length;
  const past = strict ? marks.filter(m => pOf(m) < strict).length : 0;
  const ticks = [1, 0.05, 0.01, 0.001, strict || 0.0001];
  return (
    <div className="w-full flex flex-col text-left" style={{ fontFamily: SANS }}>
      {drawn && (
        <div className="flex gap-2.5 pb-2">
          <span className="shrink-0 text-[13.5px] invisible" aria-hidden="true">{glyph}</span>
          <div className="flex-1 min-w-0">
            <div className="text-[14px] leading-snug mb-2.5" style={{ color: INK }}>
              {marks.length} results drawn: {atChance} at chance level, {marks.length - atChance} below 0.05
              {strict ? `, ${past || 'none'} past the strictest bar` : ''}.{tallyNote ? ` ${tallyNote}` : ''}
            </div>
            <div className="flex flex-wrap gap-x-4 gap-y-1 text-[12.5px] mb-2.5" style={{ color: SOFT }}>
              <span className="flex items-center gap-1.5">
                <span className="flex items-center" aria-hidden="true">
                  <i style={{ width: 13, height: 10, borderRadius: '2px 0 0 2px', background: 'rgba(143,169,196,0.3)', display: 'inline-block' }}/>
                  <i style={{ width: 1.5, height: 14, background: AXIS, display: 'inline-block' }}/>
                </span>
                p above 0.05: chance level
              </span>
              <span className="flex items-center gap-1.5">
                <i style={{ width: 9, height: 9, borderRadius: '50%', background: MARK, display: 'inline-block' }}/>one chance figure
              </span>
              <span className="flex items-center gap-1">
                <i style={{ width: 9, height: 9, borderRadius: '50%', border: `1.5px solid ${MARK}`, display: 'inline-block' }}/>
                <i style={{ width: 12, height: 1.5, background: MARK, opacity: 0.55, display: 'inline-block' }}/>
                <i style={{ width: 9, height: 9, borderRadius: '50%', background: MARK, display: 'inline-block', marginRight: 2 }}/>
                one result alone, then after correction
              </span>
              {strict && (
                <span className="flex items-center gap-1.5">
                  <i style={{ width: 2, height: 13, background: DASH(T.gold, 3, 2), display: 'inline-block' }}/>{pText(strict)}: the strictest bar
                </span>
              )}
            </div>
            <div className="flex justify-between text-[12px]" style={{ color: AXIS }} aria-hidden="true">
              <span>p, log scale, 1 to 0.00001</span><span>rarer by chance →</span>
            </div>
            <div className="relative h-[16px] mt-0.5" aria-hidden="true">
              {ticks.map(v => (
                <span key={v} className={`absolute text-[11.5px] tabular-nums ${strict && v === 0.001 ? 'hidden min-[480px]:inline' : ''}`}
                      style={{ left: `${pAt(v)}%`, color: AXIS, fontFamily: MONO, transform: v === 1 ? 'none' : 'translateX(-50%)' }}>{pText(v)}</span>
              ))}
            </div>
          </div>
        </div>
      )}
      {items.map(it => (
        <div key={it.t} className="flex gap-2.5 py-1.5 border-b" style={{ borderColor: `${T.border}99` }}>
          <span className="shrink-0 text-[13.5px] mt-0.5" style={{ color }}>{glyph}</span>
          <div className="flex-1 min-w-0">
            <div className="text-[14px] leading-snug" style={{ color: INK }}>{iso(it.t)}</div>
            {it.p && <PStrip marks={it.p} strict={strict} tip={tip}/>}
            {it.ar && <div lang="ar" className="text-[18px] leading-relaxed mt-0.5" style={{ color: INK, fontFamily: '"Amiri", serif' }}>{iso(it.ar)}</div>}
            {it.d && <div className="text-[12.5px] leading-snug mt-0.5" style={{ color: SOFT, fontFamily: MONO }}>{iso(it.d)}</div>}
          </div>
        </div>
      ))}
      {foot && <div className="text-[13px] leading-snug mt-2.5" style={{ color: SOFT }}>{iso(foot)}</div>}
    </div>
  );
};

export const TwoColumns = ({ left, right }) => (
  <div className="w-full grid grid-cols-1 sm:grid-cols-2 gap-5 text-left" style={{ fontFamily: SANS }}>
    {[left, right].map(c => (
      <div key={c.title}>
        <div className="text-[13.5px] font-bold pb-1.5 mb-1.5 border-b" style={{ color: c.color, borderColor: `${c.color}66` }}>
          <span className="mr-1.5">{c.glyph}</span>{c.title}
        </div>
        {c.items.map(t => <div key={t} className="text-[14px] leading-snug py-1" style={{ color: SOFT }}>{iso(t)}</div>)}
      </div>
    ))}
  </div>
);

// A ledger of claims: what is usually said, what the text gives, and a verdict word with its own glyph.
const CLAIM = {
  holds: { glyph: '✓', label: 'holds', color: T.green },
  rule: { glyph: '◐', label: 'by one rule', color: T.amber },
  no: { glyph: '✕', label: 'not found', color: '#E28E97' },
  count: { glyph: '·', label: 'a count', color: AXIS },
};

export const ClaimRows = ({ rows, foot }) => (
  <div className="w-full text-left" style={{ fontFamily: SANS }}>
    <div className="hidden sm:grid grid-cols-[1.1fr_2fr_0.9fr] gap-x-4 text-[11.5px] pb-1.5 border-b" style={{ color: AXIS, borderColor: T.borderBr }}>
      <span>As usually stated</span><span>Counted from the text</span><span>Verdict</span>
    </div>
    {rows.map(r => {
      const v = CLAIM[r.v];
      return (
        <div key={r.k} className="grid grid-cols-1 sm:grid-cols-[1.1fr_2fr_0.9fr] gap-x-4 gap-y-0.5 py-2 border-b sm:items-baseline"
             style={{ borderColor: `${T.border}99` }}>
          <span className="text-[14px] leading-snug" style={{ color: INK }}>{iso(r.k)}</span>
          <span className="text-[14px] leading-snug tabular-nums" style={{ color: SOFT }}>{iso(r.now)}</span>
          <span className="text-[13px] leading-snug font-semibold" style={{ color: INK }}>
            <b className="mr-1" style={{ color: v.color }}>{v.glyph}</b>{r.say || v.label}
          </span>
        </div>
      );
    })}
    {foot && <div className="text-[13px] leading-snug mt-2.5" style={{ color: SOFT }}>{iso(foot)}</div>}
  </div>
);

// Every mention of a name as one cell, in the order of the Book; the cells a card speaks of are lit and set in bold.
export const MentionRows = ({ rows, lit, foot }) => (
  <div className="w-full flex flex-col gap-4 text-left" style={{ fontFamily: SANS }}>
    {rows.map(r => (
      <div key={r.name}>
        <div className="text-[14px] leading-snug mb-1.5" style={{ color: INK }}>
          {iso(r.name)} <span style={{ color: SOFT }}>· {r.refs.length} mentions, numbered in the order of the Book</span>
        </div>
        <ol className="flex flex-wrap gap-1 list-none p-0 m-0">
          {r.refs.map((ref, i) => {
            const on = lit.includes(i + 1);
            return (
              <li key={ref + i} className="rounded-sm px-1.5 py-1 text-center min-w-[48px]"
                  style={{ background: on ? 'rgba(208, 180, 109,0.2)' : '#101C33', border: `1px solid ${on ? T.gold : T.border}` }}>
                <div className="text-[10.5px] leading-none" style={{ color: on ? T.goldLt : AXIS, fontFamily: MONO }}>{i + 1}</div>
                <div className="text-[12px] leading-tight mt-0.5 tabular-nums"
                     style={{ color: on ? INK : SOFT, fontFamily: MONO, fontWeight: on ? 700 : 400 }}>{ref}</div>
              </li>
            );
          })}
        </ol>
      </div>
    ))}
    {foot && <div className="text-[13px] leading-snug" style={{ color: SOFT }}>{iso(foot)}</div>}
  </div>
);
