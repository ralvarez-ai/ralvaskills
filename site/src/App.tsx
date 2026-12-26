import { LazyMotion, MotionConfig } from 'motion/react';
import { useCallback, useState } from 'react';

import { Footer } from './components/Footer';
import type { NavItem } from './components/Header';
import { Header } from './components/Header';
import { Rail } from './components/Rail';
import { useCounts, useReveals, useScrollKit, useTheme } from './lib/useMotion';
import { Catalogue } from './sections/Catalogue';
import { Commands } from './sections/Commands';
import { Faq } from './sections/Faq';
import { Files } from './sections/Files';
import { Hero } from './sections/Hero';
import { QuickStart } from './sections/QuickStart';
import { Signals } from './sections/Signals';
import { ThisRepo } from './sections/ThisRepo';
import { Tools } from './sections/Tools';
import { Trade } from './sections/Trade';
import { Writes } from './sections/Writes';

const NAV: NavItem[] = [
  { label: 'How it works', href: '#top', optional: true },
  { label: 'Catalogue', href: '#catalogue', optional: true },
  { label: 'Trade-off', href: '#trade', optional: true },
  { label: 'Install', href: '#start' },
];

const SECTIONS = [
  { id: 'top', label: 'The loop' },
  { id: 'writes', label: 'What it writes' },
  { id: 'files', label: 'rsk new' },
  { id: 'catalogue', label: 'Catalogue' },
  { id: 'tools', label: 'Tools' },
  { id: 'profile', label: 'Detection' },
  { id: 'this-repo', label: 'Real file' },
  { id: 'commands', label: 'Commands' },
  { id: 'trade', label: 'Trade-off' },
  { id: 'start', label: 'Install' },
  { id: 'faq', label: 'FAQ' },
];

const loadFeatures = () => import('./lib/motionFeatures').then((mod) => mod.default);

export default function App() {
  const { theme, toggle, mounted } = useTheme();
  const [active, setActive] = useState('top');
  const onActive = useCallback((id: string) => setActive(id), []);

  useReveals();
  useCounts();
  useScrollKit(onActive);

  return (
    <MotionConfig reducedMotion="user">
      <LazyMotion features={loadFeatures} strict>
        <Header nav={NAV} active={active} theme={theme} mounted={mounted} onToggle={toggle} />
        <Rail items={SECTIONS} active={active} />
        <main id="main">
          <Hero />
          <Writes />
          <Files />
          <Catalogue />
          <Tools />
          <Signals />
          <ThisRepo />
          <Commands />
          <Trade />
          <QuickStart />
          <Faq />
        </main>
        <Footer />
      </LazyMotion>
    </MotionConfig>
  );
}
