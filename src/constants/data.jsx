// Shared tokens and data for the site. Figures counted from the text live in ./facts.js (generated).

export const T = {
  bg:      '#0C1628',   // deep sapphire (not black — warmer, readable)
  panel:   '#152038',   // panel surfaces — clearly lighter than bg
  card:    '#1C2D48',   // card interiors
  border:  '#2A4060',   // visible borders
  borderBr:'#3A5A80',   // bright borders / active highlights
  gold:    '#E0B84A',   // warm gold — more visible on sapphire
  goldLt:  '#F5D06A',   // highlight gold
  teal:    '#22D3EE',   // bright cyan-teal
  red:     '#F43F6E',   // rose-red
  blue:    '#60A5FA',   // sky blue
  purple:  '#C084FC',   // lavender
  green:   '#34D399',   // mint
  amber:   '#FBBF24',   // amber accent
  text:    '#F4F8FC',   // near-white with blue tint — very readable
  dim:     '#B6CBE0',   // readable medium text
  muted:   '#5A7A96',   // readable muted text
  grid:    '#1E3450',   // grid lines
  gridBr:  '#2A4A6A',   // bright grid lines
};
export const MUQSURAHS = [2,3,7,10,11,12,13,14,15,19,20,26,27,28,29,30,31,32,36,38,40,41,42,43,44,45,46,50,68];
export const HAMIN     = new Set([40,41,42,43,44,45,46]);
export const MUQLETT   = ['ا','ل','م','ص','ر','ك','ه','ي','ع','ط','س','ح','ق','ن'];

export const RING_GUIDE = [
  { ring:'Outer ring', color:T.gold,   title:'The 28 letters', desc:'The outer ring holds the alphabet in its usual order. Gold marks the 14 letters that open surahs: half the alphabet, one letter from each of 14 written shapes.', arabicDesc:'الحلقة الخارجية: حروف الهجاء الثمانية والعشرون بترتيبها. وبالذهبي الحروف الأربعة عشر التي تُفتتح بها السور: نصف الحروف، حرف واحد من كل رسم من 14 رسماً.' },
  { ring:'Bars', color:T.teal,   title:'How often each letter is written', desc:'Each bar is one letter\'s count in the whole text, drawn to scale. The 14 gold letters carry 75.25% of the 331,259 letters.', arabicDesc:'طول كل عمود هو عدد مرات ورود الحرف في المصحف كله. الحروف الأربعة عشر تشكّل 75.25% من 331,259 حرفاً.' },
  { ring:'Surah ring', color:T.blue,   title:'The 29 surahs', desc:'One mark for each surah that opens with letters, in the order of the Book. A gold dot means one of the first two words after the letters is a revelation word from the narrow list, carried over from the May audit (22 of 29). A gold ring means the wide list only (Surahs 19, 20, 42 and 68). A cross marks Surahs 3, 29 and 30, where neither list finds one. Blue: the seven حم surahs, 40 to 46.', arabicDesc:'علامة لكل سورة تُفتتح بالحروف، بترتيب المصحف. النقطة الذهبية تعني أن إحدى أول كلمتين بعد الحروف من ألفاظ الوحي في القائمة الضيقة المأخوذة من مراجعة مايو، وهي 22 من 29، والحلقة الذهبية تعني أنها من القائمة الواسعة فقط (مريم وطه والشورى والقلم)، وعلامة ✕ للسور 3 و29 و30، ولا يرد فيها لفظ من أيٍّ من القائمتين. الأزرق: الحواميم السبع.' },
  { ring:'Inside it', color:T.purple, title:'The 14 openers', desc:'Beside each surah mark, on the inside, is its opener. There are fourteen different openers, from one letter to five.', arabicDesc:'بجانب كل علامة من الداخل فاتحة السورة. الفواتح أربع عشرة فاتحة مختلفة، من حرف واحد إلى خمسة أحرف.' },
  { ring:'Centre', color:T.gold,   title:'The surah you pick', desc:'The centre shows the opener of the surah picked on the map. It starts on الم, the first opener in the Book (Surah 2), which opens six surahs: 2, 3, 29, 30, 31 and 32.', arabicDesc:'في الوسط فاتحة السورة المختارة من الخريطة. والبداية «الم»، أول فاتحة في المصحف في سورة البقرة، وتُفتتح بها ست سور.' },
];

// Verdict on each card. Glyph and label always travel with the colour.
export const VERDICTS = {
  NEW:        { label:'New count',       ar:'عدّ جديد',   glyph:'＋', color:T.teal },
  HOLDS:      { label:'Holds',           ar:'ثبتت',          glyph:'✓', color:T.green },
  CORRECTED:  { label:'Corrected',       ar:'صُحّحت',         glyph:'↻', color:T.amber },
  ARITHMETIC: { label:'Arithmetic only', ar:'حساب فقط',      glyph:'=', color:T.purple },
  WITHDRAWN:  { label:'Withdrawn',       ar:'سُحبت',          glyph:'✕', color:T.red },
  OPEN:       { label:'Open question',   ar:'مسألة مفتوحة',  glyph:'?', color:T.blue },
  MISS:       { label:'Found nothing',   ar:'لم يثبت',       glyph:'○', color:'#8FA9C4' },
  READING:    { label:'A reading',       ar:'رأي',           glyph:'◇', color:T.dim },
};

export const MAKHRAJ_DATA = [
  { id:'M01', name:'Jawf (Vowel Space)',    letters:['ا'],         muq:['ا'],         status:'FULL'    },
  { id:'M02', name:'Deep Throat',           letters:['ه'],         muq:['ه'],         status:'FULL'    },
  { id:'M03', name:'Mid Throat',            letters:['ع','ح'],     muq:['ع','ح'],     status:'FULL'    },
  { id:'M04', name:'Near Throat',           letters:['غ','خ'],     muq:[],            status:'ABSENT'  },
  { id:'M05', name:'Back Tongue Q',         letters:['ق'],         muq:['ق'],         status:'FULL'    },
  { id:'M06', name:'Back Tongue K',         letters:['ك'],         muq:['ك'],         status:'FULL'    },
  { id:'M07', name:'Mid Tongue',            letters:['ج','ش','ي'], muq:['ي'],         status:'PARTIAL' },
  { id:'M08', name:'Lateral',               letters:['ض'],         muq:[],            status:'ABSENT'  },
  { id:'M09', name:'Front Edge',            letters:['ل'],         muq:['ل'],         status:'FULL'    },
  { id:'M10', name:'Tip Nasal',             letters:['ن'],         muq:['ن'],         status:'FULL'    },
  { id:'M11', name:'Tip Rhotic',            letters:['ر'],         muq:['ر'],         status:'FULL'    },
  { id:'M12', name:'Tip + Teeth Base',      letters:['ط','د','ت'], muq:['ط'],         status:'PARTIAL' },
  { id:'M13', name:'Sibilants',             letters:['ص','ز','س'], muq:['ص','س'],     status:'PARTIAL' },
  { id:'M14', name:'Interdentals',          letters:['ظ','ذ','ث'], muq:[],            status:'ABSENT'  },
  { id:'M15', name:'Labio-dental',          letters:['ف'],         muq:[],            status:'ABSENT'  },
  { id:'M16', name:'Bilabial',              letters:['ب','م','و'], muq:['م'],         status:'PARTIAL' },
];

export const MK_STATUS_COL = { FULL:'#34D399', PARTIAL:'#E0B84A', ABSENT:'#F43F6E' };

// === FFT_DATA (hardcoded from spatial_fft.py execution) ===
export const FFT_DATA = [
  {letter:"ق", count:7034, prob:2.10, anomalies:1139, topPeriod:2.10, topZ:10.65, 
   peaks:[{period:2.10,z:10.65},{period:5.85,z:10.00},{period:3.74,z:9.65},{period:2.75,z:9.64},{period:2.14,z:9.53}],
   col:"#F43F6E"},
  {letter:"ن", count:27382, prob:8.16, anomalies:1152, topPeriod:335623, topZ:16.97,
   peaks:[{period:335623,z:16.97},{period:3.89,z:12.80},{period:11573,z:12.45},{period:30511,z:11.84},{period:3.49,z:10.67}],
   col:"#60A5FA"},
  {letter:"ص", count:2072, prob:0.62, anomalies:1100, topPeriod:4.53, topZ:11.12,
   peaks:[{period:4.53,z:11.12},{period:4936,z:11.06},{period:2.20,z:10.81},{period:2.53,z:10.19},{period:2.21,z:9.92}],
   col:"#C084FC"},
  {letter:"م", count:27071, prob:8.07, anomalies:1134, topPeriod:8605.72, topZ:12.83,
   peaks:[{period:8606,z:12.83},{period:2.67,z:12.68},{period:2.69,z:11.20},{period:4.27,z:10.84},{period:7.19,z:10.70}],
   col:"#34D399"},
];
