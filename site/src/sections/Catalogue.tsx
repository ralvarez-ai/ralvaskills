import { AnimatePresence, m } from 'motion/react';
import { useEffect, useMemo, useRef, useState } from 'react';

import { AnimatedNumber, ReleaseSparkline, Section, Tag } from '../components/ui';
import type { Skill } from '../data/types';
import { data } from '../data/types';
import { EASE_OUT, SPRING_SNAPPY, useCanMotion, useSpecularSurface, withViewTransition } from '../lib/motion';

function matchesQuery(skill: Skill, needle: string): boolean {
  if (!needle) return true;
  return (
    skill.name.toLowerCase().includes(needle) ||
    skill.domain.toLowerCase().includes(needle) ||
    skill.desc.toLowerCase().includes(needle)
  );
}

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
  const [query, setQuery] = useState('');
  const [includePersonal, setIncludePersonal] = useState(false);
  const [selectedSkill, setSelectedSkill] = useState<Skill | null>(null);
  const [hoveredSkill, setHoveredSkill] = useState<string | null>(null);
  const [copyStatus, setCopyStatus] = useState<'idle' | 'ok' | 'fail'>('idle');
  const lastTriggerRef = useRef<HTMLButtonElement | null>(null);
  const inspectorCloseRef = useRef<HTMLButtonElement | null>(null);
  const inspectorRef = useRef<HTMLElement | null>(null);
  const searchInputRef = useRef<HTMLInputElement | null>(null);

  useSpecularSurface(inspectorRef, { maxTilt: 1.5 });

  const needle = query.trim().toLowerCase();
  const matchesBundle = (s: Skill) => (!bundle ? true : (bundlesOf.get(s.name) ?? []).includes(bundle));
  const matchesAll = (s: Skill) => matchesBundle(s) && matchesQuery(s, needle);
  const shown = (s: Skill) => (includePersonal || !s.personal) && matchesAll(s);
  const count = data.skills.filter(shown).length;
  const hiddenPersonalMatches =
    !includePersonal && needle ? data.skills.filter((s) => s.personal && matchesAll(s)).length : 0;
  const isFiltered = Boolean(bundle || needle);

  const peerSkills = useMemo(() => {
    const peers = new Set<string>();
    if (!hoveredSkill) return peers;
    const sharedBundles = bundlesOf.get(hoveredSkill) ?? [];
    for (const bName of sharedBundles) {
      const b = data.bundles.find((item) => item.name === bName);
      if (!b) continue;
      for (const skillName of b.inCatalogue) {
        if (skillName !== hoveredSkill) peers.add(skillName);
      }
    }
    return peers;
  }, [hoveredSkill, bundlesOf]);

  const notesFor = (name: string) => `in ${name}, of ${data.skills.length}`;

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const isEditable =
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT' ||
          target.isContentEditable);

      if (e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey && !isEditable) {
        e.preventDefault();
        searchInputRef.current?.focus();
        return;
      }

      if (e.key === 'Escape' && selectedSkill && target !== searchInputRef.current) {
        setSelectedSkill(null);
        lastTriggerRef.current?.focus();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [selectedSkill]);

  const handleTogglePersonal = () => {
    withViewTransition(() => {
      setIncludePersonal((v) => !v);
    }, 'catalogue');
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

  const note = needle ? (
    <>
      {count === 0 ? 'No' : count} {count === 1 ? 'skill' : 'skills'} matching <code>{query.trim()}</code>
      {bundle ? (
        <>
          {' '}
          inside bundle <code>{bundle}</code>
        </>
      ) : null}
      {includePersonal ? ', personal included.' : '.'}
    </>
  ) : bundle ? (
    (() => {
      const b = data.bundles.find((item) => item.name === bundle);
      if (!b) return null;
      return (
        <>
          {b.description}. <code>rsk install {b.name}</code>
          {b.official.length
            ? ` — includes ${b.official.length} official Anthropic skill${b.official.length > 1 ? 's' : ''} (${b.official.join(', ')}), fetched from Anthropic and not part of the ${data.skills.length}.`
            : ''}
          {b.external?.length
            ? ` — also references ${b.external.length} external git skill${b.external.length > 1 ? 's' : ''} (${b.external.join(', ')}).`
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

  const visibleDomains = needle ? domains.filter(([, skills]) => skills.some((s) => shown(s))) : domains;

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
              Grouped by the folder they live in. Search by name or description, pick a bundle to see what{' '}
              <code>rsk install &lt;bundle&gt;</code> brings, hover a skill to light its bundle-mates, or click one to
              inspect it.
            </p>
          </div>
          <p style={{ margin: 0, textAlign: 'right' }}>
            <AnimatedNumber value={count} className="filter-count" />
            <br />
            <span className="filter-count__label" aria-hidden="true">
              {needle
                ? `matching of ${data.skills.length}`
                : bundle
                  ? notesFor(bundle)
                  : `shown of ${data.skills.length}`}
            </span>
          </p>
        </div>

        <ReleaseSparkline />

        <div className="catalogue-search">
          <label className="sr-only" htmlFor="catalogue-search-input">
            Search skills by name, domain, or description
          </label>
          <svg className="catalogue-search__icon" viewBox="0 0 16 16" focusable="false" aria-hidden="true">
            <circle cx="7" cy="7" r="4.8" fill="none" stroke="currentColor" strokeWidth="1.6" />
            <path d="M10.7 10.7 14 14" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
          </svg>
          <input
            ref={searchInputRef}
            id="catalogue-search-input"
            type="search"
            className="catalogue-search__input"
            value={query}
            placeholder={`Search ${data.skills.length} skills, domains, or standards…`}
            autoComplete="off"
            spellCheck={false}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Escape') {
                if (query) {
                  e.preventDefault();
                  setQuery('');
                } else {
                  e.currentTarget.blur();
                }
              }
            }}
          />
          {query ? (
            <button type="button" className="catalogue-search__clear" onClick={() => setQuery('')}>
              Clear
            </button>
          ) : (
            <kbd className="catalogue-search__kbd" title="Press / to search">
              /
            </kbd>
          )}
        </div>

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
              ref={inspectorRef}
              key={selectedSkill.name}
              className="skill-inspector specular-panel specular-panel--tilt"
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

        {needle && count === 0 ? (
          <div className="catalogue-empty">
            <p>
              No skills match <code>{query.trim()}</code>
              {bundle ? (
                <>
                  {' '}
                  in <code>{bundle}</code>
                </>
              ) : null}
              .
              {hiddenPersonalMatches > 0
                ? ` ${hiddenPersonalMatches} personal ${hiddenPersonalMatches === 1 ? 'skill matches' : 'skills match'} when included.`
                : ''}
            </p>
            <div className="catalogue-empty__actions">
              <button
                type="button"
                className="catalogue-empty__btn"
                onClick={() => {
                  setQuery('');
                  setBundle('');
                }}
              >
                Reset search
              </button>
              {hiddenPersonalMatches > 0 ? (
                <button
                  type="button"
                  className="catalogue-empty__btn catalogue-empty__btn--accent"
                  onClick={handleTogglePersonal}
                >
                  Show personal skills
                </button>
              ) : null}
            </div>
          </div>
        ) : (
          <div
            className={`catalogue__field${isFiltered ? ' is-filtered' : ''}${includePersonal ? ' is-inclusive' : ''}`}
          >
            {visibleDomains.map(([domain, skills]) => (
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
                    const isMatch = Boolean(isFiltered && matchesAll(s));
                    const isSelected = selectedSkill?.name === s.name;
                    const isHovered = hoveredSkill === s.name;
                    const isPeer = !isHovered && peerSkills.has(s.name);
                    const stagger = isMatch ? `${Math.min(matchIndex++ * 14, 240)}ms` : '0ms';
                    return (
                      <li
                        className={`skill${s.personal ? ' is-personal' : ''}${isMatch ? ' is-match' : ''}${isSelected ? ' is-selected' : ''}${isHovered ? ' is-hovered' : ''}${isPeer ? ' is-peer' : ''}`}
                        data-b={(bundlesOf.get(s.name) ?? []).join(' ')}
                        key={s.name}
                        style={{ '--stagger': stagger } as React.CSSProperties}
                        onPointerEnter={() => setHoveredSkill(s.name)}
                        onPointerLeave={() => setHoveredSkill((cur) => (cur === s.name ? null : cur))}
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
        )}
      </div>
    </Section>
  );
}
