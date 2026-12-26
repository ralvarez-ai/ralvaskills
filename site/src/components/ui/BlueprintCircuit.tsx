/**
 * Orthogonal SVG signal traces aligned to the hero's 72px blueprint grid.
 * Decorative only; pulses pause/hide under `prefers-reduced-motion: reduce`.
 */
export function BlueprintCircuit() {
  return (
    <div className="blueprint-circuit" aria-hidden="true">
      <svg
        className="blueprint-circuit__svg"
        viewBox="0 0 1440 792"
        preserveAspectRatio="xMidYMin meet"
        focusable="false"
        aria-hidden="true"
      >
        <g className="blueprint-circuit__tracks">
          <path d="M 216 144 H 288 V 288 H 504" />
          <path d="M 1368 72 H 1152 V 216 H 936 V 360" />
          <path d="M 288 576 H 432 V 432 H 720" />
          <path d="M 1296 648 H 1008 V 504 H 792" />
        </g>
        <g className="blueprint-circuit__pulses">
          <path
            className="blueprint-circuit__pulse blueprint-circuit__pulse--accent"
            d="M 216 144 H 288 V 288 H 504"
            pathLength={1}
          />
          <path
            className="blueprint-circuit__pulse blueprint-circuit__pulse--human"
            d="M 1368 72 H 1152 V 216 H 936 V 360"
            pathLength={1}
          />
          <path
            className="blueprint-circuit__pulse blueprint-circuit__pulse--accent"
            d="M 288 576 H 432 V 432 H 720"
            pathLength={1}
          />
          <path
            className="blueprint-circuit__pulse blueprint-circuit__pulse--human"
            d="M 1296 648 H 1008 V 504 H 792"
            pathLength={1}
          />
        </g>
        <g className="blueprint-circuit__nodes">
          <circle cx="288" cy="144" r="3" />
          <circle cx="504" cy="288" r="3.5" />
          <circle cx="1152" cy="216" r="3" />
          <circle cx="936" cy="360" r="3.5" className="is-human" />
          <circle cx="432" cy="432" r="3" />
          <circle cx="1008" cy="504" r="3" className="is-human" />
          <path d="M 714 432 H 726 M 720 426 V 438" />
          <path d="M 786 504 H 798 M 792 498 V 510" />
        </g>
      </svg>
    </div>
  );
}
