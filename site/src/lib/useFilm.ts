import { useCallback, useEffect, useRef, useState } from 'react';

import { motionAllowed } from './useMotion';

export type FilmState = 'done' | 'playing' | 'paused';

export interface Step {
  at: number;
  dur?: number;
  fn: (p: number) => void;
  /** Last progress applied, so a step runs only when it changes. */
  _p?: number;
}

export interface TimelinePhase {
  id: number;
  at: number;
}

export interface Timeline {
  total: number;
  steps: Step[];
  phases?: TimelinePhase[];
  /** Start state: hide the steps, reset the copy. */
  reset: () => void;
  /** Final state: the plain HTML the page ships. */
  end: () => void;
}

interface FilmControls {
  play: () => void;
  pause: () => void;
  jumpTo: (ms: number) => void;
  complete: () => void;
  replay: () => void;
}

/**
 * The film engine: a pausable, scrubbable timeline that plays once when the
 * figure is 30 % visible. It mutates classes on the DOM the section already
 * rendered, and the final state is always the markup, so JS-off and reduced
 * motion see the answer.
 */
export function useFilm(
  rootRef: React.RefObject<HTMLElement | null>,
  ctlRef: React.RefObject<HTMLButtonElement | null>,
  build: () => Timeline | null,
  timelineKey = '',
) {
  const [state, setState] = useState<FilmState>('done');
  const [phase, setPhase] = useState<number>(0);
  const controlsRef = useRef<FilmControls>({
    play: () => {},
    pause: () => {},
    jumpTo: () => {},
    complete: () => {},
    replay: () => {},
  });
  const buildRef = useRef(build);
  buildRef.current = build;
  const prevKeyRef = useRef(timelineKey);

  useEffect(() => {
    const root = rootRef.current;
    const ctl = ctlRef.current;
    if (!root || !ctl) return;
    const timeline = buildRef.current();
    if (!timeline) return;

    const keyChanged = prevKeyRef.current !== timelineKey;
    prevKeyRef.current = timelineKey;

    let t = 0;
    let last = 0;
    let raf = 0;
    let playing = false;
    let started = false;
    let done = false;
    let currentPhase = 0;

    const updatePhase = (next: number) => {
      if (currentPhase !== next) {
        currentPhase = next;
        setPhase(next);
      }
    };

    const resolvePhase = (ms: number) => {
      if (!timeline.phases?.length) return 0;
      let matched = 0;
      for (const p of timeline.phases) {
        if (ms >= p.at) matched = p.id;
      }
      return matched;
    };

    const paint = () => ctl.style.setProperty('--p', String(Math.min(1, t / timeline.total)));

    const apply = () => {
      for (const step of timeline.steps) {
        if (t < step.at) continue;
        const p = step.dur ? Math.min(1, (t - step.at) / step.dur) : 1;
        if (step._p !== p) {
          step._p = p;
          step.fn(p);
        }
      }
      paint();
      updatePhase(resolvePhase(t));
    };

    const reset = () => {
      t = 0;
      done = false;
      started = true;
      ctl.style.setProperty('--p', '0');
      timeline.steps.forEach((s) => {
        s._p = undefined;
      });
      root.classList.add('is-filming');
      timeline.reset();
      updatePhase(resolvePhase(0));
    };

    const finish = () => {
      playing = false;
      done = true;
      started = true;
      t = timeline.total;
      cancelAnimationFrame(raf);
      timeline.steps.forEach((s) => {
        if (s._p !== 1) {
          s._p = 1;
          s.fn(1);
        }
      });
      timeline.end();
      root.classList.remove('is-filming');
      ctl.style.setProperty('--p', '1');
      updatePhase(0);
      setState('done');
    };

    const frame = (now: number) => {
      if (!playing) return;
      t += Math.min(64, now - last);
      last = now;
      apply();
      if (t >= timeline.total) {
        finish();
        return;
      }
      raf = requestAnimationFrame(frame);
    };

    const play = () => {
      if (!started || done) reset();
      playing = true;
      last = performance.now();
      setState('playing');
      raf = requestAnimationFrame(frame);
    };

    const pause = () => {
      playing = false;
      cancelAnimationFrame(raf);
      setState('paused');
    };

    const jumpTo = (ms: number) => {
      playing = false;
      cancelAnimationFrame(raf);
      const clamped = Math.max(0, Math.min(timeline.total, ms));
      if (clamped >= timeline.total) {
        finish();
        return;
      }
      reset();
      t = clamped;
      apply();
      setState('paused');
    };

    const replay = () => {
      if (!motionAllowed()) {
        finish();
        return;
      }
      started = false;
      play();
    };

    controlsRef.current = { play, pause, jumpTo, complete: finish, replay };

    const onVisibility = () => {
      if (document.hidden && playing) pause();
    };
    document.addEventListener('visibilitychange', onVisibility);

    let io: IntersectionObserver | undefined;
    if (keyChanged) {
      if (!motionAllowed()) {
        finish();
      } else {
        const rect = root.getBoundingClientRect();
        const inView = rect.top < window.innerHeight * 0.92 && rect.bottom > window.innerHeight * 0.08;
        if (inView) {
          replay();
        } else {
          // Off-screen stack swap: keep settled markup visible until scrolled into view.
          revealAll(root);
          root.classList.remove('is-filming');
          ctl.style.setProperty('--p', '1');
          updatePhase(0);
          setState('done');
          if ('IntersectionObserver' in window) {
            io = new IntersectionObserver(
              (entries) => {
                if (entries[0]?.isIntersecting && !started) {
                  io?.disconnect();
                  play();
                }
              },
              { threshold: 0.3 },
            );
            io.observe(root);
          }
        }
      }
    } else if (motionAllowed() && 'IntersectionObserver' in window) {
      io = new IntersectionObserver(
        (entries) => {
          if (entries[0]?.isIntersecting && !started) {
            io?.disconnect();
            play();
          }
        },
        { threshold: 0.3 },
      );
      io.observe(root);
    }

    return () => {
      playing = false;
      cancelAnimationFrame(raf);
      io?.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [rootRef, ctlRef, timelineKey]);

  const toggle = useCallback(() => {
    if (state === 'playing') controlsRef.current.pause();
    else controlsRef.current.play();
  }, [state]);

  const jumpTo = useCallback((ms: number) => {
    controlsRef.current.jumpTo(ms);
  }, []);

  const complete = useCallback(() => {
    controlsRef.current.complete();
  }, []);

  const replay = useCallback(() => {
    controlsRef.current.replay();
  }, []);

  return { state, toggle, phase, jumpTo, complete, replay };
}

/** Film helpers that work on the rendered figure. */
export function show(root: HTMLElement, key: string) {
  root.querySelectorAll(`[data-f="${key}"]`).forEach((el) => {
    el.classList.remove('is-hidden');
  });
}

export function hideAll(root: HTMLElement) {
  root.querySelectorAll('[data-f]').forEach((el) => {
    el.classList.add('is-hidden');
  });
}

export function revealAll(root: HTMLElement) {
  root.querySelectorAll('.is-hidden').forEach((el) => {
    el.classList.remove('is-hidden');
  });
  root.querySelectorAll<HTMLElement>('[data-t]').forEach((el) => {
    el.textContent = el.dataset.t ?? '';
    el.classList.remove('is-typing');
  });
}

export function type(el: HTMLElement | null, p: number) {
  if (!el) return;
  const full = el.dataset.t ?? '';
  el.textContent = full.slice(0, Math.round(full.length * p));
  el.classList.toggle('is-typing', p < 1);
}
