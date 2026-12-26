import { useEffect, useState } from 'react';

import { useCanMotion } from '../../lib/motion';

export type WireTone = 'accent' | 'ok' | 'human';

export interface WireSegment {
  id: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  tone?: WireTone;
  active?: boolean;
  pulse?: boolean;
}

/**
 * Measure a horizontal cubic Bezier wire between two elements inside `container`.
 * Returns `null` when the elements are stacked rather than side-by-side.
 */
export function measureWire(
  container: HTMLElement,
  fromEl: Element | null,
  toEl: Element | null,
  id: string,
  options?: { tone?: WireTone; active?: boolean; pulse?: boolean; minGap?: number },
): WireSegment | null {
  if (!fromEl || !toEl) return null;
  const cRect = container.getBoundingClientRect();
  const aRect = fromEl.getBoundingClientRect();
  const bRect = toEl.getBoundingClientRect();
  const minGap = options?.minGap ?? 10;
  if (bRect.left - aRect.right < minGap) return null;

  return {
    id,
    x1: aRect.right - cRect.left,
    y1: aRect.top - cRect.top + aRect.height / 2,
    x2: bRect.left - cRect.left,
    y2: bRect.top - cRect.top + bRect.height / 2,
    tone: options?.tone ?? 'accent',
    active: options?.active ?? true,
    pulse: options?.pulse ?? true,
  };
}

function buildCubicPath(seg: WireSegment): string {
  const dx = Math.max(24, (seg.x2 - seg.x1) * 0.52);
  return `M ${seg.x1.toFixed(1)} ${seg.y1.toFixed(1)} C ${(seg.x1 + dx).toFixed(1)} ${seg.y1.toFixed(1)}, ${(seg.x2 - dx).toFixed(1)} ${seg.y2.toFixed(1)}, ${seg.x2.toFixed(1)} ${seg.y2.toFixed(1)}`;
}

/**
 * Pixel-accurate SVG Bezier wire overlay placed inside a `position: relative`
 * split container. Draws passive resting links and glowing animated active links.
 */
export function BezierWireOverlay({
  containerRef,
  segments,
  className,
}: {
  containerRef: React.RefObject<HTMLElement | null>;
  segments: WireSegment[];
  className?: string;
}) {
  const canMotion = useCanMotion();
  const [size, setSize] = useState({ width: 0, height: 0 });

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const sync = () => {
      setSize({ width: el.clientWidth, height: el.clientHeight });
    };
    sync();
    const ro = new ResizeObserver(sync);
    ro.observe(el);
    return () => ro.disconnect();
  }, [containerRef]);

  if (size.width <= 0 || size.height <= 0 || segments.length === 0) return null;

  return (
    <svg
      className={className ? `bezier-wire ${className}` : 'bezier-wire'}
      viewBox={`0 0 ${size.width} ${size.height}`}
      width={size.width}
      height={size.height}
      focusable="false"
      aria-hidden="true"
    >
      {segments.map((seg) => {
        const d = buildCubicPath(seg);
        const isActive = seg.active !== false;
        const tone = seg.tone ?? 'accent';
        return (
          <g key={seg.id} className={`bezier-wire__group${isActive ? ' is-active' : ' is-idle'}`} data-tone={tone}>
            {isActive ? <path className="bezier-wire__glow" d={d} /> : null}
            <path className={`bezier-wire__path${isActive ? ' is-active' : ''}`} d={d} pathLength={1} />
            {isActive ? (
              <>
                <circle className="bezier-wire__node" cx={seg.x1} cy={seg.y1} r="3" />
                <circle className="bezier-wire__node" cx={seg.x2} cy={seg.y2} r="3" />
                {canMotion && seg.pulse !== false ? (
                  <circle className="bezier-wire__pulse" r="3.2">
                    <animateMotion dur="1.35s" repeatCount="indefinite" path={d} />
                  </circle>
                ) : null}
              </>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
}
