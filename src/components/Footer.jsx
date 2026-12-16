import React from 'react';
import { CORPUS } from '../constants/facts';

/**
 * Footer component — sources + attribution
 */
const Footer = () => (
  <footer
    className="relative z-10 mx-2 md:mx-6 xl:mx-10 border-t-0 px-5 py-2.5 font-mono text-[10px] rounded-t-[28px] shadow-[0_-12px_44px_-12px_rgba(12,22,40,0.5)]"
    style={{ background: 'rgba(21,32,56,0.85)', backdropFilter: 'blur(12px)', color: '#D4E4F7', fontWeight: 'bold' }}
    role="contentinfo"
  >
    <div className="max-w-[1600px] mx-auto flex flex-wrap justify-between items-center gap-2">
      <span className="tracking-wider">
        Counted from the{' '}
        <a href="https://tanzil.net" target="_blank" rel="noopener noreferrer" className="underline underline-offset-2 hover:text-[#80D4E0] transition-colors">Tanzil</a> text
        (Hafs) · Morphology:{' '}
        <a href="https://corpus.quran.com" target="_blank" rel="noopener noreferrer" className="underline underline-offset-2 hover:text-[#80D4E0] transition-colors">Quranic Arabic Corpus</a>
        <span className="opacity-50 mx-2 text-[#5A7A96]">|</span>
        Built By Yousef Ali | <a href="https://www.jservo.com" target="_blank" rel="noopener noreferrer" className="hover:text-[#80D4E0] transition-colors">J. Servo LLC. www.jservo.com</a>
      </span>
      <div className="flex flex-wrap gap-4 font-bold text-[#E8EEF6]">
        <span>114 surahs</span>
        <span>{CORPUS.verses.toLocaleString('en-US')} verses</span>
        <span>{CORPUS.letters.toLocaleString('en-US')} letters</span>
        <span>Second edition · December 2026</span>
      </div>
    </div>
  </footer>
);

export default Footer;
