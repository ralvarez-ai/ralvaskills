import { Eyebrow as KitEyebrow } from '@ralvarez-ts/ui-landing';
import type { CSSProperties, ReactNode } from 'react';
import { BrandMark } from './BrandMark';

/** The mono, uppercase kicker above a section title. */
export function Eyebrow({
  children,
  reveal = true,
  mark = false,
  className,
  style,
}: {
  children: ReactNode;
  reveal?: boolean;
  mark?: boolean;
  className?: string;
  style?: CSSProperties;
}) {
  return (
    <KitEyebrow mark={mark ? <BrandMark /> : null} reveal={reveal} className={className} style={style}>
      {children}
    </KitEyebrow>
  );
}
