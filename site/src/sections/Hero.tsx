import { AnimatePresence, m, useScroll, useTransform } from 'motion/react';
import type { CSSProperties } from 'react';
import { Fragment, useRef, useState } from 'react';

import { BrandMark, ButtonLink, Eyebrow, FilmControl, Tag } from '../components/ui';
import { profile, profileNames } from '../data/facts';
import { data } from '../data/types';
import { EASE_OUT, SPRING_SNAPPY, useCanMotion, usePointerSpotlight } from '../lib/motion';
import { hideAll, revealAll, show, useFilm } from '../lib/useFilm';

const NAMES = profileNames.join(', ');
const INSTALLED = profile.candidates.map((c) => `${c.skill} ${c.latest}`).join(' · ');
const PROPOSES = profile.candidates.map((c) => `${c.skill} ${c.latest}`).join(' · ');
const NAMES_JSON = `{"names": [${profileNames.map((n) => `"${n}"`).join(', ')}]}`;

const HERO_STEPS = [
  { label: '01 Profile', at: 1300, phase: 1 },
  { label: '02 Approve', at: 3200, phase: 2 },
  { label: '03 Install', at: 5900, phase: 3 },
];

type ApprovalState = 'pending' | 'allowed' | 'denied';

function SignalBeam({
  direction,
  tone = 'accent',
}: {
  direction: 'right' | 'left';
  tone?: 'accent' | 'reply' | 'ask';
}) {
  return (
    <div
      className={`call-arrow call-arrow--${direction}${tone === 'reply' ? ' is-reply' : ''}${tone === 'ask' ? ' call-arrow--ask' : ''}`}
      aria-hidden="true"
    >
      <svg className="signal-beam" viewBox="0 0 240 20" preserveAspectRatio="none" focusable="false" aria-hidden="true">
        <line
          className="signal-beam__line"
          x1={direction === 'right' ? 2 : 238}
          y1="10"
          x2={direction === 'right' ? 228 : 12}
          y2="10"
          strokeWidth="2"
          strokeDasharray={tone === 'reply' ? '6 5' : undefined}
        />
        <polygon
          className="signal-beam__head"
          points={direction === 'right' ? '228,4 239,10 228,16' : '12,4 1,10 12,16'}
        />
      </svg>
      <span className="signal-orb" />
    </div>
  );
}

export function Hero() {
  const heroRef = useRef<HTMLElement>(null);
  const fig = useRef<HTMLElement>(null);
  const ctl = useRef<HTMLButtonElement>(null);
  const you = useRef<HTMLDivElement>(null);
  const canMotion = useCanMotion();
  const [approvalState, setApprovalState] = useState<ApprovalState>('allowed');
  const [announce, setAnnounce] = useState('');

  usePointerSpotlight(heroRef);
  const { scrollY } = useScroll();
  const gridY = useTransform(scrollY, [0, 620], [0, 44]);

  const { state, toggle, phase, jumpTo, complete } = useFilm(fig, ctl, () => {
    const root = fig.current;
    const card = you.current;
    if (!root || !card) return null;
    return {
      total: 6800,
      phases: [
        { id: 1, at: 200 },
        { id: 2, at: 2400 },
        { id: 3, at: 4800 },
      ],
      steps: [
        { at: 250, fn: () => show(root, 'a1') },
        { at: 1150, fn: () => show(root, 'a2') },
        { at: 2450, fn: () => show(root, 'b1') },
        { at: 3050, fn: () => show(root, 'b2') },
        {
          at: 4250,
          fn: () => {
            card.classList.remove('is-pending');
            setApprovalState('allowed');
          },
        },
        { at: 4850, fn: () => show(root, 'c1') },
        { at: 5750, fn: () => show(root, 'c2') },
      ],
      reset: () => {
        hideAll(root);
        card.classList.add('is-pending');
        setApprovalState('pending');
      },
      end: () => {
        revealAll(root);
        card.classList.remove('is-pending');
        setApprovalState('allowed');
      },
    };
  });

  const handleDeny = () => {
    complete();
    setApprovalState('denied');
    setAnnounce('install_skills denied by you; no files written.');
  };

  const handleAllow = () => {
    complete();
    setApprovalState('allowed');
    setAnnounce('install_skills approved; three skills installed.');
  };

  const activeHeadline = approvalState === 'denied' ? 2 : phase;
  const stageStatus =
    approvalState === 'denied'
      ? { tone: 'danger' as const, label: '03 blocked by you' }
      : state === 'done'
        ? { tone: 'ok' as const, label: '3 calls settled' }
        : phase === 1
          ? { tone: 'accent' as const, label: '01 project_profile' }
          : phase === 2
            ? { tone: 'human' as const, label: '02 awaiting you' }
            : phase === 3
              ? { tone: 'ok' as const, label: '03 install_skills' }
              : { tone: 'accent' as const, label: '01 project_profile' };

  return (
    <section
      ref={heroRef}
      className="agent-hero"
      id="top"
      aria-labelledby="c-h1"
      data-active-phase={activeHeadline || undefined}
    >
      <m.div className="grid-texture" aria-hidden="true" style={canMotion ? { y: gridY } : undefined} />
      <div className="grid-spotlight" aria-hidden="true" />
      <div className="container agent-hero__container">
        <div className="agent-hero__top">
          <div>
            <Eyebrow>
              <BrandMark /> rsk mcp · for ten coding clients
            </Eyebrow>
            <h1 className="agent-hero__title reveal" id="c-h1" style={{ '--i': 1 } as CSSProperties}>
              <span className={`agent-hero__line${activeHeadline === 1 ? ' is-current' : ''}`}>
                <span>Your agent asks.</span>
              </span>
              <span className={`agent-hero__line${activeHeadline === 2 ? ' is-current' : ''}`}>
                <span className="is-human">You approve.</span>
              </span>
              <span className={`agent-hero__line${activeHeadline === 3 ? ' is-current' : ''}`}>
                <span className="is-product">rsk installs.</span>
              </span>
            </h1>
          </div>
          <div>
            <p className="agent-hero__lede reveal" style={{ '--i': 2 } as CSSProperties}>
              <code>rsk</code> gives your coding agent nine tools. Six only read: your project’s files, a catalogue of{' '}
              {data.skills.length} skills and the skill sources on your machine. The three that write,{' '}
              <code>install_skills</code>, <code>add_source</code> and <code>remove_source</code>, make Claude Code ask
              you on every call; the other clients get the read-only six until their approval flow is verified. None can
              trust a source: only you can, in a terminal.
            </p>
            <div className="agent-hero__actions reveal" style={{ '--i': 3 } as CSSProperties}>
              <ButtonLink href="#start" variant="primary">
                Install rsk
              </ButtonLink>
              <ButtonLink href="#tools">The nine tools</ButtonLink>
            </div>
            <dl className="hero-metrics reveal" aria-label="Catalogue summary" style={{ '--i': 4 } as CSSProperties}>
              <div>
                <dt>skills</dt>
                <dd>{data.skills.length}</dd>
              </div>
              <div>
                <dt>bundles</dt>
                <dd>{data.bundles.length}</dd>
              </div>
              <div>
                <dt>clients</dt>
                <dd>10</dd>
              </div>
              <div>
                <dt>releases</dt>
                <dd>{data.releases}</dd>
              </div>
            </dl>
          </div>
        </div>

        <figure ref={fig} className="agent-loop agent-stage" id="c-film" aria-describedby="c-cap">
          <div className="agent-stage__bar">
            <span className="agent-stage__title">
              <span className="panel__dots" aria-hidden="true">
                <i />
                <i />
                <i />
              </span>
              MCP STDIO · PROTOCOL TRACE
            </span>
            <span className="agent-stage__status" data-tone={stageStatus.tone}>
              <i aria-hidden="true" />
              {stageStatus.label}
            </span>
          </div>

          <ol className="agent-loop__list" aria-label="The three calls, in order">
            <li className="agent-loop__lanes" aria-hidden="true">
              <span className="lane is-human" data-hot={phase === 2 || approvalState === 'denied' ? 'true' : undefined}>
                You
              </span>
              <span className="lane" data-hot={phase === 1 || phase === 2 || phase === 3 ? 'true' : undefined}>
                Agent
              </span>
              <span className="lane" data-hot={phase === 1 || phase === 3 ? 'true' : undefined}>
                rsk mcp
              </span>
            </li>

            <li className="call" data-active={phase === 1 ? 'true' : undefined}>
              <span className="call__number call__number--inline" aria-hidden="true">
                1
              </span>
              <p className="call__route">
                <span className="call__number">1</span>Agent<b>→</b>rsk mcp
              </p>
              <div className="call__message call__message--request" data-f="a1">
                <SignalBeam direction="right" tone="accent" />
                <div className="call-card">
                  <span className="call-card__method">project_profile</span>
                  <Tag tone="readonly">read-only</Tag>
                  <span className="call-card__note"> {'{}'}</span>
                </div>
              </div>
              <div className="call__message" data-f="a2">
                <SignalBeam direction="left" tone="reply" />
                <div className="call-card is-reply">
                  <span className="sr-only">rsk mcp replies: </span>
                  <dl>
                    <dt>signals</dt>
                    <dd>
                      <dl className="signal-pairs" style={{ margin: 0 }}>
                        {profile.signals.map((s) => (
                          <Fragment key={s.kind}>
                            <dt>{s.kind}</dt>
                            <dd>
                              <span className="call-card__note">←</span> {s.proof}
                            </dd>
                          </Fragment>
                        ))}
                      </dl>
                    </dd>
                    <dt>proposes</dt>
                    <dd>{PROPOSES}</dd>
                  </dl>
                </div>
              </div>
            </li>

            <li className="call is-human" data-active={phase === 2 || approvalState === 'denied' ? 'true' : undefined}>
              <span className="call__number call__number--inline" aria-hidden="true">
                2
              </span>
              <p className="call__route">
                <span className="call__number">2</span>Agent<b>→</b>You
              </p>
              <div className="call__message call__message--left call__message--request" data-f="b1">
                <SignalBeam direction="left" tone="ask" />
                <div className="call-card">
                  <span className="call-card__method">install_skills</span>
                  <Tag tone="destructive">writes</Tag>
                  <span className="call-card__note"> needs your approval</span>
                </div>
              </div>
              <div className="approval__cell" data-f="b2">
                <div
                  className={`approval${approvalState === 'pending' ? ' is-pending' : ''}${approvalState === 'denied' ? ' is-denied' : ''}`}
                  ref={you}
                >
                  <p className="approval__question">
                    Allow <code>install_skills</code> from rsk?
                  </p>
                  <p className="approval__names">{NAMES}</p>
                  <div className="approval__actions">
                    <button
                      type="button"
                      className={`approval__button approval__deny${approvalState === 'denied' ? ' is-chosen' : ''}`}
                      aria-pressed={approvalState === 'denied'}
                      onClick={handleDeny}
                    >
                      {approvalState === 'denied' ? '× Denied' : 'Deny'}
                    </button>
                    <button
                      type="button"
                      className={`approval__button approval__allow${approvalState === 'allowed' ? ' is-chosen' : ''}`}
                      aria-pressed={approvalState === 'allowed'}
                      onClick={handleAllow}
                    >
                      <span className="approval__label-pending">Allow</span>
                      <span className="approval__label-done">✓ Allowed</span>
                    </button>
                    <span className="approval__note">
                      {approvalState === 'denied' ? 'blocked · try Allow' : 'you, every call'}
                    </span>
                  </div>
                </div>
              </div>
            </li>

            <li
              className={`call${approvalState === 'denied' ? ' is-blocked' : ''}`}
              data-active={phase === 3 ? 'true' : undefined}
            >
              <span className="call__number call__number--inline" aria-hidden="true">
                3
              </span>
              <p className="call__route">
                <span className="call__number">3</span>
                {approvalState === 'denied' ? (
                  <>
                    Blocked<b>×</b>no write
                  </>
                ) : (
                  <>
                    Agent<b>→</b>rsk mcp
                  </>
                )}
              </p>
              <AnimatePresence mode="wait" initial={false}>
                {approvalState === 'denied' ? (
                  <m.div
                    key="denied"
                    className="call__blocked-wrap"
                    initial={canMotion ? { opacity: 0, x: -12 } : false}
                    animate={{ opacity: 1, x: 0 }}
                    exit={canMotion ? { opacity: 0, x: 8, transition: { duration: 0.14, ease: EASE_OUT } } : undefined}
                    transition={SPRING_SNAPPY}
                  >
                    <div className="call-card call-card--blocked">
                      <div className="call-card__blocked-head">
                        <span className="call-card__method call-card__method--blocked">install_skills</span>
                        <Tag tone="destructive">denied</Tag>
                        <button type="button" className="call-card__retry" onClick={handleAllow}>
                          Allow instead
                        </button>
                      </div>
                      <p className="call-card__blocked-copy">
                        0 files written · <code>.rsk/rsk.mod</code> and <code>.rsk/rsk.lock</code> untouched.
                      </p>
                    </div>
                  </m.div>
                ) : (
                  <m.div
                    key="allowed"
                    className="call__allowed-group"
                    initial={canMotion ? { opacity: 0 } : false}
                    animate={{ opacity: 1 }}
                    exit={canMotion ? { opacity: 0 } : undefined}
                    transition={{ duration: 0.18 }}
                  >
                    <div className="call__message call__message--request" data-f="c1">
                      <SignalBeam direction="right" tone="accent" />
                      <div className="call-card">
                        <span className="call-card__method">install_skills</span>
                        <Tag tone="destructive">writes</Tag> <span className="call-card__note">{NAMES_JSON}</span>
                      </div>
                    </div>
                    <div className="call__message" data-f="c2">
                      <SignalBeam direction="left" tone="reply" />
                      <div className="call-card is-reply">
                        <span className="sr-only">rsk mcp replies: </span>
                        <dl>
                          <dt>installed</dt>
                          <dd>{INSTALLED}</dd>
                          <dt>failed</dt>
                          <dd>none</dd>
                        </dl>
                      </div>
                    </div>
                  </m.div>
                )}
              </AnimatePresence>
            </li>
          </ol>
          <p className="sr-only" aria-live="polite">
            {announce}
          </p>
          <figcaption className="agent-loop__caption" id="c-cap">
            <p>
              <Tag tone="readonly">real</Tag> Call 1 is a real <code>project_profile</code> response for a scratch Go
              folder (go.mod, Dockerfile, cmd/demo/main.go). <Tag tone="sample">sample</Tag> Click <strong>Deny</strong>{' '}
              or <strong>Allow</strong> in call 2 to test the gate; the dialog is drawn, and call 3’s reply is the shape
              from <code>internal/mcp/install_tool.go</code> with real latest versions.
            </p>
            <FilmControl
              state={state}
              onToggle={toggle}
              ref={ctl}
              subject="hero protocol animation"
              steps={HERO_STEPS}
              activePhase={phase}
              onJump={jumpTo}
            />
          </figcaption>
        </figure>
      </div>
    </section>
  );
}
