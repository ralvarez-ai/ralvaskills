import { m } from 'motion/react';

import { useCanMotion } from '../../lib/motion';
import { cx } from './cx';

const DIGITS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] as const;

/**
 * Mechanical vertical-drum odometer for live integer counters.
 * Renders plain exact text during SSR and under `prefers-reduced-motion: reduce`.
 */
export function AnimatedNumber({ value, className }: { value: number; className?: string }) {
  const canMotion = useCanMotion();
  const text = String(value);

  if (!canMotion) {
    return (
      <span className={className} aria-hidden="true">
        {text}
      </span>
    );
  }

  const chars = text.split('');
  return (
    <span className={cx('odometer', className)} aria-hidden="true" data-value={text}>
      {chars.map((char, idx) => {
        const digit = Number(char);
        const slotKey = chars.length - idx;
        if (Number.isNaN(digit)) {
          return (
            <span key={`c-${slotKey}`} className="odometer__char">
              {char}
            </span>
          );
        }
        return (
          <span key={`d-${slotKey}`} className="odometer__slot">
            <m.span
              className="odometer__strip"
              initial={false}
              animate={{ y: `${-digit * 10}%` }}
              transition={{ type: 'spring', stiffness: 240, damping: 24, mass: 0.75 }}
            >
              {DIGITS.map((d) => (
                <span key={d} className="odometer__digit">
                  {d}
                </span>
              ))}
            </m.span>
          </span>
        );
      })}
    </span>
  );
}
