import { AnimatePresence, m } from 'motion/react';
import { useEffect, useMemo, useRef, useState } from 'react';

import { AnimatedNumber, ReleaseSparkline, Section, Tag } from '../components/ui';
import type { Skill } from '../data/types';
import { data } from '../data/types';
import { EASE_OUT, SPRING_SNAPPY, useCanMotion, withViewTransition } from '../lib/motion';

export function Catalogue() {
  const canMotion = useCanMotion();
  const domains = useMemo(
    () =>
      Object.entries(data.domains).sort(
        ([a, sa], [b, sb]) =>
          Number(a === 'personal') - Number(b === 'personal') || sb.length - sa.length || a.localeCompare(b),
      ),
    [],
  );

  const bundlesOf = useMemo(() => {
    const map = new Map<string, string[]>();
    for (const bundle of data.bundles) {
      for (const name of bundle.inCatalogue) map.set(name, [...(map.get(name) ?? []), bundle.name]);
    }
    return map;
  }, []);

  const [bundle, setBundle] = useState('');
  const [includePersonal, setIncludePersonal] = useState(false);
  const [selectedSkill, setSelectedSkill] = useState<Skill | null>(null);
  const [copyStatus, setCopyStatus] = useState<'idle' | 'ok' | 'fail'>('idle');
  const lastTriggerRef = useRef<HTMLButtonElement | null>(null);
  const inspectorCloseRef = useRef<HTMLButtonElement | null>(null);

  const matches = (s: Skill) => (!bundle ? true : (bundlesOf.get(s.name) ?? []).includes(bundle));
  const shown = (s: Skill) => (includePersonal || !s.personal) && matches(s);
  const count = data.skills.filter(shown).length;
  const notesFor = (name: string) => `in ${name}, of ${data.skills.length}`;

  useEffect(() => {
    if (!selectedSkill) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setSelectedSkill(null);
        lastTriggerRef.current?.focus();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [selectedSkill]);

  const handleTogglePersonal = () => {
    withViewTransition('catalogue', () => {
      setIncludePersonal((v) => !v);
    });
  };

  const handleSelectSkill = (skill: Skill, trigger: HTMLButtonElement) => {
    if (selectedSkill?.name === skill.name) {
      setSelectedSkill(null);
      return;
    }
    lastTriggerRef.current = trigger;
    setCopyStatus('idle');
    setSelectedSkill(skill);
  };

  const handleCopyInstall = async (skillName: string) => {
    try {
      await navigator.clipboard.writeText(`rsk install ${skillName}`);
      setCopyStatus('ok');
    } catch {
      setCopyStatus('fail');
    }
    setTimeout(() => setCopyStatus('idle'), 1800);
  };

  const note = bundle ? (
    (() => {
      const b = data.bundles.find((item) => item.name === bundle);
      if (!b) return null;
      return (
        <>
          {b.description}. <code>rsk install {b.name}</code>
          {b.official.length
            ? ` — includes ${b.official.length} official Anthropic skill${b.official.length > 1 ? 's' : ''} (${b.official.join(', ')}), fetched from Anthropic and not part of the ${data.skills.length}.`
            : ''}
          {b.missing.length
            ? ` — also names ${b.missing.join(' and ')}, which are not in the catalogue (flagged in the notes).`
            : ''}
        </>
      );
    })()
  ) : includePersonal ? (
    `Showing all ${data.skills.length} skills, personal ones included.`
  ) : (
    <>
      Showing the {count} skills <code>rsk catalog</code> lists by default; the {data.personal} personal ones need{' '}
      <code>--include personal</code>.
    </>
  );

  let matchIndex = 0;

  return (
    <Section id="catalogue" labelledBy="b-ex-h" tone="sunken">
      <div className="container">
        <div className="rule" aria-hidden="true" />
        <div className="catalogue__top">
          <div>
            <span className="section-figure" aria-hidden="true" data-count={data.skills.length}>
              {data.skills.length}
            </span>
            <h2 id="b-ex-h" style={{ marginTop: 0 }}>
              <span className="sr-only">{data.skills.length} </span>
              skills the agent chooses from, in {data.bundles.length} bundles.
            </h2>
            <p className="lede">
              Grouped by the folder they live in. Pick a bundle to see what <code>rsk install &lt;bundle&gt;</code>{' '}
              brings, or click any skill to inspect its description and install command.
            </p>
          </div>
          <p style={{ margin: 0, textAlign: 'right' }}>
            <AnimatedNumber value={count} className="filter-count" />
            <br />
            <span className="filter-count__label" aria-hidden="true">
              {bundle ? notesFor(bundle) : `shown of ${data.skills.length}`}
            </span>
          </p>
        </div>

        <ReleaseSparkline />

        <ul className={`filter${canMotion ? ' has-spring-pill' : ''}`} aria-label="Filter by bundle">
          <li>
            <button className="filter__chip" type="button" aria-pressed={bundle === ''} onClick={() => setBundle('')}>
              {bundle === '' && canMotion ? (
                <m.span
                  layoutId="bundle-active-pill"
                  className="filter__pill"
                  transition={SPRING_SNAPPY}
                  aria-hidden="true"
                />
              ) : null}
              all
            </button>
          </li>
          {data.bundles.map((b) => {
            const active = bundle === b.name;
            return (
              <li key={b.name}>
                <button className="filter__chip" type="button" aria-pressed={active} onClick={() => setBundle(b.name)}>
                  {active && canMotion ? (
                    <m.span
                      layoutId="bundle-active-pill"
                      className="filter__pill"
                      transition={SPRING_SNAPPY}
                      aria-hidden="true"
                    />
                  ) : null}
                  {b.name}
                </button>
              </li>
            );
          })}
          <li>
            <button
              className="filter__chip filter__chip--toggle"
              type="button"
              aria-pressed={includePersonal}
              onClick={handleTogglePersonal}
            >
              --include personal
            </button>
          </li>
        </ul>

        <p className="catalogue__note" aria-live="polite">
          {note}
        </p>

        <AnimatePresence initial={false}>
          {selectedSkill ? (
            <m.aside
              key={selectedSkill.name}
              className="skill-inspector"
              aria-label={`Details for ${selectedSkill.name}`}
              initial={canMotion ? { opacity: 0, y: -10, scale: 0.99 } : false}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={canMotion ? { opacity: 0, y: -6, transition: { duration: 0.14, ease: EASE_OUT } } : undefined}
              transition={SPRING_SNAPPY}
            >
              <div className="skill-inspector__head">
                <div className="skill-inspector__title">
                  <h3>{selectedSkill.name}</h3>
                  <Tag tone={selectedSkill.personal ? 'hint' : 'readonly'}>
                    {selectedSkill.personal ? 'personal' : selectedSkill.domain}
                  </Tag>
                  <span className="skill-inspector__ver">v{selectedSkill.latest}</span>
                  <span className="skill-inspector__rel">
                    {selectedSkill.releases} {selectedSkill.releases === 1 ? 'release' : 'releases'}
                  </span>
                </div>
                <button
                  ref={inspectorCloseRef}
                  type="button"
                  className="skill-inspector__close"
                  onClick={() => {
                    setSelectedSkill(null);
                    lastTriggerRef.current?.focus();
                  }}
                >
                  Close
                </button>
              </div>
              <p className="skill-inspector__desc">{selectedSkill.desc}</p>
              <div className="skill-inspector__foot">
                <div className="skill-inspector__cmd">
                  <code>rsk install {selectedSkill.name}</code>
                  <button
                    type="button"
                    className="skill-inspector__copy"
                    onClick={() => handleCopyInstall(selectedSkill.name)}
                  >
                    {copyStatus === 'ok' ? '✓ Copied' : copyStatus === 'fail' ? 'Copy failed' : 'Copy command'}
                  </button>
                </div>
                {(bundlesOf.get(selectedSkill.name) ?? []).length > 0 ? (
                  <div className="skill-inspector__bundles">
                    <span className="skill-inspector__bundles-label">bundles:</span>
                    {(bundlesOf.get(selectedSkill.name) ?? []).map((bName) => (
                      <button
                        key={bName}
                        type="button"
                        className="skill-inspector__bundle-chip"
                        onClick={() => setBundle(bName)}
                      >
                        {bName}
                      </button>
                    ))}
                  </div>
                ) : null}
              </div>
            </m.aside>
          ) : null}
        </AnimatePresence>

        <div className={`catalogue__field${bundle ? ' is-filtered' : ''}${includePersonal ? ' is-inclusive' : ''}`}>
          {domains.map(([domain, skills]) => (
            <section
              className="domain"
              aria-label={domain}
              key={domain}
              style={
                canMotion
                  ? ({
                      viewTransitionName: `domain-${domain}`,
                      viewTransitionClass: 'domain-vt',
                    } as React.CSSProperties)
                  : undefined
              }
            >
              <h3>
                <span>{domain}</span>
                <span>{skills.length}</span>
              </h3>
              <ul>
                {skills.map((s) => {
                  const isMatch = Boolean(bundle && matches(s));
                  const isSelected = selectedSkill?.name === s.name;
                  const stagger = isMatch ? `${Math.min(matchIndex++ * 14, 240)}ms` : '0ms';
                  return (
                    <li
                      className={`skill${s.personal ? ' is-personal' : ''}${isMatch ? ' is-match' : ''}${isSelected ? ' is-selected' : ''}`}
                      data-b={(bundlesOf.get(s.name) ?? []).join(' ')}
                      key={s.name}
                      style={{ '--stagger': stagger } as React.CSSProperties}
                    >
                      <button
                        type="button"
                        className="skill__trigger"
                        aria-pressed={isSelected}
                        onClick={(e) => handleSelectSkill(s, e.currentTarget)}
                      >
                        <span>{s.name}</span>
                        <span className="skill__version">{s.latest}</span>
                      </button>
                    </li>
                  );
                })}
                {domain === 'personal' ? (
                  <li className="domain__placeholder">{skills.length} personal skills, hidden by default</li>
                ) : null}
              </ul>
            </section>
          ))}
        </div>
      </div>
    </Section>
  );
}
