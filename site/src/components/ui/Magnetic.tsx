import { m, useMotionValue, useSpring } from 'motion/react';
import type { ReactNode } from 'react';
import { useRef } from 'react';

import { SPRING_SNAPPY, useCanMotion } from '../../lib/motion';

/**
 * Subtle spring cursor pull for primary CTAs on fine pointers.
 * Wraps the child without altering its own styles or transitions.
 */
export function Magnetic({ children, strength = 4 }: { children: ReactNode; strength?: number }) {
  const canMotion = useCanMotion();
  const ref = useRef<HTMLSpanElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const sx = useSpring(x, SPRING_SNAPPY);
  const sy = useSpring(y, SPRING_SNAPPY);

  const onMove = (e: React.PointerEvent<HTMLSpanElement>) => {
    if (!canMotion || !window.matchMedia('(pointer: fine)').matches) return;
    const el = ref.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const dx = (e.clientX - (rect.left + rect.width / 2)) / (rect.width / 2);
    const dy = (e.clientY - (rect.top + rect.height / 2)) / (rect.height / 2);
    x.set(Math.max(-strength, Math.min(strength, dx * strength)));
    y.set(Math.max(-strength, Math.min(strength, dy * strength)));
  };

  const onLeave = () => {
    x.set(0);
    y.set(0);
  };

  if (!canMotion) return <>{children}</>;

  return (
    <m.span ref={ref} className="magnetic" style={{ x: sx, y: sy }} onPointerMove={onMove} onPointerLeave={onLeave}>
      {children}
    </m.span>
  );
}
