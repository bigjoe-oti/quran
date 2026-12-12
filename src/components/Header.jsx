import React, { useEffect, useRef } from 'react';
import logo from '../assets/logo-192.png';
import bannerBg from '../assets/hero-bg.webp';

// The banner stays on screen while the page scrolls. Once the reader is past the top it slims down to the tabs
// (plus a small logo on wide screens). On a narrow screen the tabs are one row that scrolls sideways.
const Header = ({ tabs, activeTab, onTabChange, compact }) => {
  const strip = useRef(null);
  const btns = useRef([]);

  useEffect(() => {   // keep the open tab in view inside the strip
    const s = strip.current, b = btns.current[activeTab];
    if (s && b && s.scrollWidth > s.clientWidth) s.scrollTo({ left: b.offsetLeft - (s.clientWidth - b.offsetWidth) / 2, behavior: 'smooth' });
  }, [activeTab]);

  const onKeyDown = e => {   // arrow keys move between tabs while the strip has the focus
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
      className={`mx-0 md:mx-6 xl:mx-10 border px-3 md:px-4 bg-cover bg-center bg-no-repeat transition-[padding,border-radius,margin] duration-200
                  ${compact ? 'md:mt-2 py-1.5 md:rounded-2xl' : 'py-3 rounded-b-[28px] border-t-0'}`}
      style={{
        backgroundImage: `linear-gradient(rgba(12, 22, 40, ${compact ? 0.93 : 0.82}), rgba(12, 22, 40, ${compact ? 0.96 : 0.9})), url(${bannerBg})`,
        borderColor: 'rgba(42, 64, 96, 0.6)',
        backdropFilter: 'blur(12px)',
        boxShadow: compact
          ? '0 10px 30px -12px rgba(0, 0, 0, 0.8), 0 6px 22px -14px rgba(224, 184, 74, 0.45)'
          : '0 12px 35px -10px rgba(224, 184, 74, 0.35), -8px 0 25px -15px rgba(224, 184, 74, 0.25), 8px 0 25px -15px rgba(224, 184, 74, 0.25)',
      }}
      role="banner"
    >
      <div className="max-w-[1600px] mx-auto flex flex-col min-[1400px]:flex-row min-[1400px]:justify-between items-center gap-x-4 gap-y-2.5">
        <div className={`items-center gap-3 shrink-0 ${compact ? 'hidden min-[1400px]:flex' : 'flex'}`}>
          <img src={logo} alt="" width="192" height="192"
               className={`transition-[width,height] duration-200 ${compact ? 'w-10 h-10' : 'w-[64px] h-[64px] md:w-[76px] md:h-[76px]'}`}
               style={{ filter: 'drop-shadow(0 0 14px rgba(224,184,74,0.4))' }}/>
          <div>
            <div className="font-mono text-[11px] tracking-[0.2em] uppercase font-bold" style={{ color: '#FFFFFF' }}>
              The Opening Letters · Al-Quran Al-Kareem
            </div>
            {!compact && (
              <div className="font-mono text-[10px] tracking-widest uppercase font-semibold mt-1" style={{ color: '#E8EEF6' }}>
                <span lang="ar" style={{ fontFamily: '"Reem Kufi", sans-serif', letterSpacing: 0, fontSize: 13 }}>الحروف المقطعة</span> · Second edition, re-counted from the text
              </div>
            )}
          </div>
        </div>

        <nav ref={strip} role="tablist" aria-label="Sections" onKeyDown={onKeyDown}
             className="tab-strip relative flex flex-nowrap gap-1.5 max-w-full overflow-x-auto px-0.5 pt-0.5 pb-1.5">
          {tabs.map((tab, idx) => {
            const isActive = activeTab === idx;
            return (
              <button
                key={tab.slug}
                ref={el => { btns.current[idx] = el; }}
                id={`tab-${idx}`}
                role="tab"
                aria-selected={isActive}
                aria-controls={`tabpanel-${idx}`}
                tabIndex={isActive ? 0 : -1}
                onClick={() => onTabChange(idx)}
                className="tab-btn relative shrink-0 whitespace-nowrap px-3.5 py-2 rounded-lg text-[11px] font-mono font-bold uppercase tracking-wider transition-colors duration-200"
                style={{
                  color:      isActive ? '#22D3EE' : '#E8EEF6',
                  background: isActive ? 'rgba(34,211,238,0.3)' : 'rgba(28,45,72,0.60)',
                  border:    `2px solid ${isActive ? 'rgba(224,184,74,0.85)' : 'rgba(224,184,74,0.4)'}`,
                  boxShadow:  isActive ? '0 1px 0 #E0B84A, 0 2px 0 #C49A35, 0 3px 0 #A87E20, 0 4px 6px rgba(0,0,0,0.5)' : 'none',
                }}
              >
                <span className="mr-1.5 text-[13px] min-[1400px]:hidden 2xl:inline" aria-hidden="true">{tab.icon}</span>
                {tab.label}
                {tab.cards && (
                  <span className="ml-2 px-1.5 py-px rounded-full text-[10px] tabular-nums"
                        style={{ background: isActive ? '#E0B84A' : 'rgba(224,184,74,0.22)', color: isActive ? '#0C1628' : '#F5D06A' }}>
                    {tab.cards.length}<span className="sr-only"> cards</span>
                  </span>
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
