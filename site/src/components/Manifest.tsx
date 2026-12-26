import { m } from 'motion/react';
import type { ReactNode } from 'react';
import { useRef } from 'react';

import { rskNewOutput } from '../data/facts';
import { MANIFEST_STEPS } from '../data/site';
import { data } from '../data/types';
import { SPRING_SNAPPY, useCanMotion } from '../lib/motion';
import { hideAll, revealAll, show, type, useFilm } from '../lib/useFilm';
import { FilmControl, Panel, Tag } from './ui';

interface ManifestProps {
  names: string[];
  pinned: string;
  dirLabel: string;
  stackKey: string;
  second: string;
  agent?: boolean;
  caption: ReactNode;
}

const S = ({ value }: { value: string }) => <span className="syntax-string">{`"${value}"`}</span>;

function fillPinned(el: HTMLSpanElement, pinned: string) {
  const str = document.createElement('span');
  str.className = 'syntax-string';
  str.textContent = `"${pinned}"`;
  el.replaceChildren('[', str, ']');
}

function Cmd({ k, text }: { k: string; text: string }) {
  return (
    <li data-f={k}>
      <span className="command-list__prompt" aria-hidden="true">
        $
      </span>
      <code>
        <span data-t={text} aria-hidden="true">
          {text}
        </span>
        <span className="sr-only">{text}</span>
      </code>
    </li>
  );
}

/**
 * The manifest device: terminal, SVG causal conduit, manifest assembling line
 * by line and lock resolving beneath it.
 */
export function Manifest({ names, pinned, dirLabel, stackKey, second, agent = false, caption }: ManifestProps) {
  const fig = useRef<HTMLElement>(null);
  const ctl = useRef<HTMLButtonElement>(null);
  const pin = useRef<HTMLSpanElement>(null);
  const pinLine = useRef<HTMLLIElement>(null);
  const canMotion = useCanMotion();

  const sorted = [...names].sort();
  const mod = [
    {
      k: 'new',
      body: (
        <>
          <span className="syntax-key">version</span> = <span className="syntax-number">1</span>
        </>
      ),
    },
    {
      k: 'new',
      body: (
        <>
          <span className="syntax-key">tools</span> = [<S value="claude-code" />, <S value="opencode" />]
        </>
      ),
    },
    {
      k: 'new',
      body: (
        <>
          <span className="syntax-key">pinned</span> ={' '}
          <span className="manifest-file__pinned" ref={pin}>
            [<S value={pinned} />]
          </span>
        </>
      ),
      pinned: true,
    },
    { k: 'new', body: <>&nbsp;</> },
    { k: 'new', body: <span className="syntax-table">[skills]</span> },
    ...sorted.map((n) => ({
      k: `s${names.indexOf(n)}`,
      body: (
        <>
          {'  '}
          <span className="syntax-key">{n}</span> = <S value="*" />
        </>
      ),
    })),
  ];

  const { state, toggle, phase, jumpTo } = useFilm(
    fig,
    ctl,
    () => {
      const root = fig.current;
      if (!root) return null;
      const pinEl = pin.current;
      const pinRow = pinLine.current;
      const rows = root.querySelectorAll('tr[data-f]').length;
      const steps: { at: number; dur?: number; fn: (p: number) => void }[] = [
        { at: 150, fn: () => show(root, 'c1') },
        { at: 200, dur: 550, fn: (p) => type(root.querySelector('[data-f="c1"] [data-t]'), p) },
        { at: 950, fn: () => show(root, 'o1') },
        { at: 1150, fn: () => show(root, 'new') },
        { at: 1700, fn: () => show(root, 'c2') },
        { at: 1750, dur: 900, fn: (p) => type(root.querySelector('[data-f="c2"] [data-t]'), p) },
      ];
      for (let i = 0; i < rows; i += 1) steps.push({ at: 2850 + i * 230, fn: () => show(root, `s${i}`) });
      steps.push({ at: 4200, fn: () => show(root, 'c3') });
      steps.push({ at: 4250, dur: 800, fn: (p) => type(root.querySelector('[data-f="c3"] [data-t]'), p) });
      steps.push({
        at: 5250,
        fn: () => {
          if (!pinEl) return;
          fillPinned(pinEl, pinned);
          pinRow?.classList.add('is-changed');
        },
      });

      return {
        total: 6400,
        phases: [
          { id: 1, at: 150 },
          { id: 2, at: 1700 },
          { id: 3, at: 4200 },
        ],
        steps,
        reset: () => {
          hideAll(root);
          root.querySelectorAll<HTMLElement>('[data-t]').forEach((el) => {
            el.textContent = '';
          });
          if (pinEl) pinEl.textContent = '[]';
          pinRow?.classList.remove('is-changed');
        },
        end: () => {
          revealAll(root);
          if (pinEl) fillPinned(pinEl, pinned);
          if (pinRow) setTimeout(() => pinRow.classList.remove('is-changed'), 900);
        },
      };
    },
    stackKey,
  );

  const leftLit = phase === 1 || phase === 2 || phase === 3;
  const rightLit = phase === 2;
  const conduitTone = phase === 2 ? 'warn' : 'accent';

  return (
    <figure ref={fig} className="manifest" id="a-film" aria-describedby="a-cap">
      <fieldset
        className={`manifest-steps${canMotion && phase > 0 ? ' has-spring-pill' : ''}`}
        aria-label="Jump to manifest stage"
      >
        {MANIFEST_STEPS.map((step) => {
          const isCurrent = phase === step.phase;
          return (
            <button
              key={step.label}
              type="button"
              className="manifest-steps__btn"
              aria-current={isCurrent ? 'step' : undefined}
              onClick={() => jumpTo(step.at)}
            >
              {isCurrent && canMotion ? (
                <m.span
                  layoutId="manifest-step-pill"
                  className="manifest-steps__pill"
                  transition={SPRING_SNAPPY}
                  aria-hidden="true"
                />
              ) : null}
              {step.label}
            </button>
          );
        })}
      </fieldset>

      <div className="manifest__terminal surface-terminal">
        <div className="panel__header">
          <span className="panel__dots" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          {dirLabel}
        </div>
        <ol className="command-list" aria-label="Commands run">
          <Cmd k="c1" text="rsk new" />
          {rskNewOutput.map((line) => (
            <li className="command-list__output" data-f="o1" key={line}>
              {line}
            </li>
          ))}
          {agent ? (
            <li data-f="c2" className="command-list__agent">
              <span className="command-list__prompt" aria-hidden="true">
                ◆
              </span>
              <code>
                <span data-t={second} aria-hidden="true">
                  {second}
                </span>
                <span className="sr-only">{second}</span>
              </code>
            </li>
          ) : (
            <Cmd k="c2" text={second} />
          )}
          <Cmd k="c3" text={`rsk pin ${pinned}`} />
        </ol>
      </div>

      <div className="manifest-conduit" data-tone={conduitTone} aria-hidden="true">
        <svg viewBox="0 0 600 28" preserveAspectRatio="none" focusable="false" aria-hidden="true">
          <path className="manifest-conduit__track" d="M 300 0 L 300 12 L 175 12 L 175 28" />
          <path className="manifest-conduit__track" d="M 300 0 L 300 12 L 478 12 L 478 28" />
          <path
            className={`manifest-conduit__active${leftLit ? ' is-lit' : ''}`}
            d="M 300 0 L 300 12 L 175 12 L 175 28"
          />
          <path
            className={`manifest-conduit__active${rightLit ? ' is-lit' : ''}`}
            d="M 300 0 L 300 12 L 478 12 L 478 28"
          />
        </svg>
      </div>

      <div className="manifest__files">
        <Panel title=".rsk/rsk.mod" action={<Tag tone="readonly">commit</Tag>} flush>
          <ol className="manifest-file" aria-label=".rsk/rsk.mod contents">
            {mod.map((line, i) => (
              <li
                className="manifest-file__line"
                data-f={line.k}
                // biome-ignore lint/suspicious/noArrayIndexKey: a static list of lines; the step keys repeat, so the index is what makes them unique
                key={`${stackKey}-${line.k}-${i}`}
                id={line.pinned ? 'a-pin' : undefined}
                ref={line.pinned ? pinLine : undefined}
              >
                <span className="gutter" aria-hidden="true">
                  +
                </span>
                <span>{line.body}</span>
              </li>
            ))}
          </ol>
        </Panel>
        <Panel title=".rsk/rsk.lock" action={<Tag tone="readonly">commit</Tag>} bodyStyle={{ padding: '6px 0 4px' }}>
          <table className="lock-table">
            <caption className="sr-only">rsk.lock resolved versions, all from the registry, shown as a table</caption>
            <thead>
              <tr>
                <th scope="col">skill</th>
                <th scope="col" className="lock-table__version">
                  version
                </th>
              </tr>
            </thead>
            <tbody>
              {names.map((n, i) => (
                <tr data-f={`s${i}`} key={`${stackKey}-${n}`}>
                  <td>{n}</td>
                  <td className="lock-table__version">{data.latest[n]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      </div>

      <figcaption className="manifest__caption" id="a-cap">
        <p>{caption}</p>
        <FilmControl
          state={state}
          onToggle={toggle}
          ref={ctl}
          subject="manifest animation"
          steps={MANIFEST_STEPS}
          activePhase={phase}
          onJump={jumpTo}
        />
      </figcaption>
    </figure>
  );
}
