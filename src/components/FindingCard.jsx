import React from 'react';
import { T, VERDICTS } from '../constants/data';
import { anchorOf } from '../constants/panels';
import { iso } from '../utils/math';

const BODY = '"Advent Pro", "Amiri", sans-serif';
const LABEL = '#8FA9C4';
const GRID_BG = `url("data:image/svg+xml,%3Csvg width='22' height='22' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M 22 0 L 0 0 0 22' fill='none' stroke='%231E3450' stroke-width='0.5'/%3E%3C/svg%3E")`;

// A line of counts, one figure to a row, so that each can be read and checked on its own.
const Figures = ({ text, color, struck }) => (
  <ul className="flex flex-col gap-1">
    {text.split(' · ').map((part, i) => (
      <li key={i} className="flex gap-2">
        <span className="mt-[0.55em] w-1.5 h-1.5 rounded-[1px] shrink-0" style={{ background: color, opacity: struck ? 0.55 : 1 }} aria-hidden="true"/>
        <span className={struck ? 'line-through' : ''} style={struck ? { textDecorationColor: 'rgba(244,63,110,0.7)' } : undefined}>{iso(part)}</span>
      </li>
    ))}
  </ul>
);

// The card's own address: clicking it puts the link in the address bar and copies it.
const Permalink = ({ id, tag }) => {
  const [copied, setCopied] = React.useState(false);
  const copy = () => {
    const url = `${window.location.origin}${window.location.pathname}#${id}`;
    navigator.clipboard?.writeText(url).then(() => { setCopied(true); setTimeout(() => setCopied(false), 1800); }).catch(() => {});
  };
  return (
    <a href={`#${id}`} onClick={copy} aria-label={`Link to ${tag}`}
       className="ml-auto text-[11.5px] px-2 py-0.5 rounded border transition-colors hover:bg-white/5
                  focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300"
       style={{ color: copied ? T.goldLt : LABEL, borderColor: copied ? `${T.gold}88` : T.border, fontFamily: BODY, fontWeight: 600 }}>
      <span aria-live="polite">{copied ? 'Link copied' : '# Link'}</span>
    </a>
  );
};

// One finding: verdict, the first edition's title (struck), the corrected statement, the chart,
// then what was printed and what the text gives.
export const FindingCard = ({ P, level: Title = 'h2' }) => {
  const V = VERDICTS[P.verdict];
  const old = typeof P.id === 'number';
  const tag = old ? `Finding ${String(P.id).padStart(2, '0')}` : `New ${P.id.slice(1).padStart(2, '0')}`;
  const drawing = !P.auto && !P.narrow;   // a wide drawing: on a phone it keeps a readable size and scrolls sideways
  return (
    <article id={anchorOf(P.id)}
             className={`panel-card rounded-2xl overflow-hidden flex flex-col ${P.wide ? 'md:col-span-2 2xl:col-span-3' : ''}`}
             style={{ background: T.panel, border: `1px solid ${T.border}`, boxShadow: '0 8px 40px rgba(0,0,0,0.5)' }}
             aria-labelledby={`pt-${P.id}`}>
      <header className="p-5 md:p-6 border-b relative overflow-hidden" style={{ borderColor: T.border, borderTop: `3px solid ${V.color}` }}>
        <div className="panel-header-bg absolute inset-0 pointer-events-none"/>
        <div className="flex flex-wrap items-center gap-2 mb-3 relative z-10">
          <span className="text-[11.5px] font-mono" style={{ color: LABEL }}>{tag}</span>
          <span className="text-[12px] px-2 py-0.5 rounded border flex items-center gap-1.5"
                style={{ background: `${V.color}1F`, borderColor: `${V.color}77`, color: T.text, fontFamily: BODY, fontWeight: 600 }}>
            <b style={{ color: V.color }}>{V.glyph}</b>{V.label}
            <span className="opacity-80" lang="ar" style={{ fontFamily: '"Reem Kufi", sans-serif', fontWeight: 400 }}>· {V.ar}</span>
          </span>
          <Permalink id={anchorOf(P.id)} tag={tag}/>
        </div>

        {P.was && (
          <p className="text-[13px] leading-snug mb-1.5 relative z-10" style={{ color: LABEL, fontFamily: BODY }}>
            First edition:{' '}
            <span className="line-through" style={{ textDecorationColor: 'rgba(244,63,110,0.75)', textDecorationThickness: '1.5px' }}>{iso(P.was)}</span>
          </p>
        )}
        <Title id={`pt-${P.id}`} className="text-[21px] md:text-[22px] leading-tight mb-3 relative z-10" style={{ color: T.gold, fontFamily: '"Righteous", "Amiri", sans-serif' }}>
          {iso(P.title)}
        </Title>
        <div className={`relative z-10 ${P.wide ? 'lg:grid lg:grid-cols-2 lg:gap-8 lg:items-start' : ''}`}>
          <p className="text-[16px] leading-[1.7] mb-3 max-w-[72ch]" style={{ color: 'rgba(232,238,246,0.92)', fontFamily: BODY }}>
            {iso(P.statement)}
          </p>
          {P.arabicSummary && (
            <div className={`arabic-summary-box ${P.wide ? 'lg:mt-0' : ''}`} lang="ar">
              <div className="ar-head">{P.arabicSummary}</div>
              {P.arabicBody && <div className="ar-note">{P.arabicBody}</div>}
            </div>
          )}
        </div>
        <div className="text-[11.5px] font-mono relative z-10 mt-1" style={{ color: LABEL }}>{iso(P.surahRef)}</div>
      </header>

      {/* Charts keep their own proportions; the narrow ones are capped so that chart text stays one size across cards. */}
      <div className="relative overflow-hidden" style={{ background: T.card }}>
        <div className="absolute inset-0 opacity-40 pointer-events-none" style={{ backgroundImage: GRID_BG }}/>
        <div className={`relative z-10 ${drawing ? 'overflow-x-auto md:overflow-visible' : ''}`}>
          <div className={P.auto ? 'p-5 md:p-6' : `p-4 mx-auto ${P.narrow ? 'max-w-[480px]' : 'min-w-[480px] md:min-w-0'}`}>{P.visual}</div>
        </div>
        {drawing && (
          <p className="relative z-10 min-[512px]:hidden px-4 pb-3 text-[12px]" style={{ color: LABEL, fontFamily: BODY }}>
            Swipe sideways to see the whole chart
          </p>
        )}
      </div>

      <footer className="p-5 border-t mt-auto" style={{ borderColor: T.border, background: 'rgba(21,32,56,0.6)' }}>
        <dl className="grid grid-cols-1 sm:grid-cols-[96px_1fr] gap-x-4 gap-y-1 sm:gap-y-3.5 text-[14px] leading-snug" style={{ fontFamily: BODY }}>
          {P.claimed && <>
            <dt className="font-mono text-[11px] pt-[3px]" style={{ color: LABEL }}>First edition</dt>
            <dd className="mb-2.5 sm:mb-0" style={{ color: '#F7A8BC' }}><Figures text={P.claimed} color={T.red} struck/></dd>
          </>}
          {P.measured && <>
            <dt className="font-mono text-[11px] pt-[3px]" style={{ color: LABEL }}>{P.claimed ? 'Re-count' : old ? 'Status' : 'Count'}</dt>
            <dd className="mb-2.5 sm:mb-0" style={{ color: T.text, fontWeight: 600 }}><Figures text={P.measured} color={V.color}/></dd>
          </>}
          {P.caveat && <>
            <dt className="font-mono text-[11px] pt-[3px]" style={{ color: LABEL }}>Limits</dt>
            <dd className="text-[13.5px] leading-normal" style={{ color: T.dim }}>{iso(P.caveat)}</dd>
          </>}
        </dl>
      </footer>
    </article>
  );
};
