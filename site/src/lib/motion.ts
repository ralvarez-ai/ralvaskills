import { useEffect, useState } from 'react';
import { flushSync } from 'react-dom';

import { motionAllowed } from './useMotion';

/** Shared spring and easing curves for tactile, architectural motion. */
export const SPRING_SNAPPY = { type: 'spring', stiffness: 460, damping: 34, mass: 0.8 } as const;
export const SPRING_SMOOTH = { type: 'spring', stiffness: 280, damping: 28, mass: 0.9 } as const;
export const SPRING_GENTLE = { type: 'spring', stiffness: 180, damping: 26, mass: 1 } as const;
export const EASE_OUT = [0.16, 1, 0.3, 1] as const;

/** False during SSR and hydration so dynamic client-only motion never mismatches. */
export function useMounted(): boolean {
  const [mounted, setMounted] = useState(false);
  useEffect(() => {
    setMounted(true);
  }, []);
  return mounted;
}

/** True only on the client when the boot script allowed motion. */
export function useCanMotion(): boolean {
  const mounted = useMounted();
  const [allowed, setAllowed] = useState(false);
  useEffect(() => {
    if (mounted) setAllowed(motionAllowed());
  }, [mounted]);
  return allowed;
}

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

/**
 * Scope a View Transition with `html[data-vt="<vtTag>"]` so local reflows do not
 * interfere with the root circular theme wipe.
 */
export function withViewTransition(vtTag: string, update: () => void) {
  if (!motionAllowed() || typeof document.startViewTransition !== 'function') {
    update();
    return;
  }
  const root = document.documentElement;
  root.dataset.vt = vtTag;
  const transition = document.startViewTransition(() => {
    flushSync(update);
  });
  transition.finished
    .catch(() => {
      // A skipped or interrupted transition leaves the updated DOM in place.
    })
    .finally(() => {
      if (root.dataset.vt === vtTag) delete root.dataset.vt;
    });
}
