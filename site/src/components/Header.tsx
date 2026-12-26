import { m } from 'motion/react';

import { data } from '../data/types';
import { SPRING_SNAPPY, useCanMotion } from '../lib/motion';
import type { Theme } from '../lib/useMotion';
import { BrandMark, Button } from './ui';

export interface NavItem {
  label: string;
  href: string;
  /** Hidden below 760 px. */
  optional?: boolean;
}

export function Header({
  nav,
  theme,
  mounted,
  active,
  onToggle,
}: {
  nav: NavItem[];
  /** Id of the section in view; the nav link pointing at it is marked current. */
  active: string;
  theme: Theme;
  mounted: boolean;
  onToggle: (event: React.MouseEvent<HTMLButtonElement>) => void;
}) {
  const canMotion = useCanMotion();
  /** The button names the theme a click switches to, so it always matches what you will get. */
  const next: Theme = theme === 'dark' ? 'light' : 'dark';
  const navActive = nav.some((item) => item.href.slice(1) === active);

  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="site-header">
        <div className="container">
          <a className="brand" href="#top">
            <BrandMark />
            rsk <small>{data.version}</small>
          </a>
          <nav className={`site-nav${canMotion && navActive ? ' has-spring-nav' : ''}`} aria-label="Page">
            {nav.map((item) => {
              const isCurrent = active === item.href.slice(1);
              return (
                <a
                  key={item.href}
                  href={item.href}
                  data-opt={item.optional ? '' : undefined}
                  aria-current={isCurrent ? 'location' : undefined}
                >
                  {isCurrent && canMotion ? (
                    <m.span
                      layoutId="nav-active-indicator"
                      className="site-nav__pill"
                      transition={SPRING_SNAPPY}
                      aria-hidden="true"
                    />
                  ) : null}
                  {item.label}
                </a>
              );
            })}
            {mounted ? (
              <Button
                variant="ghost"
                className="theme-toggle"
                aria-label={`Switch to ${next} theme`}
                onClick={onToggle}
              >
                <m.span
                  key={next}
                  className="theme-toggle__icon"
                  aria-hidden="true"
                  initial={canMotion ? { rotate: -60, scale: 0.7 } : false}
                  animate={{ rotate: 0, scale: 1 }}
                  transition={SPRING_SNAPPY}
                >
                  {next === 'light' ? '☀' : '☾'}
                </m.span>
                <span className="theme-toggle__label">{next === 'light' ? 'Light' : 'Dark'} theme</span>
              </Button>
            ) : null}
          </nav>
          <div className="reading-progress" aria-hidden="true">
            <i />
          </div>
        </div>
      </header>
    </>
  );
}
