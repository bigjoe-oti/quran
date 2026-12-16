import React from 'react';
import { T } from '../constants/data';

export const Defs = () => (
  <defs>
    <linearGradient id="gGold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stopColor="#E7CF91"/>
      <stop offset="55%" stopColor="#D0B46D"/>
      <stop offset="100%" stopColor="#D0B46D"/>
    </linearGradient>
    <linearGradient id="gTealV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stopColor="#80D4E0" stopOpacity=".9"/>
      <stop offset="100%" stopColor="#80D4E0" stopOpacity=".03"/>
    </linearGradient>
    <linearGradient id="gRedV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stopColor="#D9717C" stopOpacity=".9"/>
      <stop offset="100%" stopColor="#D9717C" stopOpacity=".05"/>
    </linearGradient>
    <linearGradient id="gBlueV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stopColor="#6092CD" stopOpacity=".85"/>
      <stop offset="100%" stopColor="#6092CD" stopOpacity=".05"/>
    </linearGradient>
    <linearGradient id="gPurpleV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stopColor="#C895D5" stopOpacity=".8"/>
      <stop offset="100%" stopColor="#C895D5" stopOpacity=".04"/>
    </linearGradient>
    <linearGradient id="gAmberV" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stopColor="#E69F62" stopOpacity=".85"/>
      <stop offset="100%" stopColor="#E69F62" stopOpacity=".04"/>
    </linearGradient>
    <radialGradient id="gTealR" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#80D4E0" stopOpacity=".12"/>
      <stop offset="100%" stopColor="#80D4E0" stopOpacity="0"/>
    </radialGradient>
    <radialGradient id="gGoldR" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#D0B46D" stopOpacity=".20"/>
      <stop offset="100%" stopColor="#D0B46D" stopOpacity="0"/>
    </radialGradient>
    <radialGradient id="gBgR" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#1C3060" stopOpacity=".6"/>
      <stop offset="100%" stopColor="#0C1628" stopOpacity="0"/>
    </radialGradient>
    <pattern id="pGrid" x="0" y="0" width="22" height="22" patternUnits="userSpaceOnUse">
      <path d="M 22 0 L 0 0 0 22" fill="none" stroke="#1E3450" strokeWidth=".5"/>
    </pattern>
  </defs>
)
export default Defs;
