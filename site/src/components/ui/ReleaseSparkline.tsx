import { useEffect, useRef, useState } from 'react';

import { data } from '../../data/types';
import { useCanMotion } from '../../lib/motion';

/** Interactive 32-week release cadence strip drawn from `catalog.json`. */
export function ReleaseSparkline() {
  const canMotion = useCanMotion();
  const ref = useRef<HTMLFieldSetElement>(null);
  const [entered, setEntered] = useState(false);
  const lastIdx = Math.max(0, data.hist.length - 1);
  const [activeIdx, setActiveIdx] = useState<number>(lastIdx);

  const max = Math.max(1, ...data.hist.map(([, count]) => count));
  const active = data.hist[activeIdx] ?? data.hist[lastIdx];

  useEffect(() => {
    const el = ref.current;
    if (!el || !canMotion || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries[0]?.isIntersecting) {
          setEntered(true);
          io.disconnect();
        }
      },
      { threshold: 0.25 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [canMotion]);

  return (
    <fieldset
      ref={ref}
      className={`release-sparkline${canMotion ? ' is-animated' : ''}${entered ? ' is-entered' : ''}`}
      aria-label={`Weekly releases since ${data.first}, ${data.releases} total`}
    >
      <div className="release-sparkline__meta">
        <span className="release-sparkline__total">
          <b>{data.releases}</b> releases · {data.hist.length} weeks since {data.first}
        </span>
        <div className="release-sparkline__controls">
          {active ? (
            <span className="release-sparkline__readout" aria-live="polite">
              {active[0]}: <b>{active[1]}</b> {active[1] === 1 ? 'release' : 'releases'}
            </span>
          ) : null}
          <input
            type="range"
            className="release-sparkline__range"
            min={0}
            max={lastIdx}
            step={1}
            value={activeIdx}
            aria-label="Inspect release week"
            onChange={(e) => setActiveIdx(Number(e.target.value))}
          />
        </div>
      </div>
      <div className="release-sparkline__bars">
        {data.hist.map(([week, count], idx) => {
          const ratio = Math.max(0.08, count / max);
          const isCurrent = idx === activeIdx;
          return (
            <div
              key={week}
              className={`release-sparkline__bar${isCurrent ? ' is-active' : ''}`}
              aria-hidden="true"
              onPointerEnter={() => setActiveIdx(idx)}
              style={
                {
                  '--h': String(ratio),
                  '--d': `${Math.min(idx * 9, 280)}ms`,
                } as React.CSSProperties
              }
            >
              <span className="release-sparkline__fill" />
            </div>
          );
        })}
      </div>
    </fieldset>
  );
}
