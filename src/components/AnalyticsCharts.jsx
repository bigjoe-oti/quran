import React from 'react';
import { FFT_DATA } from '../constants/data';

// The first edition's Fourier peaks (they reproduce), with the shuffled-text check that corrects the reading.
const INK = '#F4F8FC', SOFT = '#B6CBE0', AXIS = '#8FA9C4', GRID = '#1E3450', REST = '#4D6F93';
const SANS = '"Advent Pro", "Amiri", sans-serif';
const MONO = 'ui-monospace, SFMono-Regular, Menlo, monospace';
const SHUFFLED_NUN = 11.4;   // tallest peak for ن in a fully shuffled text: median of 200 shuffles (range 8.8 to 16.2), December check

const period = v => (v >= 1000 ? `${(v / 1000).toFixed(1)}k letters` : `${v.toFixed(1)} letters`);

export const FFTSignalViz = () => {
  const W = 480, H = 318, colW = 113, x0 = 16, top = 118, rowH = 31, maxZ = 20, barMax = colW - 48;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-full" role="img"
         aria-label="The four tallest Fourier peaks for Qaf, Nun, Sad and Mim, as printed in the first edition. Fully shuffled texts give Nun peaks of 9 to 16 sigma, typically 11, so a tall peak does not show a period.">
      <text x="14" y="19" fill={INK} fontSize="12" fontWeight="700" style={{ fontFamily: SANS }}>
        Tallest peaks of each letter's transform, in σ
      </text>
      <text x="14" y="34" fill={SOFT} fontSize="9.5" style={{ fontFamily: SANS }}>
        The peaks reproduce. Outlined bar: the tallest ن peak in a fully shuffled text, median of 200 (they range from 9σ to 16σ).
      </text>
      {FFT_DATA.map((d, li) => {
        const x = x0 + li * colW, nun = d.letter === 'ن';
        return (
          <g key={d.letter}>
            <text x={x} y={top - 48} fill={INK} fontSize="20" fontWeight="700" style={{ fontFamily: '"Amiri", serif' }}>{d.letter}</text>
            <text x={x} y={top - 30} fill={AXIS} fontSize="9" style={{ fontFamily: SANS }}>written {d.count.toLocaleString('en-US')} times</text>
            <text x={x} y={top - 18} fill={AXIS} fontSize="9" style={{ fontFamily: SANS }}>{d.anomalies.toLocaleString('en-US')} peaks above 4σ</text>
            {d.peaks.slice(0, 4).map((pk, i) => {
              const y = top + i * rowH, w = (pk.z / maxZ) * barMax, first = i === 0;
              return (
                <g key={i}>
                  <rect x={x} y={y} width={w} height="9" rx="2" fill={first ? '#80D4E0' : REST}/>
                  <text x={x + w + 5} y={y + 8} fill={INK} fontSize="9.5" fontWeight={first ? 700 : 400} style={{ fontFamily: MONO }}>
                    {pk.z.toFixed(1)}σ
                  </text>
                  <text x={x} y={y + 20} fill={AXIS} fontSize="8.5" style={{ fontFamily: SANS }}>
                    {first && nun ? 'period: the whole text' : `period ${period(pk.period)}`}
                  </text>
                </g>
              );
            })}
            {nun && (
              <g>
                <rect x={x + 0.5} y={top + 4 * rowH + 0.5} width={(SHUFFLED_NUN / maxZ) * barMax} height="8" rx="2"
                      fill="none" stroke={INK} strokeWidth="1.2" strokeDasharray="3,2"/>
                <text x={x + (SHUFFLED_NUN / maxZ) * barMax + 6} y={top + 4 * rowH + 8} fill={INK} fontSize="9.5" fontWeight="700" style={{ fontFamily: MONO }}>
                  {SHUFFLED_NUN.toFixed(1)}σ
                </text>
                <text x={x} y={top + 4 * rowH + 20} fill={SOFT} fontSize="8.5" style={{ fontFamily: SANS }}>shuffled text, median of 200</text>
              </g>
            )}
            {li > 0 && <line x1={x - 8} y1={top - 64} x2={x - 8} y2={top + 4 * rowH + 24} stroke={GRID} strokeWidth="1"/>}
          </g>
        );
      })}
      <text x="14" y={H - 22} fill={SOFT} fontSize="9.5" style={{ fontFamily: SANS }}>
        Brighter bar: the tallest peak. For ن it is the transform's lowest frequency, one cycle over the whole text:
      </text>
      <text x="14" y={H - 9} fill={SOFT} fontSize="9.5" style={{ fontFamily: SANS }}>
        the mark of a letter that is denser in some parts than in others, not of a repeating period.
      </text>
    </svg>
  );
};
