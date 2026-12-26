import { m, useScroll, useSpring } from 'motion/react';

import { SPRING_SNAPPY, useCanMotion } from '../lib/motion';

export interface RailItem {
  id: string;
  label: string;
}

/** Section rail: continuous scroll spine plus a spring-tracked tick per section. */
export function Rail({ items, active }: { items: RailItem[]; active: string }) {
  const canMotion = useCanMotion();
  const { scrollYProgress } = useScroll();
  const scaleY = useSpring(scrollYProgress, { stiffness: 260, damping: 32, restDelta: 0.001 });

  return (
    <nav className={`section-rail${canMotion ? ' has-spring-rail' : ''}`} aria-label="Sections">
      {canMotion ? (
        <span className="section-rail__spine" aria-hidden="true">
          <m.i style={{ scaleY }} />
        </span>
      ) : null}
      <ol>
        {items.map((item, i) => {
          const isCurrent = active === item.id;
          return (
            <li key={item.id}>
              <a href={`#${item.id}`} aria-current={isCurrent ? 'location' : undefined}>
                {isCurrent && canMotion ? (
                  <m.span
                    layoutId="rail-active-glow"
                    className="section-rail__active-tick"
                    transition={SPRING_SNAPPY}
                    aria-hidden="true"
                  />
                ) : null}
                <span className="section-rail__number">{String(i + 1).padStart(2, '0')}</span>
                <span className="section-rail__label">{item.label}</span>
              </a>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
