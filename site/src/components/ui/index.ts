import type { WireSegment as KitWireSegment } from '@ralvarez-ts/ui-landing';

export {
  BezierWireOverlay,
  Button,
  ButtonLink,
  CodeRegion,
  FamilyMark,
  measureWire,
  Section,
  Tag,
} from '@ralvarez-ts/ui-landing';
export { Magnetic } from '@ralvarez-ts/ui-landing/motion';
export { AnimatedNumber } from './AnimatedNumber';
export { BlueprintCircuit } from './BlueprintCircuit';
export { BrandMark } from './BrandMark';
export { CopyBlock } from './CopyBlock';
export { cx } from './cx';
export { Eyebrow } from './Eyebrow';
export { FilmControl } from './FilmControl';
export { Panel } from './Panel';
export { ReleaseSparkline } from './ReleaseSparkline';
export { Wordmark } from './Wordmark';

export type WireTone = 'accent' | 'ok' | 'human';
export type WireSegment = KitWireSegment<WireTone>;
export type TagTone = 'readonly' | 'destructive' | 'hint' | 'sample' | 'info';
