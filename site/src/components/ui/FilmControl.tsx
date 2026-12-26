import { forwardRef } from 'react';

import type { FilmState } from '../../lib/useFilm';

const LABEL: Record<FilmState, string> = { playing: 'Pause', paused: 'Play', done: 'Replay' };
const ICON: Record<FilmState, string> = { playing: '❚❚', paused: '▶', done: '↻' };

export interface FilmStepOption {
  label: string;
  at: number;
  phase: number;
}

interface FilmControlProps {
  state: FilmState;
  onToggle: () => void;
  subject?: string;
  steps?: FilmStepOption[];
  activePhase?: number;
  onJump?: (ms: number) => void;
}

/** Pause / play / replay control with progress bar and optional step scrubber. */
export const FilmControl = forwardRef<HTMLButtonElement, FilmControlProps>(function FilmControl(
  { state, onToggle, subject = 'animation', steps, activePhase = 0, onJump },
  ref,
) {
  const control = (
    <button ref={ref} className="film-control" type="button" data-state={state} onClick={onToggle}>
      <span className="film-control__icon" aria-hidden="true">
        {ICON[state]}
      </span>
      <span className="film-control__label">{LABEL[state]}</span>
      <span className="film-control__bar" aria-hidden="true">
        <i />
      </span>
      <span className="sr-only"> the {subject}</span>
    </button>
  );

  if (!steps?.length || !onJump) return control;

  return (
    <div className="film-deck">
      <fieldset className="film-steps" aria-label={`Jump to step in ${subject}`}>
        {steps.map((step) => (
          <button
            key={step.label}
            type="button"
            className="film-step"
            aria-current={activePhase === step.phase ? 'step' : undefined}
            onClick={() => onJump(step.at)}
          >
            {step.label}
          </button>
        ))}
      </fieldset>
      {control}
    </div>
  );
});
