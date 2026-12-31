import { LazyMotion, MotionConfig } from 'motion/react';
import { useCallback, useState } from 'react';

import { Footer } from './components/Footer';
import { Header } from './components/Header';
import { Rail } from './components/Rail';
import { NAV_ITEMS, PAGE_SECTIONS, type StackPresetId } from './data/site';
import { useCounts, useReveals, useScrollKit, useTheme } from './lib/useMotion';
import { Catalogue } from './sections/Catalogue';
import { Commands } from './sections/Commands';
import { Faq } from './sections/Faq';
import { Files } from './sections/Files';
import { Hero } from './sections/Hero';
import { QuickStart } from './sections/QuickStart';
import { Showcase } from './sections/Showcase';
import { Signals } from './sections/Signals';
import { SourceChain } from './sections/SourceChain';
import { ThisRepo } from './sections/ThisRepo';
import { Tools } from './sections/Tools';
import { Trade } from './sections/Trade';
import { Writes } from './sections/Writes';

const loadFeatures = () => import('./lib/motionFeatures').then((mod) => mod.default);

export default function App() {
  const { theme, toggle, mounted } = useTheme();
  const [active, setActive] = useState('top');
  const [stackId, setStackId] = useState<StackPresetId>('go');
  const onActive = useCallback((id: string) => setActive(id), []);

  useReveals();
  useCounts();
  useScrollKit(onActive);

  return (
    <MotionConfig reducedMotion="user">
      <LazyMotion features={loadFeatures} strict>
        <Header nav={NAV_ITEMS} active={active} theme={theme} mounted={mounted} onToggle={toggle} />
        <Rail items={PAGE_SECTIONS} active={active} />
        <main id="main">
          <Hero stackId={stackId} onStackChange={setStackId} />
          <Writes stackId={stackId} />
          <Files />
          <Catalogue />
          <Showcase />
          <Tools />
          <SourceChain />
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
