import { m } from 'motion/react';
import { useState } from 'react';

import { useCanMotion } from '../../lib/motion';
import { Button } from './Button';
import { CodeRegion } from './CodeRegion';

/** A terminal-styled copy block with animated SVG check draw and confirmation sweep. */
export function CopyBlock({
  id,
  lines,
  label,
}: {
  id: string;
  lines: { cmd: string; note?: string }[];
  label: string;
}) {
  const canMotion = useCanMotion();
  const [status, setStatus] = useState<'idle' | 'ok' | 'fail'>('idle');
  const rows = lines.flatMap((line) => [
    ...(line.note ? [{ kind: 'note' as const, text: `# ${line.note}` }] : []),
    ...(line.cmd ? [{ kind: 'command' as const, text: line.cmd }] : []),
  ]);
  const raw = lines
    .map((line) => line.cmd)
    .filter(Boolean)
    .join('\n');

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(raw);
      setStatus('ok');
    } catch {
      setStatus('fail');
    }
    setTimeout(() => setStatus('idle'), 1800);
  };

  return (
    <div className={`copy-block surface-terminal${status === 'ok' ? ' is-copied' : ''}`}>
      <div className="copy-block__bar">
        <span className="copy-block__title">
          <span className="panel__dots" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          shell · quick start
        </span>
        <Button className="copy-block__btn" onClick={copy}>
          {status === 'ok' ? (
            <svg className="copy-block__check" viewBox="0 0 16 16" aria-hidden="true">
              <m.path
                d="M2.5 8.5 6 12l7.5-8"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="square"
                initial={canMotion ? { pathLength: 0 } : false}
                animate={{ pathLength: 1 }}
                transition={{ duration: 0.24, ease: [0.16, 1, 0.3, 1] }}
              />
            </svg>
          ) : null}
          <span>{status === 'ok' ? 'Copied' : status === 'fail' ? 'Copy failed' : 'Copy'}</span>
          <span className="sr-only"> {label}</span>
        </Button>
      </div>
      <div className="copy-block__body">
        <CodeRegion id={id} data-raw={raw} label={label}>
          {rows.map((row, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: a static list of lines that never reorders, and two lines can have the same text
            <span key={i} className={row.kind === 'note' ? 'copy-block__comment' : 'copy-block__command'}>
              {row.text}
            </span>
          ))}
        </CodeRegion>
      </div>
      <p className="sr-only" aria-live="polite">
        {status === 'ok'
          ? 'Commands copied to the clipboard'
          : status === 'fail'
            ? 'Copy failed; select the text instead'
            : ''}
      </p>
    </div>
  );
}
