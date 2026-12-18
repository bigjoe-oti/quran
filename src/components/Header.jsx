import React, { useEffect, useRef } from 'react';
import logo from '../assets/logo-192.png';
import bannerBg from '../assets/hero-bg.webp';

// Each tab's mark takes the colour of the verdict it lists, so the bar and the cards speak one language.
const MARK = { overview: '#E7CF91', new: '#80D4E0', holds: '#53B9A4', arithmetic: '#C895D5', withdrawn: '#D9717C', words: '#E69F62', method: '#B6CBE0' };
const FADES_IN_CSS = '(animation-timeline: scroll()) and (animation-range: 0% 100%)';

// The banner stays on screen while the page scrolls. At the top it carries the title; once the reader is past the top
// it slims down to the tabs (plus a small logo and the title on wide screens). The name is kept short so that the tabs
// get the width: they sit on one dark rail, so their labels never have to compete with the artwork; on a narrow screen
// the rail scrolls sideways and fades where it continues.
const Header = ({ tabs, activeTab, onTabChange, compact }) => {
  const strip = useRef(null);
  const btns = useRef([]);

  useEffect(() => {   // keep the open tab in view inside the rail
    const s = strip.current, b = btns.current[activeTab];
    if (s && b && s.scrollWidth > s.clientWidth) s.scrollTo({ left: b.offsetLeft - (s.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' });
  }, [activeTab]);

  useEffect(() => {   // the edge fades are drawn in CSS where the browser can; this marks the edges for the ones that cannot
    const s = strip.current, first = btns.current[0], last = btns.current[tabs.length - 1];
    if (!s || !first || !last || CSS.supports(FADES_IN_CSS)) return undefined;
    const io = new IntersectionObserver(
      entries => entries.forEach(e => s.classList.toggle(e.target === first ? 'more-start' : 'more-end', e.intersectionRatio < 1)),
      { root: s, threshold: 1, rootMargin: '1px' },
    );
    io.observe(first);
    io.observe(last);
    return () => io.disconnect();
  }, [tabs.length]);

  const onKeyDown = e => {   // arrow keys move between tabs while the rail has the focus
    const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (!step) return;
    e.preventDefault();
    const next = (activeTab + step + tabs.length) % tabs.length;
    onTabChange(next);
    btns.current[next]?.focus();
  };

  return (
    <div className="sticky top-0 z-40 pb-2" style={{ background: 'linear-gradient(#0C1628 calc(100% - 10px), rgba(12,22,40,0))' }}>
      <header
        role="banner"
        className={`site-bar mx-0 md:mx-6 min-[1440px]:mx-10 px-3 md:px-5 transition-[padding,border-radius,margin] duration-200
                    ${compact ? 'is-compact md:mt-2 py-1.5 md:rounded-2xl' : 'py-3 min-[1440px]:py-3.5 rounded-b-[24px]'}`}
        style={{ '--art': `url(${bannerBg})` }}
      >
        <div className="max-w-[1600px] mx-auto flex flex-col xl:flex-row xl:items-center gap-x-6 gap-y-3">
          <div className={`items-center gap-3 min-w-0 xl:shrink-0 ${compact ? 'hidden xl:flex' : 'flex'}`}>
            <img src={logo} alt="" width="192" height="192"
                 className={`shrink-0 transition-[width,height] duration-200 ${compact ? 'w-8 h-8' : 'w-11 h-11 md:w-12 md:h-12'}`}/>
            <div className="min-w-0">
              <div className="flex items-baseline gap-x-2.5">
                <span className={`brand-title ${compact ? 'text-[16px]' : 'text-[19px] md:text-[21px]'}`}>The Opening Letters</span>
                {compact && <span lang="ar" className="brand-ar hidden 2xl:inline text-[14.5px]">الحروف المقطعة</span>}
              </div>
              {!compact && (
                <div className="flex flex-wrap items-baseline gap-x-2 mt-0.5">
                  <span lang="ar" className="brand-ar text-[15px] md:text-[16px]">الحروف المقطعة</span>
                  <span className="brand-sub text-[12.5px] xl:hidden min-[1440px]:inline">
                    Al-Quran Al-Kareem<span className="hidden sm:inline xl:hidden"> · Second edition, re-counted from the text</span>
                  </span>
                </div>
              )}
            </div>
          </div>

          <nav ref={strip} role="tablist" aria-label="Sections" onKeyDown={onKeyDown}
               className="tab-rail w-full xl:w-auto xl:flex-1 xl:max-w-[1040px] min-[1600px]:max-w-[1160px] xl:ml-auto">
            {tabs.map((tab, idx) => {
              const isActive = activeTab === idx;
              return (
                <button
                  key={tab.slug}
                  ref={el => { btns.current[idx] = el; }}
                  id={`tab-${idx}`}
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  aria-controls={`tabpanel-${idx}`}
                  tabIndex={isActive ? 0 : -1}
                  onClick={() => onTabChange(idx)}
                  className="tab-btn"
                  style={{ '--tc': MARK[tab.slug] }}
                >
                  <span className="tab-ico" aria-hidden="true">{tab.icon}</span>
                  {tab.label}
                  {tab.cards && (
                    <span className="tab-count">{tab.cards.length}<span className="sr-only"> cards</span></span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>
      </header>
    </div>
  );
};

export default Header;
