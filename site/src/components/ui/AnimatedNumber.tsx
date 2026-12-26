import { useMotionValue, useSpring } from 'motion/react';
import { useEffect, useRef } from 'react';

import { useCanMotion } from '../../lib/motion';

/**
 * Spring-interpolated integer counter that writes directly to the DOM node to
 * avoid React re-renders while keeping SSR and reduced-motion output exact.
 */
export function AnimatedNumber({ value, className }: { value: number; className?: string }) {
  const spanRef = useRef<HTMLSpanElement>(null);
  const canMotion = useCanMotion();
  const raw = useMotionValue(value);
  const spring = useSpring(raw, { stiffness: 260, damping: 28, mass: 0.7 });

  useEffect(() => {
    if (!canMotion) {
      if (spanRef.current) spanRef.current.textContent = String(value);
      raw.jump(value);
      return;
    }
    raw.set(value);
  }, [canMotion, raw, value]);

  useEffect(() => {
    return spring.on('change', (latest) => {
      if (spanRef.current) spanRef.current.textContent = String(Math.round(latest));
    });
  }, [spring]);

  return (
    <span ref={spanRef} className={className} aria-hidden="true">
      {value}
    </span>
  );
}
