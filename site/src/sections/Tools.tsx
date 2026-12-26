import { AnimatePresence, m } from 'motion/react';
import { useState } from 'react';

import { Eyebrow, Section, Tag } from '../components/ui';
import { tools } from '../data/facts';
import { EASE_OUT, SPRING_SNAPPY, useCanMotion } from '../lib/motion';

const ANNOTATIONS = {
  ro: 'readOnlyHint: true\ndestructiveHint: false\nidempotentHint: true',
  de: 'readOnlyHint: false\ndestructiveHint: true\n_meta: anthropic/\n  requiresUserInteraction',
} as const;

type ToolTier = 'all' | 'ro' | 'de' | 'res';

const TIER_OPTIONS: { id: ToolTier; label: string }[] = [
  { id: 'all', label: 'All (10)' },
  { id: 'ro', label: 'Read-only (6)' },
  { id: 'de', label: 'Write-guarded (3)' },
  { id: 'res', label: 'Resource (1)' },
];

export function Tools() {
  const canMotion = useCanMotion();
  const [tier, setTier] = useState<ToolTier>('all');
  const [hovered, setHovered] = useState<string | null>(null);

  const visibleTools = tools.filter((t) => tier === 'all' || t.kind === tier);
  const showResource = tier === 'all' || tier === 'res';

  return (
    <Section id="tools" labelledBy="c-tools-h">
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <Eyebrow>From internal/mcp/tools.go and sources_tools.go</Eyebrow>
        <h2 id="c-tools-h" className="reveal">
          Nine tools. Three write, and each is marked to say so.
        </h2>
        <p className="lede reveal">
          The descriptions are the ones the agent reads. <code>destructiveHint</code> is only advice to the client; the{' '}
          <code>requiresUserInteraction</code> flag is what makes Claude Code prompt you even in auto-approve modes.
        </p>

        <fieldset
          className={`tier-filter${canMotion ? ' has-spring-pill' : ''}`}
          aria-label="Filter MCP tools by safety tier"
        >
          {TIER_OPTIONS.map((opt) => {
            const selected = tier === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                className="tier-filter__btn"
                aria-pressed={selected}
                onClick={() => setTier(opt.id)}
              >
                {selected && canMotion ? (
                  <m.span
                    layoutId="tools-tier-pill"
                    className="tier-filter__pill"
                    transition={SPRING_SNAPPY}
                    aria-hidden="true"
                  />
                ) : null}
                {opt.label}
              </button>
            );
          })}
        </fieldset>

        <ul className="tool-list reveal" onPointerLeave={() => setHovered(null)}>
          <AnimatePresence mode="popLayout" initial={false}>
            {visibleTools.map((tool) => {
              const isActive = hovered === tool.name;
              return (
                <m.li
                  layout={canMotion}
                  key={tool.name}
                  className={
                    `${tool.kind === 'de' ? 'is-destructive' : ''}${isActive ? ' is-active' : ''}`.trim() || undefined
                  }
                  initial={canMotion ? { opacity: 0, y: 8 } : false}
                  animate={{ opacity: 1, y: 0 }}
                  exit={canMotion ? { opacity: 0, y: -6, transition: { duration: 0.14, ease: EASE_OUT } } : undefined}
                  transition={SPRING_SNAPPY}
                  onPointerEnter={() => setHovered(tool.name)}
                  onFocus={() => setHovered(tool.name)}
                >
                  {isActive && canMotion ? (
                    <m.span
                      layoutId="tool-row-rail"
                      className="tool-list__rail"
                      data-tone={tool.kind}
                      transition={SPRING_SNAPPY}
                      aria-hidden="true"
                    />
                  ) : null}
                  <div className="tool-list__head">
                    <h3>{tool.name}</h3>
                    <Tag tone={tool.kind === 'de' ? 'destructive' : 'readonly'}>
                      {tool.kind === 'de' ? 'asks you first' : 'read-only'}
                    </Tag>
                  </div>
                  <p>{tool.desc}</p>
                  <pre>{ANNOTATIONS[tool.kind]}</pre>
                </m.li>
              );
            })}
            {showResource ? (
              <m.li
                layout={canMotion}
                key="rsk://catalog"
                className={`is-resource${hovered === 'rsk://catalog' ? ' is-active' : ''}`}
                initial={canMotion ? { opacity: 0, y: 8 } : false}
                animate={{ opacity: 1, y: 0 }}
                exit={canMotion ? { opacity: 0, y: -6, transition: { duration: 0.14, ease: EASE_OUT } } : undefined}
                transition={SPRING_SNAPPY}
                onPointerEnter={() => setHovered('rsk://catalog')}
                onFocus={() => setHovered('rsk://catalog')}
              >
                {hovered === 'rsk://catalog' && canMotion ? (
                  <m.span
                    layoutId="tool-row-rail"
                    className="tool-list__rail"
                    data-tone="res"
                    transition={SPRING_SNAPPY}
                    aria-hidden="true"
                  />
                ) : null}
                <div className="tool-list__head">
                  <h3>rsk://catalog</h3>
                  <Tag tone="info">resource</Tag>
                </div>
                <p>
                  A resource, not a tool: every skill with its latest version, descriptions cut to 200 characters. Name{' '}
                  <code>rsk-catalog</code>.
                </p>
                <pre>{'mimeType:\n  application/json'}</pre>
              </m.li>
            ) : null}
          </AnimatePresence>
        </ul>
      </div>
    </Section>
  );
}
