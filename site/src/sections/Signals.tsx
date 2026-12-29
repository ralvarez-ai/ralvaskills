import { useCallback, useEffect, useMemo, useRef, useState } from 'react';

import { BezierWireOverlay, CodeRegion, Eyebrow, measureWire, Section, Tag, type WireSegment } from '../components/ui';
import { profile, signals } from '../data/facts';
import { useCanMotion } from '../lib/motion';

const HITS: Set<string> = new Set(profile.signals.map((s) => s.kind));
const JSON_LINES = JSON.stringify(profile, null, 1).split('\n');

/** Map each matched signal kind to the JSON lines in `candidates` and `signals`. */
function findMatchingLines(kind: string | null): { lit: Set<number>; anchors: number[] } {
  const lit = new Set<number>();
  const anchors: number[] = [];
  if (!kind || !HITS.has(kind)) return { lit, anchors };

  const candidate = profile.candidates.find((c) => c.because.includes(kind));
  let inBlock = false;
  let blockStart = -1;
  let blockText = '';

  for (let i = 0; i < JSON_LINES.length; i += 1) {
    const line = JSON_LINES[i] ?? '';
    if (line.trim() === '{' && i > 0) {
      inBlock = true;
      blockStart = i;
      blockText = line;
      continue;
    }
    if (inBlock) {
      blockText += `\n${line}`;
      if (line.trim().startsWith('}')) {
        const matchesSignal = blockText.includes(`"kind": "${kind}"`);
        const matchesCandidate = candidate ? blockText.includes(`"skill": "${candidate.skill}"`) : false;
        if (matchesSignal || matchesCandidate) {
          anchors.push(Math.round((blockStart + i) / 2));
          for (let j = blockStart; j <= i; j += 1) lit.add(j);
        }
        inBlock = false;
        blockStart = -1;
        blockText = '';
      }
    }
  }
  return { lit, anchors };
}

export function Signals() {
  const canMotion = useCanMotion();
  const splitRef = useRef<HTMLDivElement>(null);
  const tableRef = useRef<HTMLTableElement>(null);
  const [scanning, setScanning] = useState(false);
  const [selectedSignal, setSelectedSignal] = useState<string | null>(null);
  const [hoveredSignal, setHoveredSignal] = useState<string | null>(null);
  const [wires, setWires] = useState<WireSegment[]>([]);
  const activeSignal = hoveredSignal ?? selectedSignal;

  useEffect(() => {
    const el = tableRef.current;
    if (!el || !canMotion || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries[0]?.isIntersecting) {
          setScanning(true);
          io.disconnect();
        }
      },
      { threshold: 0.25 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [canMotion]);

  const { lit: litLines, anchors } = useMemo(() => findMatchingLines(activeSignal), [activeSignal]);
  const activeRow = signals.find((s) => s.kind === activeSignal);
  const activeHit = activeSignal ? profile.signals.find((s) => s.kind === activeSignal) : undefined;
  const activeCandidate = activeSignal ? profile.candidates.find((c) => c.because.includes(activeSignal)) : undefined;

  const recomputeWires = useCallback(() => {
    const container = splitRef.current;
    if (!container || !activeSignal || anchors.length === 0) {
      setWires([]);
      return;
    }
    const rowEl = container.querySelector(`[data-signal-row="${activeSignal}"]`);
    const next: WireSegment[] = [];
    for (let i = 0; i < anchors.length; i += 1) {
      const lineIdx = anchors[i];
      if (lineIdx === undefined) continue;
      const lineEl = container.querySelector(`[data-json-line="${lineIdx}"]`);
      const seg = measureWire(container, rowEl, lineEl, `sig-${activeSignal}-${lineIdx}`, {
        tone: i === 0 ? 'accent' : 'ok',
        active: true,
        pulse: true,
      });
      if (seg) next.push(seg);
    }
    setWires(next);
  }, [activeSignal, anchors]);

  useEffect(() => {
    recomputeWires();
    const container = splitRef.current;
    if (!container) return;
    const ro = new ResizeObserver(recomputeWires);
    ro.observe(container);
    window.addEventListener('resize', recomputeWires, { passive: true });
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', recomputeWires);
    };
  }, [recomputeWires]);

  return (
    <Section id="profile" labelledBy="c-sig-h">
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <Eyebrow>From internal/mcp/signals.go</Eyebrow>
        <h2 id="c-sig-h" className="reveal">
          What <code>project_profile</code> looks for.
        </h2>
        <div ref={splitRef} className="split split--wired">
          <BezierWireOverlay containerRef={splitRef} segments={wires} />
          <div className="reveal">
            <table ref={tableRef} className={`signal-table${scanning ? ' is-scanning' : ''}`}>
              <caption className="sr-only">Signals, the files that prove them, and the skills proposed</caption>
              <thead>
                <tr>
                  <th scope="col">Signal</th>
                  <th scope="col">Proved by</th>
                  <th scope="col">Proposes</th>
                </tr>
              </thead>
              <tbody>
                {signals.map((s) => {
                  const isHit = HITS.has(s.kind);
                  const isTraced = activeSignal === s.kind;
                  return (
                    <tr
                      key={s.kind}
                      data-signal-row={s.kind}
                      className={`${isHit ? 'is-hit' : ''}${isTraced ? ' is-traced' : ''}`.trim() || undefined}
                      onPointerEnter={() => setHoveredSignal(s.kind)}
                      onPointerLeave={() => setHoveredSignal(null)}
                    >
                      <td>
                        <button
                          type="button"
                          className="signal-trigger"
                          aria-pressed={selectedSignal === s.kind}
                          onClick={() => setSelectedSignal((cur) => (cur === s.kind ? null : s.kind))}
                        >
                          {s.kind}
                        </button>
                      </td>
                      <td>{s.proof}</td>
                      <td>{s.proposes}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            <p style={{ marginTop: 14, color: 'var(--text-muted)', fontSize: 'var(--text-sm)' }}>
              It proposes, it does not rank. Refactoring skills are never proposed by a file; only when the agent is
              already refactoring. ● matched in the scratch folder — hover or click any row to trace it in the JSON.
            </p>
          </div>
          <div className="json-block reveal">
            <div className="json-block__head">
              <Eyebrow reveal={false} style={{ marginBottom: 0 }}>
                The full response <Tag tone="readonly">real</Tag>
              </Eyebrow>
              {activeHit && activeCandidate ? (
                <span className="json-block__trace" aria-live="polite">
                  Traced: {activeHit.proof} → {activeCandidate.skill} {activeCandidate.latest}
                </span>
              ) : activeRow ? (
                <span className="json-block__trace is-muted" aria-live="polite">
                  Not in /tmp/rsk-demo-go — checks: {activeRow.proof}
                </span>
              ) : null}
            </div>
            <CodeRegion label="project_profile JSON response">
              {JSON_LINES.map((line, i) => (
                <span
                  // biome-ignore lint/suspicious/noArrayIndexKey: static JSON output lines
                  key={i}
                  data-json-line={i}
                  className={`json-line${litLines.has(i) ? ' is-lit' : ''}`}
                >
                  {line}
                </span>
              ))}
            </CodeRegion>
          </div>
        </div>
      </div>
    </Section>
  );
}
