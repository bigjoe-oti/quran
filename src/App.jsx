import React, { useState, useEffect, useLayoutEffect, useRef } from 'react';
import Header from './components/Header';
import Footer from './components/Footer';
import { T, VERDICTS } from './constants/data';
import { TABS, TILES, anchorOf } from './constants/panels';
import { MasterCanvas } from './components/MasterCanvas';
import { FindingCard } from './components/FindingCard';
import { MethodPanel } from './components/MethodPanel';
import { iso } from './utils/math';
import './index.css';

const BODY = '"Advent Pro", "Amiri", sans-serif';
const TITLE = '"Righteous", "Amiri", sans-serif';
const LABEL = '#8FA9C4';

// The page link names a tab (#new, #method) or a card (#n1, #f22); a card link opens its tab.
// Any other link (the skip link, a mistyped address) returns null and leaves the page where it is.
const readHash = () => {
  let h;
  try {
    h = decodeURIComponent(window.location.hash.slice(1)).toLowerCase();
  } catch {
    return null;   // a link with a broken percent-escape: treat it as unknown
  }
  if (!h) return { tab: 0, card: null };
  const tab = TABS.findIndex(t => t.slug === h);
  if (tab >= 0) return { tab, card: null };
  const home = TABS.findIndex(t => t.cards?.some(P => anchorOf(P.id) === h));
  return home >= 0 ? { tab: home, card: h } : null;
};

const cardNo = id => (typeof id === 'number' ? String(id).padStart(2, '0') : `N${id.slice(1).padStart(2, '0')}`);

// The list of cards at the head of a tab: every card one click away.
const CardIndex = ({ tab }) => {
  const groups = tab.groups || [{ cards: tab.cards }];
  const [open, setOpen] = useState(() => window.matchMedia('(min-width: 768px)').matches);
  return (
    <nav aria-label="Cards on this page" className="mb-10 rounded-xl border" style={{ background: 'rgba(21,32,56,0.72)', borderColor: T.border }}>
      <button type="button" onClick={() => setOpen(v => !v)} aria-expanded={open}
              className="w-full flex items-center justify-between gap-3 px-4 py-2.5 text-left rounded-xl
                         focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cyan-300">
        <span className="text-[13.5px]" style={{ color: T.text, fontFamily: BODY, fontWeight: 600 }}>
          On this page: {tab.cards.length} cards
        </span>
        <span className="text-[12.5px]" style={{ color: LABEL, fontFamily: BODY }}>{open ? 'Hide the list' : 'Show the list'}</span>
      </button>
      {open && (
        <div className="px-4 pb-4 pt-1 md:columns-2 2xl:columns-3 gap-x-10 border-t" style={{ borderColor: T.border }}>
          {groups.map(g => (
            <div key={g.title || 'all'} className="pt-3">
              {g.title && (
                <p className="text-[11px] font-mono mb-1" style={{ color: LABEL, breakAfter: 'avoid' }}>{g.title}</p>
              )}
              <ul>
                {g.cards.map(P => {
                  const V = VERDICTS[P.verdict];
                  return (
                    <li key={P.id} style={{ breakInside: 'avoid' }}>
                      <a href={`#${anchorOf(P.id)}`}
                         className="group flex items-baseline gap-2 py-[5px] rounded focus-visible:outline focus-visible:outline-2 focus-visible:outline-cyan-300">
                        <span className="w-3 text-center text-[12px] shrink-0" style={{ color: V.color }} aria-hidden="true">{V.glyph}</span>
                        <span className="text-[11px] font-mono shrink-0 tabular-nums" style={{ color: LABEL }}>{cardNo(P.id)}</span>
                        <span className="text-[14px] leading-snug group-hover:underline underline-offset-4 decoration-1"
                              style={{ color: 'rgba(232,238,246,0.92)', fontFamily: BODY }}>
                          {iso(P.title)}<span className="sr-only">: {V.label}</span>
                        </span>
                      </a>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      )}
    </nav>
  );
};

export default function App() {
  const [route, setRoute] = useState(() => ({ ...(readHash() || { tab: 0, card: null }), n: 0 }));
  const [compact, setCompact] = useState(false);
  const [showBackToTop, setShowBackToTop] = useState(false);
  const [scrollProgress, setScrollProgress] = useState(0);
  const [particles] = useState(() => Array.from({ length: 28 }, (_, i) => ({
    id: i, x: Math.random() * 100, y: Math.random() * 100, size: Math.random() * 3 + 1,
    duration: Math.random() * 20 + 20, delay: Math.random() * -20,
  })));
  const shownTab = useRef(null);

  // Scroll: progress line, back-to-top button, and the header's slim state (with a gap between on and off so it cannot flicker).
  useEffect(() => {
    const onScroll = () => {
      const y = window.scrollY;
      const height = document.documentElement.scrollHeight - window.innerHeight;
      setScrollProgress(height > 0 ? (y / height) * 100 : 0);
      setShowBackToTop(y > 900);
      setCompact(c => (c ? y > 60 : y > 240));
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  // Back, forward, and links written by hand or clicked inside the page.
  useEffect(() => {
    if ('scrollRestoration' in window.history) window.history.scrollRestoration = 'manual';   // the page places itself after each move
    const sync = () => setRoute(r => {
      const next = readHash();
      return !next || (next.tab === r.tab && !next.card && !r.card) ? r : { ...next, n: r.n + 1 };
    });
    window.addEventListener('hashchange', sync);
    window.addEventListener('popstate', sync);
    return () => { window.removeEventListener('hashchange', sync); window.removeEventListener('popstate', sync); };
  }, []);

  // After a move: a new tab starts at its top; a card link lands on the card and marks it for a moment.
  useLayoutEffect(() => {
    const changed = shownTab.current !== route.tab;
    const first = shownTab.current === null;
    shownTab.current = route.tab;
    if (!route.card) {
      if (changed && !first) window.scrollTo({ top: 0, behavior: 'instant' });
      return undefined;
    }
    const el = document.getElementById(route.card);
    if (!el) return undefined;
    const land = how => el.scrollIntoView({ behavior: how, block: 'start' });
    const far = Math.abs(el.getBoundingClientRect().top) > 2 * window.innerHeight;   // a long glide is slower than a jump
    land(changed || far ? 'instant' : 'smooth');
    if (first) document.fonts?.ready.then(() => land('instant'));   // late fonts move the page a little
    el.classList.add('card-flash');
    const t = setTimeout(() => el.classList.remove('card-flash'), 2300);
    return () => { clearTimeout(t); el.classList.remove('card-flash'); };
  }, [route]);

  const openTab = (i) => {
    const hash = i === 0 ? '' : `#${TABS[i].slug}`;
    window.history.pushState(null, '', window.location.pathname + window.location.search + hash);
    setRoute(r => ({ tab: i, card: null, n: r.n + 1 }));
    if (i === route.tab) window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const tab = TABS[route.tab];
  useEffect(() => {
    document.title = route.tab === 0
      ? 'The Opening Letters of the Quran, Re-counted from the Text'
      : `${tab.label} · The Opening Letters of the Quran`;
  }, [route.tab, tab.label]);

  return (
    <div className="min-h-screen flex flex-col selection:bg-teal-500/30 selection:text-teal-200">
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-[10000] focus:px-3 focus:py-2 focus:rounded-lg"
         style={{ background: T.gold, color: T.bg, fontFamily: BODY, fontWeight: 700 }}>
        Skip to the content
      </a>
      <div id="scroll-progress" style={{ width: `${scrollProgress}%` }} />

      {/* Ambient particles */}
      <div className="fixed inset-0 z-0 pointer-events-none overflow-hidden" aria-hidden="true">
        {particles.map((p) => (
          <div key={p.id} className="particle animate-pulse"
               style={{ left: `${p.x}%`, top: `${p.y}%`, width: `${p.size}px`, height: `${p.size}px`, opacity: 0.15,
                        animationDuration: `${p.duration}s`, animationDelay: `${p.delay}s` }}/>
        ))}
      </div>

      <Header tabs={TABS} activeTab={route.tab} onTabChange={openTab} compact={compact} />

      <main id="main" tabIndex={-1} className="relative z-10 flex-grow p-4 md:p-8 max-w-[1600px] mx-auto w-full outline-none">
        <div key={route.tab} id={`tabpanel-${route.tab}`} role="tabpanel" aria-labelledby={`tab-${route.tab}`}>
          {tab.type === 'master' ? (
            <MasterCanvas tiles={TILES} onOpen={openTab} />
          ) : tab.type === 'method' ? (
            <MethodPanel />
          ) : (
            <>
              <div className="max-w-3xl mb-6">
                <h1 className="text-[28px] md:text-4xl mb-3" style={{ color: T.gold, fontFamily: TITLE }}>{tab.label}</h1>
                <p className="text-[16px] md:text-[17px] leading-relaxed" style={{ color: 'rgba(232,238,246,0.9)', fontFamily: BODY }}>
                  {tab.intro}
                </p>
                <p className="ar-note text-[15.5px] mt-2.5" lang="ar" style={{ color: T.goldLt }}>{tab.introAr}</p>
              </div>
              <CardIndex tab={tab} />
              {(tab.groups || [{ cards: tab.cards }]).map(g => (
                <section key={g.title || 'all'} className="mb-12 last:mb-2" aria-label={g.title || tab.label}>
                  {g.title && (
                    <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1 mb-5">
                      <h2 className="text-xl md:text-2xl" style={{ color: T.text, fontFamily: TITLE }}>{g.title}</h2>
                      <span className="text-[15px]" lang="ar" style={{ color: T.goldLt, fontFamily: '"Reem Kufi", sans-serif' }}>{g.ar}</span>
                      <span className="hidden sm:block flex-1 h-px self-center" style={{ background: `linear-gradient(90deg, ${T.borderBr}, transparent)` }}/>
                      <span className="text-[11px] font-mono shrink-0" style={{ color: LABEL }}>
                        {g.cards.length} {g.cards.length === 1 ? 'card' : 'cards'}
                      </span>
                    </div>
                  )}
                  <div className="panel-grid grid grid-cols-1 md:grid-cols-2 2xl:grid-cols-3 gap-6 xl:gap-8 items-start">
                    {g.cards.map(P => <FindingCard key={P.id} P={P} level={g.title ? 'h3' : 'h2'} />)}
                  </div>
                </section>
              ))}
            </>
          )}
        </div>
      </main>

      <Footer />

      <button id="back-to-top" className={showBackToTop ? 'visible' : ''} aria-label="Back to top"
              onClick={() => window.scrollTo({ top: 0, behavior: window.scrollY > 4000 ? 'instant' : 'smooth' })}>
        ↑
      </button>
    </div>
  );
}
