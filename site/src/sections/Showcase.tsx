import { type ReactNode, useEffect, useRef, useState } from 'react';

import { Eyebrow, Section, Tag } from '../components/ui';
import { data } from '../data/types';
import { useCanMotion, usePointerSpotlight, useSpecularSurface } from '../lib/motion';

function DiagramVisual() {
  return (
    <svg className="exhibit-viz exhibit-viz--diagram" viewBox="0 0 320 200" aria-hidden="true">
      <defs>
        <pattern id="show-diagram-grid" width="20" height="20" patternUnits="userSpaceOnUse">
          <path d="M 20 0 H 0 V 20" className="exhibit-viz__grid" />
        </pattern>
      </defs>
      <rect width="320" height="200" fill="url(#show-diagram-grid)" />
      <rect className="exhibit-viz__cluster" x="142" y="26" width="160" height="132" rx="5" />
      <text className="exhibit-viz__label" x="151" y="41">
        cluster prod
      </text>
      <path className="exhibit-viz__edge" d="M 108 82 C 128 82 130 66 150 64" />
      <path className="exhibit-viz__edge" d="M 218 74 C 232 86 236 102 246 110" />
      <path className="exhibit-viz__edge" d="M 104 92 C 138 118 170 128 220 122" />
      <path className="exhibit-viz__edge exhibit-viz__edge--flow" d="M 108 82 C 128 82 130 66 150 64" />
      <path
        className="exhibit-viz__edge exhibit-viz__edge--flow exhibit-viz__edge--late"
        d="M 218 74 C 232 86 236 102 246 110"
      />
      <g className="exhibit-viz__cube exhibit-viz__cube--a">
        <polygon className="exhibit-viz__left" points="44,84 78,101 78,125 44,108" />
        <polygon className="exhibit-viz__right" points="112,84 78,101 78,125 112,108" />
        <polygon className="exhibit-viz__top" points="78,67 112,84 78,101 44,84" />
        <text className="exhibit-viz__node-label" x="78" y="87" textAnchor="middle">
          web
        </text>
      </g>
      <g className="exhibit-viz__cube exhibit-viz__cube--b">
        <polygon className="exhibit-viz__left" points="150,62 184,79 184,103 150,86" />
        <polygon className="exhibit-viz__right" points="218,62 184,79 184,103 218,86" />
        <polygon className="exhibit-viz__top" points="184,45 218,62 184,79 150,62" />
        <text className="exhibit-viz__node-label" x="184" y="65" textAnchor="middle">
          api
        </text>
      </g>
      <g className="exhibit-viz__cube exhibit-viz__cube--c">
        <polygon className="exhibit-viz__left" points="220,118 254,135 254,159 220,142" />
        <polygon className="exhibit-viz__right" points="288,118 254,135 254,159 288,142" />
        <polygon className="exhibit-viz__top" points="254,101 288,118 254,135 220,118" />
        <text className="exhibit-viz__node-label" x="254" y="121" textAnchor="middle">
          db
        </text>
      </g>
    </svg>
  );
}

function SchemaVisual() {
  return (
    <div className="exhibit-viz exhibit-viz--schema">
      <svg className="schema-wires" viewBox="0 0 320 200" aria-hidden="true">
        <path className="schema-wire" d="M 118 96 C 150 96 142 54 176 54" />
        <path className="schema-wire schema-wire--late" d="M 198 104 C 220 118 214 142 236 148" />
        <circle className="schema-wire__dot" cx="118" cy="96" r="2.2" />
        <circle className="schema-wire__dot" cx="198" cy="104" r="2.2" />
      </svg>
      <div className="schema-table schema-table--users">
        <div className="schema-table__head">
          <b>users</b>
          <span>PK</span>
        </div>
        <div className="schema-table__row">
          <i className="is-pk" />
          <span>id</span>
          <em>uuid</em>
        </div>
        <div className="schema-table__row">
          <i />
          <span>email</span>
          <em>text</em>
        </div>
        <div className="schema-table__row">
          <i />
          <span>role</span>
          <em>enum</em>
        </div>
      </div>
      <div className="schema-table schema-table--orders">
        <div className="schema-table__head">
          <b>orders</b>
          <span>FK</span>
        </div>
        <div className="schema-table__row">
          <i className="is-pk" />
          <span>id</span>
          <em>uuid</em>
        </div>
        <div className="schema-table__row">
          <i className="is-fk" />
          <span>user_id</span>
          <em>uuid</em>
        </div>
        <div className="schema-table__row">
          <i />
          <span>total</span>
          <em>int</em>
        </div>
      </div>
      <div className="schema-table schema-table--items">
        <div className="schema-table__head">
          <b>order_items</b>
          <span>FK</span>
        </div>
        <div className="schema-table__row">
          <i className="is-pk" />
          <span>id</span>
          <em>uuid</em>
        </div>
        <div className="schema-table__row">
          <i className="is-fk" />
          <span>order_id</span>
          <em>uuid</em>
        </div>
      </div>
      <span className="schema-scan" />
    </div>
  );
}

function BrandVisual() {
  return (
    <div className="exhibit-viz exhibit-viz--brand">
      <div className="brand-stage">
        <span className="brand-guide brand-guide--h" />
        <span className="brand-guide brand-guide--v" />
        <div className="brand-ring">
          <i className="brand-chip brand-chip--a" />
          <i className="brand-chip brand-chip--b" />
          <i className="brand-chip brand-chip--c" />
          <i className="brand-chip brand-chip--d" />
        </div>
        <svg className="brand-symbol" viewBox="0 0 32 32" aria-hidden="true">
          <rect x="4" y="4" width="24" height="4" />
          <rect x="4" y="14" width="24" height="4" />
          <rect x="4" y="24" width="14" height="4" />
          <circle cx="25" cy="26" r="3" />
        </svg>
      </div>
      <ul className="brand-palette">
        <li className="brand-swatch brand-swatch--ink">#e8f1ee</li>
        <li className="brand-swatch brand-swatch--accent">#4fd1c0</li>
        <li className="brand-swatch brand-swatch--human">#ff9b73</li>
        <li className="brand-swatch brand-swatch--warn">#f2c94c</li>
        <li className="brand-swatch brand-swatch--info">#8cc4ee</li>
      </ul>
    </div>
  );
}

function MotionVisual() {
  return (
    <svg className="exhibit-viz exhibit-viz--motion" viewBox="0 0 320 200" aria-hidden="true">
      <defs>
        <pattern id="show-motion-grid" width="16" height="16" patternUnits="userSpaceOnUse">
          <path d="M 16 0 H 0 V 16" className="exhibit-viz__grid" />
        </pattern>
      </defs>
      <rect width="320" height="200" fill="url(#show-motion-grid)" />
      <line className="motion-handle" x1="36" y1="118" x2="92" y2="30" />
      <line className="motion-handle" x1="284" y1="34" x2="190" y2="34" />
      <path className="motion-curve" d="M 36 118 C 92 30 190 34 284 34" />
      <circle className="motion-node" cx="36" cy="118" r="3.2" />
      <circle className="motion-node" cx="92" cy="30" r="2.4" />
      <circle className="motion-node" cx="284" cy="34" r="3.2" />
      <circle className="motion-node" cx="190" cy="34" r="2.4" />
      <text className="motion-axis-label" x="290" y="126">
        t
      </text>
      <g className="motion-lane">
        <text x="18" y="149">
          ease-out
        </text>
        <line x1="76" y1="146" x2="296" y2="146" />
        <circle className="motion-ball motion-ball--a" cx="82" cy="146" r="3.6" />
      </g>
      <g className="motion-lane">
        <text x="18" y="166">
          spring
        </text>
        <line x1="76" y1="163" x2="296" y2="163" />
        <circle className="motion-ball motion-ball--b" cx="82" cy="163" r="3.6" />
      </g>
      <g className="motion-lane">
        <text x="18" y="183">
          linear
        </text>
        <line x1="76" y1="180" x2="296" y2="180" />
        <circle className="motion-ball motion-ball--c" cx="82" cy="180" r="3.6" />
      </g>
    </svg>
  );
}

function ManimVisual() {
  return (
    <div className="exhibit-viz exhibit-viz--manim">
      <svg className="manim-axes" viewBox="0 0 320 200" aria-hidden="true">
        <path className="manim-axis" d="M 40 164 H 288" />
        <path className="manim-axis" d="M 40 164 V 24" />
        <path className="manim-axis manim-axis--depth" d="M 40 164 L 96 186" />
        <path
          className="manim-tick"
          d="M 40 44 H 46 M 40 84 H 46 M 40 124 H 46 M 100 164 V 158 M 160 164 V 158 M 220 164 V 158 M 280 164 V 158"
        />
        <text className="manim-axis-label" x="294" y="168">
          x
        </text>
        <text className="manim-axis-label" x="30" y="24">
          y
        </text>
        <text className="manim-axis-label" x="104" y="190">
          z
        </text>
      </svg>
      <div className="manim-scene">
        <div className="manim-cube">
          <i className="manim-face manim-face--front" />
          <i className="manim-face manim-face--back" />
          <i className="manim-face manim-face--right" />
          <i className="manim-face manim-face--left" />
          <i className="manim-face manim-face--top" />
          <i className="manim-face manim-face--bottom" />
        </div>
        <span className="manim-shadow" />
      </div>
      <p className="manim-formula">χ = V − E + F = 2</p>
      <p className="manim-caption">V 8 · E 12 · F 6</p>
    </div>
  );
}

function RemotionVisual() {
  return (
    <div className="exhibit-viz exhibit-viz--remotion">
      <div className="remotion-preview">
        <div className="remotion-scene">
          <span className="remotion-sun" />
          <span className="remotion-hill remotion-hill--back" />
          <span className="remotion-hill remotion-hill--front" />
          <span className="remotion-scan" />
          <span className="remotion-frame">04 / 06</span>
        </div>
      </div>
      <div className="remotion-timeline">
        <div className="remotion-ruler" />
        <div className="remotion-track">
          <span className="remotion-clip remotion-clip--a" />
          <span className="remotion-clip remotion-clip--b" />
        </div>
        <div className="remotion-track">
          <span className="remotion-clip remotion-clip--c" />
          <span className="remotion-clip remotion-clip--d" />
        </div>
        <div className="remotion-track remotion-track--audio">
          <span className="remotion-clip remotion-clip--e" />
        </div>
        <i className="remotion-playhead" />
      </div>
    </div>
  );
}

function PipelineVisual() {
  const stages = ['build', 'test', 'scan', 'deploy'];
  return (
    <div className="exhibit-viz exhibit-viz--pipeline">
      <div className="pipeline">
        <div className="pipeline-line">
          <i className="pipeline-pulse" />
        </div>
        <ol className="pipeline-stages">
          {stages.map((stage, i) => (
            <li key={stage} className={`pipeline-stage pipeline-stage--${i + 1}`}>
              <span className="pipeline-dot">
                <svg viewBox="0 0 16 16" aria-hidden="true">
                  <path d="M3.5 8.4 6.6 11.5 12.6 4.6" />
                </svg>
              </span>
              <span className="pipeline-name">{stage}</span>
            </li>
          ))}
        </ol>
        <div className="pipeline-meta">
          <span className="pipeline-chip">required · 3 checks</span>
          <span className="pipeline-branch">
            main <b>✓</b>
          </span>
        </div>
      </div>
    </div>
  );
}

function LidarVisual() {
  return (
    <div className="exhibit-viz exhibit-viz--lidar">
      <span className="lidar-tag lidar-tag--a">/scan</span>
      <span className="lidar-tag lidar-tag--b">/cmd_vel</span>
      <div className="lidar">
        <svg className="lidar-rings" viewBox="0 0 200 200" aria-hidden="true">
          <circle cx="100" cy="100" r="90" />
          <circle cx="100" cy="100" r="62" />
          <circle cx="100" cy="100" r="34" />
          <path d="M100 6V194M6 100H194" />
        </svg>
        <span className="lidar-sweep" />
        <span className="lidar-blip lidar-blip--a" />
        <span className="lidar-blip lidar-blip--b" />
        <span className="lidar-blip lidar-blip--c" />
        <span className="lidar-robot" />
      </div>
    </div>
  );
}

function WindowVisual() {
  return (
    <div className="exhibit-viz exhibit-viz--window">
      <div className="browser-frame">
        <div className="browser-chrome">
          <i />
          <i />
          <i />
          <span>app.review</span>
        </div>
        <div className="browser-body">
          <span className="browser-line browser-line--title" />
          <span className="browser-line browser-line--wide" />
          <span className="browser-line browser-line--mid" />
          <div className="browser-row">
            <span className="browser-tile" />
            <span className="browser-tile" />
            <span className="browser-tile" />
          </div>
          <span className="browser-scan" />
        </div>
      </div>
      <div className="review-card">
        <span className="review-score">0</span>
        <span className="review-label">violations</span>
        <i className="review-check">✓</i>
      </div>
    </div>
  );
}

const EXHIBITS: readonly { skill: string; domain: string; line: string; visual: ReactNode }[] = [
  {
    skill: 'd2-architect',
    domain: 'tooling',
    line: 'Architecture diagrams laid out and rendered as SVG.',
    visual: <DiagramVisual />,
  },
  {
    skill: 'sql-architect',
    domain: 'databases',
    line: 'Schemas with constraints, keys and indexes that hold.',
    visual: <SchemaVisual />,
  },
  {
    skill: 'brand-identity-designer',
    domain: 'frontend',
    line: 'Marks, palettes and rules that stay coherent.',
    visual: <BrandVisual />,
  },
  {
    skill: 'motion-designer',
    domain: 'frontend',
    line: 'Easing, timing and choreography that feel physical.',
    visual: <MotionVisual />,
  },
  {
    skill: 'manim-architect',
    domain: 'frameworks',
    line: 'Math and systems explained as animated scenes.',
    visual: <ManimVisual />,
  },
  {
    skill: 'remotion-architect',
    domain: 'frameworks',
    line: 'Video made in React, frame by frame.',
    visual: <RemotionVisual />,
  },
  {
    skill: 'ci-cd-architect',
    domain: 'infra',
    line: 'Pipelines that fail before production does.',
    visual: <PipelineVisual />,
  },
  {
    skill: 'ros2-architect',
    domain: 'robotics',
    line: 'Robot graphs, topics and control loops.',
    visual: <LidarVisual />,
  },
  {
    skill: 'app-reviewer',
    domain: 'quality',
    line: 'Pages walked, screens judged, defects ranked.',
    visual: <WindowVisual />,
  },
];

export function Showcase() {
  const stageRef = useRef<HTMLDivElement>(null);
  const [paused, setPaused] = useState(false);
  const [live, setLive] = useState(false);
  const canMotion = useCanMotion();
  const domainCount = Object.keys(data.domains).length;

  usePointerSpotlight(stageRef);
  useSpecularSurface(stageRef, { maxTilt: 3.2 });

  useEffect(() => {
    const el = stageRef.current;
    if (!el || !canMotion || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(
      (entries) => {
        setLive(Boolean(entries[0]?.isIntersecting));
      },
      { threshold: 0.12 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [canMotion]);

  return (
    <Section id="showcase" labelledBy="d-show-h" tone="ink" className="showcase">
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <Eyebrow>Skills on display</Eyebrow>
        <div className="showcase-head">
          <h2 id="d-show-h" className="reveal">
            {data.skills.length} skills. Here is what they make.
          </h2>
          <div className="showcase-aside reveal">
            <p className="lede">
              Not just a list of names. Nine vignettes from nine of the {data.skills.length} skills across {domainCount}{' '}
              domains, each drawn live in the browser in the page&rsquo;s own palette.
            </p>
            <div className="showcase-controls">
              <span className="showcase-status">
                <i aria-hidden="true" />
                live exhibits
              </span>
              {canMotion ? (
                <button type="button" className="button showcase-toggle" onClick={() => setPaused((value) => !value)}>
                  {paused ? 'Play motion' : 'Pause motion'}
                </button>
              ) : null}
            </div>
          </div>
        </div>

        <div
          ref={stageRef}
          className={`showcase-stage${live && canMotion ? ' is-live' : ''}${paused ? ' is-paused' : ''}`}
        >
          <div className="showcase-floor" aria-hidden="true" />
          <div className="showcase-glow" aria-hidden="true" />
          <ul className="showcase-grid">
            {EXHIBITS.map((exhibit) => (
              <li key={exhibit.skill} className="exhibit">
                <div className="exhibit-bar">
                  <span>{exhibit.domain}</span>
                  <i aria-hidden="true" />
                </div>
                <div className="exhibit-visual" aria-hidden="true">
                  {exhibit.visual}
                </div>
                <div className="exhibit-caption">
                  <h3>{exhibit.skill}</h3>
                  <p>{exhibit.line}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="showcase-foot reveal">
          <p>
            <Tag tone="sample">sample outputs</Tag> Each vignette is drawn on the page to show the kind of artifact the
            skill produces. Install any skill with <code>rsk install &lt;name&gt;</code>.
          </p>
          <a className="button" href="#catalogue">
            Browse all {data.skills.length} skills
          </a>
        </div>
      </div>
    </Section>
  );
}
