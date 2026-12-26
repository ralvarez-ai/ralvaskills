import { useEffect } from 'react';

import { motionAllowed } from './useMotion';

export {
  SPRING_SMOOTH,
  SPRING_SNAPPY,
  useCanMotion,
  useMounted,
  withViewTransition,
} from '@ralvarez-ts/ui-landing/motion';

/** Shared spring and easing curves for tactile, architectural motion. */
export const SPRING_GENTLE = { type: 'spring', stiffness: 180, damping: 26, mass: 1 } as const;
export const EASE_OUT = [0.16, 1, 0.3, 1] as const;

/** Track fine-pointer coordinates inside a container into `--mx` / `--my` (%). */
export function usePointerSpotlight(ref: React.RefObject<HTMLElement | null>) {
  useEffect(() => {
    const el = ref.current;
    if (!el || !motionAllowed() || !window.matchMedia('(pointer: fine)').matches) return;

    let rect = el.getBoundingClientRect();
    const ro = new ResizeObserver(() => {
      rect = el.getBoundingClientRect();
    });
    ro.observe(el);

    const onMove = (e: PointerEvent) => {
      if (rect.width <= 0 || rect.height <= 0) return;
      const x = ((e.clientX - rect.left) / rect.width) * 100;
      const y = ((e.clientY - rect.top) / rect.height) * 100;
      el.style.setProperty('--mx', `${x.toFixed(2)}%`);
      el.style.setProperty('--my', `${y.toFixed(2)}%`);
    };

    const onEnter = () => {
      rect = el.getBoundingClientRect();
      el.dataset.spot = 'on';
    };

    const onLeave = () => {
      el.dataset.spot = 'off';
    };

    el.addEventListener('pointerenter', onEnter, { passive: true });
    el.addEventListener('pointermove', onMove, { passive: true });
    el.addEventListener('pointerleave', onLeave, { passive: true });

    return () => {
      ro.disconnect();
      el.removeEventListener('pointerenter', onEnter);
      el.removeEventListener('pointermove', onMove);
      el.removeEventListener('pointerleave', onLeave);
    };
  }, [ref]);
}

/**
 * Track fine-pointer coordinates into `--sx` / `--sy` (%) for a specular rim
 * highlight and optional subtle 3D perspective tilt (`--rx` / `--ry` deg).
 */
export function useSpecularSurface(ref: React.RefObject<HTMLElement | null>, options?: { maxTilt?: number }) {
  const maxTilt = options?.maxTilt ?? 0;

  useEffect(() => {
    const el = ref.current;
    if (!el || !motionAllowed() || !window.matchMedia('(pointer: fine)').matches) return;

    let rect = el.getBoundingClientRect();
    let raf = 0;
    let nextX = 50;
    let nextY = 50;
    const ro = new ResizeObserver(() => {
      rect = el.getBoundingClientRect();
    });
    ro.observe(el);

    const flush = () => {
      raf = 0;
      el.style.setProperty('--sx', `${nextX.toFixed(2)}%`);
      el.style.setProperty('--sy', `${nextY.toFixed(2)}%`);
      if (maxTilt > 0) {
        const rx = ((50 - nextY) / 50) * maxTilt;
        const ry = ((nextX - 50) / 50) * maxTilt;
        el.style.setProperty('--rx', `${rx.toFixed(2)}deg`);
        el.style.setProperty('--ry', `${ry.toFixed(2)}deg`);
      }
    };

    const onMove = (e: PointerEvent) => {
      if (rect.width <= 0 || rect.height <= 0) return;
      nextX = Math.max(0, Math.min(100, ((e.clientX - rect.left) / rect.width) * 100));
      nextY = Math.max(0, Math.min(100, ((e.clientY - rect.top) / rect.height) * 100));
      if (!raf) raf = requestAnimationFrame(flush);
    };

    const onEnter = () => {
      rect = el.getBoundingClientRect();
      el.dataset.specular = 'on';
    };

    const onLeave = () => {
      el.dataset.specular = 'off';
      if (maxTilt > 0) {
        el.style.setProperty('--rx', '0deg');
        el.style.setProperty('--ry', '0deg');
      }
    };

    el.addEventListener('pointerenter', onEnter, { passive: true });
    el.addEventListener('pointermove', onMove, { passive: true });
    el.addEventListener('pointerleave', onLeave, { passive: true });

    return () => {
      if (raf) cancelAnimationFrame(raf);
      ro.disconnect();
      el.removeEventListener('pointerenter', onEnter);
      el.removeEventListener('pointermove', onMove);
      el.removeEventListener('pointerleave', onLeave);
    };
  }, [ref, maxTilt]);
}
