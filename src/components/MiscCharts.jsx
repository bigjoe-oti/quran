import React from 'react';
import { MAKHRAJ_DATA, MK_STATUS_COL } from '../constants/data';
import Defs from './Defs';

export const HawamimHeritageViz = () => {
  const [hov, setHov] = React.useState(null);
  const surahs = [
    { n:40, ar:'غافر',    en:'Al-Ghafir',    meaning:'The Forgiver',             col:'#E0B84A' },
    { n:41, ar:'فصلت',    en:'Fussilat',      meaning:'Explained in Detail',       col:'#22D3EE' },
    { n:42, ar:'الشورى',  en:'Ash-Shura',     meaning:'The Consultation',          col:'#A855F7' },
    { n:43, ar:'الزخرف',  en:'Az-Zukhruf',    meaning:'The Gold Ornaments',        col:'#F43F6E' },
    { n:44, ar:'الدخان',  en:'Ad-Dukhan',     meaning:'The Smoke',                 col:'#60A5FA' },
    { n:45, ar:'الجاثية', en:'Al-Jathiyah',   meaning:'The Crouching',             col:'#34D399' },
    { n:46, ar:'الأحقاف', en:'Al-Ahqaf',      meaning:'The Sand Dunes',            col:'#FBBF24' },
  ];
  const W=480;
  return (
    <svg viewBox={`0 0 ${W} 420`} className="w-full h-full"
         role="img"
         aria-label="Al-Hawamim: seven consecutive surahs 40-46, all beginning with Ha-Mim, with the words that follow the letters in each and three classical descriptions.">
      <Defs/>

      {/* Title */}
      <text x={W/2} y="20" fill="#E0B84A" fontSize="16" fontWeight="900"
            textAnchor="middle" style={{fontFamily:'"Amiri", serif'}}>
        الحواميم — Al-Hawamim
      </text>
      <text x={W/2} y="36" fill="#94ADC8" fontSize="11" textAnchor="middle">
        Surahs 40–46 · Seven consecutive chapters · All begin with حم
      </text>

      {/* Seven surah blocks */}
      {surahs.map((s, i) => {
        const x   = 16 + i * 64;
        const isH = hov === i;
        return (
          <g key={s.n}
             onMouseEnter={()=>setHov(i)} onMouseLeave={()=>setHov(null)} onClick={()=>setHov(i)}
             style={{cursor:'pointer'}}>
            {/* Block */}
            <rect x={x} y="50" width="58" height="96" rx="6"
                  fill={isH ? `${s.col}22` : '#1C2D48'}
                  stroke={s.col} strokeWidth={isH?2:1}
                  style={{filter:isH?`drop-shadow(0 0 8px ${s.col}88)`:'none'}}/>
            {/* Surah number */}
            <text x={x+29} y="70" fill={s.col} fontSize="16" fontWeight="900"
                  textAnchor="middle">{s.n}</text>
            {/* Arabic name */}
            <text x={x+29} y="92" fill="#E8EEF6" fontSize="13" textAnchor="middle"
                  style={{fontFamily:'"Amiri", serif'}} fontWeight="700">{s.ar}</text>
            {/* حم badge */}
            <text x={x+29} y="128" fill={s.col} fontSize="20" textAnchor="middle"
                  style={{fontFamily:'"Amiri", serif', filter:isH?`drop-shadow(0 0 6px ${s.col})`:'none'}}>
              حم
            </text>
            {/* Connector arrow to next */}
            {i < 6 && (
              <text x={x+67} y="92" fill="#2A4060" fontSize="14"
                    textAnchor="middle">›</text>
            )}
          </g>
        );
      })}

      {/* Hovered detail */}
      <rect x="12" y="160" width={W-24} height="24" rx="4"
            fill="#152038" stroke="#2A4060" strokeWidth="1"/>
      <text x={W/2} y="176" fill="#94ADC8" fontSize="11" textAnchor="middle">
        {hov !== null
          ? `${surahs[hov].en} — "${surahs[hov].meaning}"`
          : 'Point at a surah, or tap it, to see its name and meaning'}
      </text>

      {/* What follows the letters in each of the seven */}
      <text x="14" y="194" fill="#22D3EE" fontSize="9.5" fontWeight="700">What follows the letters</text>
      <rect x="12" y="198" width={W-24} height="46" rx="6"
            fill="rgba(34,211,238,0.07)" stroke="#22D3EE" strokeWidth="1"/>
      {[
        { x:70,  ar:'تنزيل الكتاب من الله',   s:'S.40 · 45 · 46' },
        { x:196, ar:'تنزيل من الرحمن الرحيم', s:'S.41' },
        { x:312, ar:'والكتاب المبين',          s:'S.43 · 44' },
        { x:412, ar:'كذلك يوحي إليك',          s:'S.42' },
      ].map(o => (
        <g key={o.s}>
          <text x={o.x} y="218" fill="#22D3EE" fontSize="12.5" textAnchor="middle" style={{fontFamily:'"Amiri", serif'}}>{o.ar}</text>
          <text x={o.x} y="236" fill="#94ADC8" fontSize="9.5" textAnchor="middle">{o.s}</text>
        </g>
      ))}

      {/* Classical descriptions */}
      {[
        { who:'Ibn Mas\'ud', ar:'دِيباجُ القُرْآن', en1:'Dibaj al-Quran', en2:'The Silk Adornment', col:'#E0B84A' },
        { who:'Ibn Abbas',   ar:'لُبَابُ القُرْآن', en1:'Lubab al-Quran', en2:'The Core Essence',   col:'#60A5FA' },
        { who:"Mis'ar Ibn Kidam", ar:'عَرَائِس', en1:"Ara'is",          en2:'The Brides, as he had heard', col:'#C084FC' },
      ].map((d,i) => {
        const y = 252 + i*40;
        return (
          <g key={i}>
            <rect x="12" y={y} width={W-24} height="36" rx="6"
                  fill={`${d.col}0E`} stroke={`${d.col}44`} strokeWidth="1.5"/>
            <text x="24" y={y+15} fill="#F4F8FC" fontSize="11.5" fontWeight="700">{d.who}</text>
            <text x="24" y={y+29} fill="#94ADC8" fontSize="10.5">{d.en2}</text>
            <text x="250" y={y+22} fill={d.col} fontSize="12" fontWeight="700" textAnchor="middle">{d.en1}</text>
            <text x={W-26} y={y+25} fill={d.col} fontSize="17" textAnchor="end"
                  style={{fontFamily:'"Amiri", serif'}}>{d.ar}</text>
          </g>
        );
      })}

      {/* Source note */}
      <text x={W/2} y="386" fill="#8FA9C4" fontSize="9.5" textAnchor="middle">
        Abu Ubaid's Fada'il al-Quran, chapter on Al Ha Mim · text read on 13 December 2026
      </text>
    </svg>
  );
};

export const HawamimThematicViz = () => {
  const themes = [
    { icon:'📖', title:'Divine Revelation',  desc:'All seven open on the revelation right after the letters: 7 of 7 by the written rule.' },
    { icon:'🕊️', title:'Dawah & Mercy',     desc:'Surahs of calling — inviting humanity to belief. Comfort for believers under persecution.' },
    { icon:'⚖️', title:'Divine Justice',    desc:'Both mercy and severity. Day of Judgment. The failure of those who reject.' },
    { icon:'📜', title:'Prophetic History',  desc:'Lessons from Musa, Pharaoh, and earlier nations — pattern of rejection and consequence.' },
    { icon:'🌐', title:'Inimitability',      desc:'Direct address to the challenge: produce something like this Quran. Arabic as the vessel.' },
  ];
  const W=320;
  return (
    <svg viewBox={`0 0 ${W} 250`} className="w-full h-full"
         role="img"
         aria-label="Thematic commonalities across all seven Al-Hawamim surahs: divine revelation, mercy and dawah, justice, prophetic history, and inimitability.">
      <Defs/>
      <text x={W/2} y="13" fill="#E0B84A" fontSize="10.5" fontWeight="900"
            textAnchor="middle">Five themes listed for Al-Hawamim</text>
      <text x={W/2} y="24" fill="#94ADC8" fontSize="8" textAnchor="middle">
        From the first edition · a reading of the seven surahs, not a count
      </text>
      {themes.map((t, i) => {
        const y = 28 + i * 44;
        const cols = ['#E0B84A','#22D3EE','#F43F6E','#60A5FA','#34D399'];
        const col  = cols[i];
        return (
          <g key={i}>
            <rect x="6" y={y} width={W-12} height="40" rx="6"
                  fill={`${col}0C`} stroke={`${col}44`} strokeWidth="1"/>
            {/* Number badge */}
            <circle cx="22" cy={y+20} r="11" fill={`${col}22`} stroke={col} strokeWidth="1"/>
            <text x="22" y={y+24} fill={col} fontSize="9" textAnchor="middle"
                  fontWeight="900">{i+1}</text>
            {/* Theme title */}
            <text x="40" y={y+14} fill={col} fontSize="9" fontWeight="700">{t.title}</text>
            {/* Description — two lines with padding from bottom */}
            <text x="40" y={y+25} fill="#94ADC8" fontSize="7.5">{t.desc.slice(0, t.desc.lastIndexOf(' ', 56))}</text>
            <text x="40" y={y+35} fill="#94ADC8" fontSize="7.5">{t.desc.slice(t.desc.lastIndexOf(' ', 56) + 1)}</text>
          </g>
        );
      })}
    </svg>
  );
};

export const HawamimMathBridgeViz = () => {
  const W=480;
  const rows = [
    { ok:true,  a:'Seven surahs side by side', b:'Surahs 40 to 46. Dealt at random among the 29: once in 67,860.' },
    { ok:true,  a:'One family: all seven open on the revelation', b:'7 of 7 by the written rule · 6 of 7 by the narrow list (not Surah 42).' },
    { ok:false, a:'"Mim/Ha ratio locked at 3.407, CV 0.622%"', b:'Counted: mean 6.68, CV 18.3%. Ordinary for seven long surahs.' },
    { ok:false, a:'"p ≈ 2.6 × 10⁻⁹" for the run of seven', b:'Off by orders of magnitude (finding 5).' },
    { ok:false, a:'"Echo lift: 0.807–1.069" · "Mahalanobis confirmed"', b:'Neither is defined anywhere in the first edition; nothing in the re-count matches.' },
  ];
  return (
    <svg viewBox={`0 0 ${W} 280`} className="w-full h-full"
         role="img"
         aria-label="Heritage and counts for Al-Hawamim: two links hold after re-counting, three first-edition figures do not.">
      <Defs/>
      <text x="10" y="16" fill="#E0B84A" fontSize="12" fontWeight="900">Heritage and counts</text>
      <text x="10" y="30" fill="#94ADC8" fontSize="9">Two links hold. The other figures the first edition offered do not.</text>
      {rows.map((r,i) => {
        const y = 40 + i*42, col = r.ok ? '#34D399' : '#F43F6E';
        return (
          <g key={i}>
            <rect x="8" y={y} width={W-16} height="38" rx="5" fill={`${col}10`} stroke={`${col}55`} strokeWidth="1"/>
            <text x="24" y={y+24} fill={col} fontSize="14" fontWeight="900" textAnchor="middle">{r.ok ? '✓' : '✕'}</text>
            <text x="42" y={y+15} fill="#F4F8FC" fontSize="10.5" fontWeight="700">{r.a}</text>
            <text x="42" y={y+29} fill="#B6CBE0" fontSize="9.5">{r.b}</text>
          </g>
        );
      })}
      <text x="10" y="266" fill="#94ADC8" fontSize="9">
        Praise in the tradition (brocade, essence, brides) is not something a count can test.
      </text>
    </svg>
  );
};

export const BrainwaveViz = () => {
  const waves = [
    { name:'Delta', lo:0.5, hi:4,  col:'#3B82F6', state:'Deep sleep' },
    { name:'Theta', lo:4,   hi:8,  col:'#8B5CF6', state:'Drowsiness, meditation', up:true },
    { name:'Alpha', lo:8,   hi:13, col:'#34D399', state:'Relaxed wakefulness',    up:true },
    { name:'Beta',  lo:13,  hi:30, col:'#F59E0B', state:'Active thinking' },
    { name:'Gamma', lo:30,  hi:80, col:'#EC4899', state:'Fast activity' },
  ];
  const W=480, x0=96, x1=392;
  const sx = hz => x0 + (Math.log10(hz/0.5) / Math.log10(80/0.5)) * (x1-x0);
  return (
    <svg viewBox={`0 0 ${W} 300`} className="w-full h-full"
         role="img"
         aria-label="The five brainwave bands by frequency. Studies of listening to recitation report more alpha and theta activity; the 2025 review covers 22 studies and rates 20 of them at high risk of bias.">
      <Defs/>
      <text x="10" y="18" fill="#E0B84A" fontSize="13" fontWeight="900">Brainwave bands and what the studies report</text>
      <text x="10" y="34" fill="#94ADC8" fontSize="10">
        2025 review: 22 studies, 20 of them at high risk of bias · early evidence
      </text>
      {[0.5,1,2,4,8,13,30,80].map(hz => (
        <g key={hz}>
          <line x1={sx(hz)} y1="48" x2={sx(hz)} y2="232" stroke="#1E3450" strokeWidth="1"/>
          <text x={sx(hz)} y="246" fill="#8FA9C4" fontSize="9" textAnchor="middle">{hz}</text>
        </g>
      ))}
      <text x={x1} y="259" fill="#8FA9C4" fontSize="9" textAnchor="end">frequency, Hz (log scale) · the usual band edges; studies vary</text>
      {waves.map((w, i) => {
        const y = 52 + i*36;
        return (
          <g key={w.name}>
            <text x="10" y={y+14} fill="#F4F8FC" fontSize="12" fontWeight="700">{w.name}</text>
            <text x="10" y={y+27} fill="#8FA9C4" fontSize="9.5">{w.lo}–{w.hi} Hz</text>
            <rect x={sx(w.lo)} y={y+5} width={sx(w.hi)-sx(w.lo)} height="20" rx="4" fill={w.col} opacity={w.up ? 1 : 0.45}/>
            <text x={sx(w.hi)+8} y={y+19} fill="#B6CBE0" fontSize="9.5">{w.state}</text>
            {w.up && <text x={W-10} y={y+19} fill="#F4F8FC" fontSize="10" fontWeight="700" textAnchor="end">↑ reported to rise</text>}
          </g>
        );
      })}
      <rect x="10" y="266" width={W-20} height="28" rx="6" fill="rgba(52,211,153,0.08)" stroke="#34D399" strokeWidth="1"/>
      <text x="20" y="284" fill="#F4F8FC" fontSize="10.5">
        Left-right alpha correlation: +12.67% recitation, +9.96% classical music (2012 study)
      </text>
    </svg>
  );
};

export const TeslaFrameworkViz = () => {
  const W=320;
  const layers = [
    { level:'✓ Measured in small studies', col:'#34D399', y:32, h:70, items:[
      'Alpha band: left-right correlation +12.67% in one 2012 study',
      'Theta activity is reported to rise as well',
      '22 studies in the 2025 review; 20 at high risk of bias',
      'The review: validity and reliability are yet to be established',
    ] },
    { level:'~ Plausible, not shown for these letters', col:'#E0B84A', y:108, h:70, items:[
      'Slow recitation with long out-breaths may calm the body',
      'Nasal sounds (م ن) resonate in the nasal cavity, at about 250 to 300 Hz',
      'ق is made at the back of the mouth; ع and ح in the throat',
      'All of this is true of the 28 letters, not of the 14 in particular',
    ] },
    { level:'? Open, never tested', col:'#F43F6E', y:184, h:56, items:[
      'Does any single letter have an effect of its own?',
      'Does the pitch of a sound act on the body directly?',
      'Sound frequency and brainwave frequency are different scales',
    ] },
  ];
  return (
    <svg viewBox={`0 0 ${W*1.15} ${250*1.15}`} className="w-full h-full"
         role="img"
         aria-label="Sound and the body in three layers: what small studies measured, what is plausible but not shown for these letters, and what has never been tested.">
      <Defs/>
      <g transform="scale(1.15)">
      <text x="6" y="13" fill="#E0B84A" fontSize="10.5" fontWeight="900">Sound and the body, in three layers</text>
      <text x="6" y="24" fill="#94ADC8" fontSize="8">What is measured, what is plausible, what is open</text>
      {layers.map((layer, i) => (
        <g key={i}>
          <rect x="6" y={layer.y} width={W-12} height={layer.h} rx="5"
                fill={`${layer.col}0A`} stroke={`${layer.col}44`} strokeWidth="1"/>
          <rect x="6" y={layer.y} width={W-12} height="14" rx="5" fill={`${layer.col}22`}/>
          <text x="12" y={layer.y+11} fill={layer.col} fontSize="8.5" fontWeight="900">{layer.level}</text>
          {layer.items.map((item, j) => (
            <g key={j}>
              <circle cx="14" cy={layer.y+23+j*13} r="2.2" fill={layer.col} opacity=".7"/>
              <text x="20" y={layer.y+26+j*13} fill="#B6CBE0" fontSize="7.8">{item}</text>
            </g>
          ))}
        </g>
      ))}
      </g>
    </svg>
  );
};

export const MakhrajViz = () => {
  const [hov, setHov] = React.useState(null);
  return (
    <svg viewBox="0 0 292 274" className="w-full h-full"
         role="img" aria-label="The 16 articulation groups used for the score. 8 fully covered by the 14 letters, 4 partly, 4 not at all.">
      <Defs/>
      <text x="146" y="13" fill="#E0B84A" fontSize="10" fontWeight="900"
            textAnchor="middle">The 16 articulation groups used for the score</text>
      <text x="146" y="24" fill="#94ADC8" fontSize="8" textAnchor="middle">
        The first edition's table: sixteen groups, Alif in a group of its own
      </text>
      {MAKHRAJ_DATA.map((mk, i) => {
        const col = i < 8 ? 0 : 1;
        const row = i < 8 ? i : i - 8;
        const x   = col === 0 ? 4 : 150;
        const y   = 30 + row * 26;
        const c2  = MK_STATUS_COL[mk.status];
        const isH = hov === i;
        return (
          <g key={mk.id} onMouseEnter={()=>setHov(i)} onMouseLeave={()=>setHov(null)}>
            <rect x={x} y={y} width="138" height="21" rx="4"
                  fill={isH ? '#1C2D48' : '#152038'}
                  stroke={isH ? c2 : '#2A4060'} strokeWidth={isH ? 1.5 : 0.5}/>
            <circle cx={x+9} cy={y+10} r="5" fill={c2}
                    style={{filter: mk.status==='FULL' ? `drop-shadow(0 0 4px ${c2})` : 'none'}}/>
            <text x={x+18} y={y+14} fill={isH ? c2 : '#94ADC8'} fontSize="8"
                  fontWeight={isH ? '700' : '400'}>{mk.name}</text>
            {mk.muq.map((l, li) => (
              <text key={`m${li}`} x={x+103+(li*12)} y={y+14}
                    fill={c2} fontSize="11" textAnchor="middle"
                    fontWeight="700"
                    style={{fontFamily:'"Amiri", serif', filter: mk.status==='FULL' ? `drop-shadow(0 0 3px ${c2})` : 'none'}}>{l}</text>
            ))}
            {mk.letters.filter(l=>!mk.muq.includes(l)).map((l, li) => (
              <text key={`a${li}`} x={x+103+(mk.muq.length*12)+(li*12)} y={y+14}
                    fill="#475569" fontSize="11" textAnchor="middle"
                    style={{fontFamily:'"Amiri", serif'}}>{l}</text>
            ))}
          </g>
        );
      })}
      <line x1="4" y1="241" x2="288" y2="241" stroke="#2A4060" strokeWidth="0.5"/>
      <g transform="translate(4,244)">
        {[['FULL','✓ Fully covered'],['PARTIAL','◐ Partly'],['ABSENT','✕ Absent']].map(([s,l],i) => (
          <g key={s} transform={`translate(${i*84},0)`}>
            <circle cx="5" cy="4" r="4" fill={MK_STATUS_COL[s]}/>
            <text x="13" y="8" fill="#8FA9C4" fontSize="8">{l}</text>
          </g>
        ))}
        <text x="0" y="23" fill="#F4F8FC" fontSize="8.5" fontWeight="700">
          Fully covered: 8 of 16 · 1 half-alphabet in 26 does as well
        </text>
      </g>
    </svg>
  );
};

export const MakhrajDistChart = () => {
  const dist = [
    {s:2,n:61263},{s:3,n:1095849},{s:4,n:5828033},{s:5,n:12703885},
    {s:6,n:12769140},{s:7,n:6138798},{s:8,n:1382079},{s:9,n:133143},
    {s:10,n:4385},{s:11,n:25},
  ];
  const W=480, H=220, PL=46, PR=12, PT=40, PB=50;
  const gW=W-PL-PR, gH=H-PT-PB;
  const max = 12769140;
  const bW  = gW / dist.length * 0.72;
  const gx  = i => PL + (i+0.5)*gW/dist.length;
  const gh  = n => (n/max)*gH;
  return (
    <svg viewBox={`0 0 ${W} ${H+32}`} className="w-full h-full"
         role="img" aria-label="Distribution of fully-covered makhraj scores across 40,116,600 subsets. Muqattaat bar at score 8 is highlighted.">
      <Defs/>
      <text x={W/2} y="13" fill="#E0B84A" fontSize="10" fontWeight="900" textAnchor="middle">
        How many of the 16 groups a half-alphabet fully covers
      </text>
      <text x={W/2} y="23" fill="#94ADC8" fontSize="8" textAnchor="middle">
        All 40,116,600 ways to choose 14 of 28 letters, each one counted
      </text>
      <line x1={PL} y1={PT}    x2={PL}    y2={PT+gH} stroke="#3A5A80" strokeWidth="1.5"/>
      <line x1={PL} y1={PT+gH} x2={PL+gW} y2={PT+gH} stroke="#3A5A80" strokeWidth="1.5"/>
      {[0,.25,.5,.75,1].map((v,i) => (
        <g key={i}>
          <line x1={PL} y1={PT+gH-v*gH} x2={PL+gW} y2={PT+gH-v*gH}
                stroke="#1E3450" strokeWidth="1" strokeDasharray="3,6"/>
          <text x={PL-4} y={PT+gH-v*gH+4} fill="#8FA9C4" fontSize="8" textAnchor="end">
            {v===0?'0':v===1?'12.8M':`${(v*12.8).toFixed(0)}M`}
          </text>
        </g>
      ))}
      {dist.map((d,i) => {
        const x  = gx(i) - bW/2;
        const h  = gh(d.n);
        const isM = d.s === 8;
        return (
          <g key={i}>
            <rect x={x} y={PT+gH-h} width={bW} height={h}
                  fill={isM ? '#34D399' : '#60A5FA'}
                  stroke={isM ? '#34D399' : '#3B82F6'}
                  strokeWidth={isM ? 2 : 0.8} rx="2" opacity={isM ? 1 : 0.6}
                  style={{filter: isM ? 'drop-shadow(0 0 6px #34D399)' : 'none'}}/>
            {isM && (
              <g>
                <polygon points={`${gx(i)-4},${PT+gH-h-14} ${gx(i)+4},${PT+gH-h-14} ${gx(i)},${PT+gH-h-8}`}
                         fill="#34D399"/>
                <rect x={gx(i)-34} y={PT+gH-h-30} width={68} height={13}
                      rx="3" fill="#1C2D48" stroke="#34D399" strokeWidth="1"/>
                <text x={gx(i)} y={PT+gH-h-21}
                      fill="#F4F8FC" fontSize="8" textAnchor="middle" fontWeight="700">
                  the 14 letters
                </text>
              </g>
            )}
            <text x={gx(i)} y={PT+gH+11} fill={isM?'#34D399':'#8FA9C4'}
                  fontSize={isM?9:8} textAnchor="middle" fontWeight={isM?'700':'400'}>{d.s}</text>
          </g>
        );
      })}
      <text x={PL+gW/2} y={PT+gH+23} fill="#94ADC8" fontSize="8" textAnchor="middle">
        groups fully covered
      </text>
      <rect x={PL+gW-150} y={PT-8} width={150} height={39} rx="4"
            fill="#1C2D48" stroke="#34D399" strokeWidth="1" strokeOpacity=".7"/>
      <text x={PL+gW-8} y={PT+5} fill="#F4F8FC" fontSize="8.5" textAnchor="end" fontWeight="700">
        Score 8: 1,382,079 subsets
      </text>
      <text x={PL+gW-8} y={PT+15} fill="#94ADC8" fontSize="8" textAnchor="end">
        137,553 score higher
      </text>
      <text x={PL+gW-8} y={PT+25} fill="#F4F8FC" fontSize="8" textAnchor="end" fontWeight="700">
        at least as high: 3.79% (1 in 26)
      </text>
    </svg>
  );
};

export const SymmetryViz = () => {
  const MUQ  = ['ا','ل','م','ص','ر','ك','ه','ي','ع','ط','س','ح','ق','ن'];
  const COMP = ['ب','ت','ث','ج','خ','د','ذ','ز','ش','ض','ظ','غ','ف','و'];
  return (
    <svg viewBox="0 0 320 232" className="w-full h-full"
         role="img" aria-label="A counting identity: groups fully covered by a set plus groups touched by the letters left out always make 16. The 14 letters score 8 and 12; the 14 left out score 4 and 8.">
      <Defs/>
      <text x="146" y="14" fill="#E0B84A" fontSize="11" fontWeight="900" textAnchor="middle">
        A counting identity, true of every subset
      </text>
      <text x="146" y="25" fill="#94ADC8" fontSize="8.5" textAnchor="middle">
        For any 14 letters S and the 14 left out, Sc:
      </text>
      <rect x="28" y="30" width="236" height="20" rx="5"
            fill="rgba(34,211,238,0.08)" stroke="#22D3EE" strokeWidth="1.2"/>
      <text x="146" y="44" fill="#22D3EE" fontSize="10" fontWeight="900" textAnchor="middle">
        fully_covered(S) + distinct(Sc) = 16 always
      </text>
      <rect x="8" y="56" width="130" height="104" rx="8"
            fill="rgba(52,211,153,0.05)" stroke="#34D399" strokeWidth="1.5"/>
      <text x="73" y="71" fill="#34D399" fontSize="9" fontWeight="900" textAnchor="middle">S = the 14 letters</text>
      <text x="73" y="87" fill="#34D399" fontSize="16" textAnchor="middle"
            style={{fontFamily:'"Amiri", serif'}}>
        {MUQ.slice(0,7).join(' ')}
      </text>
      <text x="73" y="103" fill="#34D399" fontSize="16" textAnchor="middle"
            style={{fontFamily:'"Amiri", serif'}}>
        {MUQ.slice(7).join(' ')}
      </text>
      <text x="73" y="119" fill="#34D399" fontSize="8.5" textAnchor="middle" fontWeight="700">fully_covered = 8</text>
      <text x="73" y="130" fill="#22D3EE" fontSize="8" textAnchor="middle">distinct reached = 12</text>
      <rect x="20" y="135" width="106" height="16" rx="4"
            fill="rgba(52,211,153,0.13)" stroke="#34D399" strokeWidth="1"/>
      <text x="73" y="147" fill="#34D399" fontSize="9" textAnchor="middle" fontWeight="700">composite = 20</text>
      <rect x="154" y="56" width="130" height="104" rx="8"
            fill="rgba(244,63,110,0.05)" stroke="#F43F6E" strokeWidth="1.5"/>
      <text x="219" y="71" fill="#F43F6E" fontSize="9" fontWeight="900" textAnchor="middle">Sc = the 14 left out</text>
      <text x="219" y="87" fill="#5A7A96" fontSize="16" textAnchor="middle"
            style={{fontFamily:'"Amiri", serif'}}>
        {COMP.slice(0,7).join(' ')}
      </text>
      <text x="219" y="103" fill="#5A7A96" fontSize="16" textAnchor="middle"
            style={{fontFamily:'"Amiri", serif'}}>
        {COMP.slice(7).join(' ')}
      </text>
      <text x="219" y="119" fill="#F43F6E" fontSize="8.5" textAnchor="middle" fontWeight="700">fully_covered = 4</text>
      <text x="219" y="130" fill="#22D3EE" fontSize="8" textAnchor="middle">distinct reached = 8</text>
      <rect x="166" y="135" width="106" height="16" rx="4"
            fill="rgba(244,63,110,0.13)" stroke="#F43F6E" strokeWidth="1"/>
      <text x="219" y="147" fill="#F43F6E" fontSize="9" textAnchor="middle" fontWeight="700">composite = 12</text>
      <text x="146" y="112" fill="#5A7A96" fontSize="24" textAnchor="middle" fontWeight="900">+</text>
      <line x1="28" y1="168" x2="264" y2="168" stroke="#3A5A80" strokeWidth="1"/>
      <rect x="82" y="173" width="128" height="22" rx="5"
            fill="rgba(224,184,74,0.1)" stroke="#E0B84A" strokeWidth="1.5"/>
      <text x="146" y="188" fill="#E0B84A" fontSize="12" textAnchor="middle" fontWeight="900">
        20 + 12 = 32 = 2 x 16
      </text>
      <text x="146" y="208" fill="#94ADC8" fontSize="8.5" textAnchor="middle">
        Holds for all 40,116,600 subsets, by definition
      </text>
      <text x="146" y="221" fill="#B6CBE0" fontSize="8" textAnchor="middle">
        A group lies wholly inside S or has a letter in Sc: never both
      </text>
    </svg>
  );
};
