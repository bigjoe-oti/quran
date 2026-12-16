import React, { createContext, useContext, useState, useCallback } from 'react';
import { iso } from '../utils/math';

const TooltipContext = createContext();

export const useTooltip = () => useContext(TooltipContext);

export const TooltipProvider = ({ children }) => {
  const [tooltip, setTooltip] = useState({ visible: false, x: 0, y: 0, content: null });

  const showTooltip = useCallback((content, e) => {
    setTooltip({ visible: true, x: e.clientX, y: e.clientY, content: iso(content) });
  }, []);

  const moveTooltip = useCallback((e) => {
    setTooltip(prev => prev.visible ? { ...prev, x: e.clientX, y: e.clientY } : prev);
  }, []);

  const hideTooltip = useCallback(() => {
    setTooltip(prev => ({ ...prev, visible: false }));
  }, []);

  return (
    <TooltipContext.Provider value={{ showTooltip, moveTooltip, hideTooltip }}>
      {children}
      {tooltip.visible && tooltip.content && (
        <div
          id="global-tooltip"
          style={{
            position: 'fixed',
            left: tooltip.x > window.innerWidth - 300 ? undefined : tooltip.x + 15,
            right: tooltip.x > window.innerWidth - 300 ? window.innerWidth - tooltip.x + 15 : undefined,
            top: tooltip.y > window.innerHeight - 90 ? tooltip.y - 55 : tooltip.y + 15,
            maxWidth: 280,
            background: 'rgba(21, 32, 56, 0.85)',
            backdropFilter: 'blur(12px)',
            border: '1px solid rgba(208, 180, 109, 0.3)',
            borderRadius: '6px',
            padding: '8px 12px',
            color: '#E8EEF6',
            fontSize: '13px',
            fontWeight: '500',
            pointerEvents: 'none',
            zIndex: 9999,
            boxShadow: '0 4px 12px rgba(0,0,0,0.35)',
            transition: 'opacity 0.1s ease-in-out',
            fontFamily: '"Advent Pro", "Amiri", sans-serif'
          }}
        >
          {tooltip.content}
        </div>
      )}
    </TooltipContext.Provider>
  );
};
