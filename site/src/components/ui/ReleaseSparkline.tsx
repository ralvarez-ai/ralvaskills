import { useEffect, useId, useMemo, useRef, useState } from 'react';

import { data } from '../../data/types';
import { useCanMotion } from '../../lib/motion';

const SVG_W = 640;
const SVG_H = 60;
const PAD_TOP = 8;
const PAD_BOTTOM = 4;

/** Smooth quadratic curve path passing through each weekly data point. */
function buildCurvePaths(points: { x: number; y: number }[]): { line: string; area: string } {
  const first = points[0];
  const last = points[points.length - 1];
  if (!first || !last) return { line: '', area: '' };
  if (points.length === 1) {
    const line = `M 0 ${first.y.toFixed(1)} L ${SVG_W} ${first.y.toFixed(1)}`;
    return { line, area: `${line} L ${SVG_W} ${SVG_H} L 0 ${SVG_H} Z` };
  }

  let line = `M ${first.x.toFixed(1)} ${first.y.toFixed(1)}`;
  for (let i = 0; i < points.length - 1; i += 1) {
    const cur = points[i];
    const next = points[i + 1];
    if (!cur || !next) continue;
    const midX = (cur.x + next.x) / 2;
    const midY = (cur.y + next.y) / 2;
    if (i === 0) {
      line += ` Q ${cur.x.toFixed(1)} ${cur.y.toFixed(1)}, ${midX.toFixed(1)} ${midY.toFixed(1)}`;
    } else {
      line += ` T ${midX.toFixed(1)} ${midY.toFixed(1)}`;
    }
  }
  line += ` T ${last.x.toFixed(1)} ${last.y.toFixed(1)}`;
  const area = `${line} L ${last.x.toFixed(1)} ${SVG_H} L ${first.x.toFixed(1)} ${SVG_H} Z`;
  return { line, area };
}

/** Interactive 32-week release cadence area + bar waveform drawn from `catalog.json`. */
export function ReleaseSparkline() {
  const canMotion = useCanMotion();
  const gradId = useId();
  const ref = useRef<HTMLFieldSetElement>(null);
  const [entered, setEntered] = useState(false);
  const lastIdx = Math.max(0, data.hist.length - 1);
  const [activeIdx, setActiveIdx] = useState<number>(lastIdx);

  const max = useMemo(() => Math.max(1, ...data.hist.map(([, count]) => count)), []);
  const points = useMemo(() => {
    const count = data.hist.length;
    const usableH = SVG_H - PAD_TOP - PAD_BOTTOM;
    return data.hist.map(([, val], idx) => {
      const xPct = count <= 1 ? 50 : ((idx + 0.5) / count) * 100;
      const ratio = val / max;
      const y = SVG_H - PAD_BOTTOM - ratio * usableH;
      return {
        x: (xPct / 100) * SVG_W,
        y,
        xPct,
        yPct: ((SVG_H - y) / SVG_H) * 100,
      };
    });
  }, [max]);

  const { line, area } = useMemo(() => buildCurvePaths(points), [points]);
  const active = data.hist[activeIdx] ?? data.hist[lastIdx];
  const activePoint = points[activeIdx] ?? points[lastIdx];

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

      <div className="release-sparkline__chart">
        <svg
          className="release-sparkline__svg"
          viewBox={`0 0 ${SVG_W} ${SVG_H}`}
          preserveAspectRatio="none"
          focusable="false"
          aria-hidden="true"
        >
          <defs>
            <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="var(--text-accent)" stopOpacity="0.28" />
              <stop offset="100%" stopColor="var(--text-accent)" stopOpacity="0.02" />
            </linearGradient>
          </defs>
          <path className="release-sparkline__area" d={area} fill={`url(#${gradId})`} />
          <path className="release-sparkline__line" d={line} pathLength={1} />
        </svg>

        {activePoint ? (
          <>
            <span
              className="release-sparkline__crosshair"
              aria-hidden="true"
              style={{ left: `${activePoint.xPct}%` }}
            />
            <span
              className="release-sparkline__dot"
              aria-hidden="true"
              style={{ left: `${activePoint.xPct}%`, bottom: `${activePoint.yPct}%` }}
            />
          </>
        ) : null}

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
      </div>
    </fieldset>
  );
}
