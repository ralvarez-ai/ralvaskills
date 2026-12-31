import { m } from 'motion/react';
import { useState } from 'react';

import { CodeRegion, Eyebrow, Section, Tag, type TagTone } from '../components/ui';
import { SOURCE_SCENARIOS, type SourceScenarioId, UPSTREAM_PACKS } from '../data/site';
import { SPRING_SNAPPY, useCanMotion } from '../lib/motion';

const SCENARIO_TAG_TONE: Record<SourceScenarioId, TagTone> = {
  trusted: 'readonly',
  untrusted: 'destructive',
  private: 'info',
  ambiguous: 'hint',
};

export function SourceChain() {
  const canMotion = useCanMotion();
  const [scenarioId, setScenarioId] = useState<SourceScenarioId>('trusted');
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const active = SOURCE_SCENARIOS.find((s) => s.id === scenarioId) ?? SOURCE_SCENARIOS[0];
  if (!active) return null;

  const handleCopy = async (id: string, command: string) => {
    try {
      await navigator.clipboard.writeText(command);
      setCopiedId(id);
      window.setTimeout(() => setCopiedId((cur) => (cur === id ? null : cur)), 1800);
    } catch {
      setCopiedId(null);
    }
  };

  return (
    <Section id="sources" labelledBy="c-sources-h" tone="sunken">
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <Eyebrow>From ADR 0003 and internal/source/</Eyebrow>
        <h2 id="c-sources-h" className="reveal">
          One source chain. Zero secrets inside <code>rsk</code>.
        </h2>
        <p className="lede reveal">
          Add official upstream repositories or private team repos without forking them into one catalogue. Every git
          source passes the same trust gate before a single byte is fetched, and locks commit + tree id for reproducible
          restores.
        </p>

        <fieldset
          className={`tier-filter${canMotion ? ' has-spring-pill' : ''}`}
          aria-label="Inspect source chain scenarios"
        >
          {SOURCE_SCENARIOS.map((s) => {
            const selected = s.id === active.id;
            return (
              <button
                key={s.id}
                type="button"
                className="tier-filter__btn"
                aria-pressed={selected}
                onClick={() => setScenarioId(s.id)}
              >
                {selected && canMotion ? (
                  <m.span
                    layoutId="source-scenario-pill"
                    className="tier-filter__pill"
                    transition={SPRING_SNAPPY}
                    aria-hidden="true"
                  />
                ) : null}
                {s.label}
              </button>
            );
          })}
        </fieldset>

        <div className="source-chain reveal">
          <div className="source-chain__panel">
            <div className="source-chain__head">
              <span className="source-chain__cmd">$ {active.command}</span>
              <Tag tone={SCENARIO_TAG_TONE[active.id]}>{active.verdict}</Tag>
            </div>
            <p className="source-chain__detail">{active.detail}</p>
            <div className="source-chain__grid">
              <ol className="source-steps" aria-label={`Steps for ${active.label}`}>
                {active.steps.map((step) => (
                  <li key={step.stage} className="source-step" data-tone={step.tone}>
                    <span className="source-step__stage">{step.stage}</span>
                    <span className="source-step__value">{step.value}</span>
                  </li>
                ))}
              </ol>
              <CodeRegion label={`${active.label} output`}>{active.output}</CodeRegion>
            </div>
          </div>
        </div>

        <div className="source-packs__head reveal">
          <h3>Upstream ecosystems that pair cleanly with rsk</h3>
          <p>
            Except for the built-in <code>@anthropics/skills</code> source, every repository below is added as a{' '}
            <strong>declared external git source</strong> — never bundled or claimed as part of ralvaskills. Run{' '}
            <code>rsk source scan</code> first to check for clashes or symlinks.
          </p>
        </div>

        <ul className="source-packs reveal">
          {UPSTREAM_PACKS.map((pack) => (
            <li key={pack.id} className="source-pack">
              <div className="source-pack__top">
                <span className="source-pack__id">{pack.id}</span>
                <Tag tone={pack.kind === 'built-in' ? 'readonly' : 'info'}>{pack.tier}</Tag>
              </div>
              <span className="source-pack__repo">{pack.repo}</span>
              <p className="source-pack__summary">{pack.summary}</p>
              <div className="source-pack__cmd">
                <code>{pack.command}</code>
                <button
                  type="button"
                  className="source-pack__copy"
                  aria-label={`Copy command for ${pack.id}`}
                  onClick={() => void handleCopy(pack.id, pack.command)}
                >
                  {copiedId === pack.id ? 'Copied' : 'Copy'}
                </button>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </Section>
  );
}
