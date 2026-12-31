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

        <section
          className="tradeoff-compare-wrap reveal"
          aria-label="Comparison of rsk with npx skills add and vendor CLI installers"
          // biome-ignore lint/a11y/noNoninteractiveTabindex: horizontally scrollable region must be keyboard reachable
          tabIndex={0}
        >
          <table className="tradeoff-compare">
            <caption className="sr-only">Comparison of rsk with npx skills add and vendor CLI installers</caption>
            <thead>
              <tr>
                <th scope="col">Capability</th>
                <th scope="col">rsk</th>
                <th scope="col">npx skills add</th>
                <th scope="col">Vendor CLI / copy</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <th scope="row">Reproducible lock</th>
                <td className="is-yes">rsk.lock v2 (commit + tree + path)</td>
                <td className="is-no">No lockfile</td>
                <td className="is-no">Untracked copy</td>
              </tr>
              <tr>
                <th scope="row">Trust gate before fetch</th>
                <td className="is-yes">TTY-only grant in fetch path</td>
                <td className="is-no">Fetches on invoke</td>
                <td className="is-partial">Manual review</td>
              </tr>
              <tr>
                <th scope="row">Private repos &amp; local overlay</th>
                <td className="is-yes">Git SSH + gitignored .rsk/*.local.*</td>
                <td className="is-no">Not isolated</td>
                <td className="is-no">Manual gitignore</td>
              </tr>
              <tr>
                <th scope="row">Always-on context budget</th>
                <td className="is-yes">DIGEST.md → .rsk/SKILLS.md</td>
                <td className="is-partial">Full SKILL.md</td>
                <td className="is-partial">Full SKILL.md</td>
              </tr>
              <tr>
                <th scope="row">Duplicate name handling</th>
                <td className="is-yes">Fail closed + @owner/repo/name</td>
                <td className="is-no">Overwrites</td>
                <td className="is-no">Overwrites</td>
              </tr>
              <tr>
                <th scope="row">Multi-agent + MCP server</th>
                <td className="is-yes">10 clients + 9 MCP tools</td>
                <td className="is-partial">File copy only</td>
                <td className="is-partial">Single ecosystem</td>
              </tr>
            </tbody>
          </table>
        </section>
      </div>
    </Section>
  );
}
