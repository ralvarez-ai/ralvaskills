import { m, useScroll, useTransform } from 'motion/react';
import { useEffect, useRef, useState } from 'react';

import { Eyebrow, Section } from '../components/ui';
import { registryHost } from '../data/facts';
import { useCanMotion, useSpecularSurface } from '../lib/motion';

export function Trade() {
  const canMotion = useCanMotion();
  const gridRef = useRef<HTMLDivElement>(null);
  const giveRef = useRef<HTMLDivElement>(null);
  const takeRef = useRef<HTMLDivElement>(null);
  const [wide, setWide] = useState(false);

  useSpecularSurface(giveRef, { maxTilt: 2.2 });
  useSpecularSurface(takeRef, { maxTilt: 2.2 });

  useEffect(() => {
    const mq = window.matchMedia('(min-width: 900px)');
    const sync = () => setWide(mq.matches);
    sync();
    mq.addEventListener('change', sync);
    return () => mq.removeEventListener('change', sync);
  }, []);

  const { scrollYProgress } = useScroll({
    target: gridRef,
    offset: ['start end', 'center center'],
  });
  const giveY = useTransform(scrollYProgress, [0, 1], [18, 0]);
  const takeY = useTransform(scrollYProgress, [0, 1], [-18, 0]);
  const parallaxActive = canMotion && wide;

  return (
    <Section id="trade" labelledBy="a-trade-h" tone="sunken">
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <Eyebrow>The trade-off</Eyebrow>
        <h2 id="a-trade-h" className="reveal">
          One binary and one config file for every project. One dependency in exchange.
        </h2>
        <div ref={gridRef} className="tradeoff">
          <m.div
            ref={giveRef}
            className="tradeoff__give specular-panel specular-panel--tilt reveal"
            style={
              {
                ...(parallaxActive ? { y: giveY } : undefined),
                '--specular-color': 'var(--status-ok)',
              } as React.CSSProperties
            }
          >
            <span className="tradeoff__rule" aria-hidden="true" />
            <h3>
              <svg className="tradeoff__icon" viewBox="0 0 16 16" aria-hidden="true">
                <path
                  d="M2.5 8.5 6 12l7.5-8"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="square"
                />
              </svg>
              What you get
            </h3>
            <ul>
              <li>
                One binary and one machine config, <code>~/.config/rsk/config.json</code>, for every project.
              </li>
              <li>
                Versions in a lock you commit. A clone runs <code>rsk install</code> and matches.
              </li>
              <li>
                Ten clients from one install: the Agent Skills ones share <code>.agents/skills/</code>, so a skill is
                linked once, and Claude Code and OpenCode keep their own directory.
              </li>
            </ul>
          </m.div>
          <m.div
            ref={takeRef}
            className="tradeoff__take specular-panel specular-panel--tilt reveal"
            style={
              {
                ...(parallaxActive ? { y: takeY } : undefined),
                '--specular-color': 'var(--status-warn)',
              } as React.CSSProperties
            }
          >
            <span className="tradeoff__rule" aria-hidden="true" />
            <h3>
              <svg className="tradeoff__icon" viewBox="0 0 16 16" aria-hidden="true">
                <rect
                  x="8"
                  y="2.2"
                  width="8.2"
                  height="8.2"
                  transform="rotate(45 8 2.2)"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.8"
                />
              </svg>
              What you accept
            </h3>
            <ul>
              <li>
                <b>The registry at {registryHost} has to be reachable</b> when you install or update, or you point rsk
                at a local clone of the repository.
              </li>
              <li>
                The MCP server needs <code>rsk</code> on PATH on every machine that opens the project.
              </li>
              <li>The catalogue is one author’s standards. To change one, fork the repo and use your clone.</li>
            </ul>
          </m.div>
        </div>
      </div>
    </Section>
  );
}
