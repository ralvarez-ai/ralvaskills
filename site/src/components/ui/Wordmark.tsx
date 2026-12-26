import type { CSSProperties } from 'react';
import { useEffect, useRef, useState } from 'react';

import { motionAllowed } from '../../lib/useMotion';

const ROWS = [
  '██████╗  ███████╗ ██╗  ██╗',
  '██╔══██╗ ██╔════╝ ██║ ██╔╝',
  '██████╔╝ ███████╗ █████╔╝',
  '██╔══██╗ ╚════██║ ██╔═██╗',
  '██║  ██║ ███████║ ██║  ██╗',
  '╚═╝  ╚═╝ ╚══════╝ ╚═╝  ╚═╝',
];

/** The real rsk banner wordmark: staggered row cascade on scroll into view. */
export function Wordmark() {
  const ref = useRef<SVGSVGElement>(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el || !motionAllowed() || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries[0]?.isIntersecting) {
          setVisible(true);
          io.disconnect();
        }
      },
      { threshold: 0.2 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <svg
      ref={ref}
      className={`wordmark${visible ? ' is-visible' : ''}`}
      viewBox="0 -16 312 134"
      role="img"
      aria-label="rsk"
    >
      {ROWS.map((row, i) => (
        <text
          key={row}
          className={`wordmark__row wordmark__row-${i}`}
          style={{ '--r': i } as CSSProperties}
          x={0}
          y={i * 22}
          fontFamily="DejaVu Sans Mono,Menlo,Consolas,monospace"
          fontSize={20}
          textLength={row.trimEnd().length * 12}
          lengthAdjust="spacingAndGlyphs"
          xmlSpace="preserve"
        >
          {row.trimEnd()}
        </text>
      ))}
    </svg>
  );
}
