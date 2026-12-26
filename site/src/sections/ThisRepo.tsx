import { useCallback, useEffect, useMemo, useRef, useState } from 'react';

import {
  BezierWireOverlay,
  CodeRegion,
  Eyebrow,
  measureWire,
  Panel,
  Section,
  Tag,
  type WireSegment,
} from '../components/ui';
import { data } from '../data/types';

const LOCK = [...data.repoLock].sort((a, b) => a.name.localeCompare(b.name));
const PINNED = new Set(data.repoPinned);
const LOCK_NAMES = new Set(LOCK.map((e) => e.name));
const MOD_LINES = data.repoMod.trimEnd().split('\n');

function extractSkillName(line: string): string | null {
  const match = /^\s*([a-z0-9-]+)\s*=/.exec(line);
  const name = match?.[1];
  return name && LOCK_NAMES.has(name) ? name : null;
}

export function ThisRepo() {
  const manifestRef = useRef<HTMLDivElement>(null);
  const [selectedSkill, setSelectedSkill] = useState<string | null>(null);
  const [hoveredSkill, setHoveredSkill] = useState<string | null>(null);
  const [wires, setWires] = useState<WireSegment[]>([]);
  const activeSkill = hoveredSkill ?? selectedSkill;
  const lineSkills = useMemo(() => MOD_LINES.map((line) => extractSkillName(line)), []);

  const recomputeWires = useCallback(() => {
    const container = manifestRef.current;
    if (!container || !activeSkill) {
      setWires([]);
      return;
    }
    const modEl = container.querySelector(`[data-mod-skill="${activeSkill}"]`);
    const lockEl = container.querySelector(`[data-lock-skill="${activeSkill}"]`);
    const seg = measureWire(container, modEl, lockEl, `repo-${activeSkill}`, {
      tone: PINNED.has(activeSkill) ? 'ok' : 'accent',
      active: true,
      pulse: true,
    });
    setWires(seg ? [seg] : []);
  }, [activeSkill]);

  useEffect(() => {
    recomputeWires();
    const container = manifestRef.current;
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
    <Section id="this-repo" labelledBy="a-real-h" tone="ink" className="manifest-ink">
      <div className="ink-atmosphere" aria-hidden="true" />
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <Eyebrow>The real file</Eyebrow>
        <h2 id="a-real-h" className="reveal">
          The repository that ships rsk runs on rsk.
        </h2>
        <div ref={manifestRef} className="real-manifest real-manifest--wired">
          <BezierWireOverlay containerRef={manifestRef} segments={wires} />
          <div className="reveal">
            <Panel
              title="ralvaskills/.rsk/rsk.mod"
              action={<Tag tone="readonly">real · working tree 2026-11-04</Tag>}
              flush
            >
              <CodeRegion className="panel__body" label="ralvaskills .rsk/rsk.mod">
                {MOD_LINES.map((line, i) => {
                  const skill = lineSkills[i];
                  const isLit = skill !== null && activeSkill === skill;
                  if (skill) {
                    return (
                      <button
                        // biome-ignore lint/suspicious/noArrayIndexKey: static manifest lines
                        key={i}
                        type="button"
                        data-mod-skill={skill}
                        className={`mod-line mod-line--btn${isLit ? ' is-lit' : ''}`}
                        aria-pressed={selectedSkill === skill}
                        onPointerEnter={() => setHoveredSkill(skill)}
                        onPointerLeave={() => setHoveredSkill(null)}
                        onClick={() => setSelectedSkill((cur) => (cur === skill ? null : skill))}
                      >
                        {line}
                      </button>
                    );
                  }
                  return (
                    <span
                      // biome-ignore lint/suspicious/noArrayIndexKey: static manifest lines
                      key={i}
                      className="mod-line"
                    >
                      {line || ' '}
                    </span>
                  );
                })}
              </CodeRegion>
            </Panel>
          </div>
          <div className="reveal">
            <ul className="note-list">
              <li>
                <b>
                  {LOCK.length} skills, {data.repoPinned.length} pinned.
                </b>{' '}
                Pinned skills are imported through <code>.rsk/CLAUDE.md</code> and <code>opencode.json</code>, so they
                load in every session.
              </li>
              <li>
                <b>
                  <code>"*"</code> means latest;
                </b>{' '}
                the lock records the exact version that resolved, so a clone gets the same ones.
              </li>
              <li>
                <b>Two clients, one list.</b> <code>tools = ["claude-code", "opencode"]</code> drives which adapter
                files rsk writes. Hover or click any skill to link <code>rsk.mod</code> and <code>rsk.lock</code>.
              </li>
            </ul>
            <table className="lock-table" style={{ marginTop: 28 }}>
              <caption>ralvaskills/.rsk/rsk.lock, shown as a table</caption>
              <thead>
                <tr>
                  <th scope="col">skill</th>
                  <th scope="col" className="lock-table__version">
                    version
                  </th>
                  <th scope="col">source</th>
                </tr>
              </thead>
              <tbody>
                {LOCK.map((entry) => {
                  const isLit = activeSkill === entry.name;
                  const isPinned = PINNED.has(entry.name);
                  return (
                    <tr
                      key={entry.name}
                      data-lock-skill={entry.name}
                      className={isLit ? 'is-lit' : undefined}
                      onPointerEnter={() => setHoveredSkill(entry.name)}
                      onPointerLeave={() => setHoveredSkill(null)}
                    >
                      <td>
                        <button
                          type="button"
                          className="lock-table__skill-btn"
                          aria-pressed={selectedSkill === entry.name}
                          onClick={() => setSelectedSkill((cur) => (cur === entry.name ? null : entry.name))}
                        >
                          <span>{entry.name}</span>
                          {isPinned ? <span className="lock-table__pin-badge">pinned</span> : null}
                        </button>
                      </td>
                      <td className="lock-table__version">{entry.version}</td>
                      <td>{entry.source}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Section>
  );
}
