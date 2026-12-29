/** The rsk mark: three block bars and the accent dot (assets/logo/symbol.svg). */
export function BrandMark() {
  return (
    <svg className="brand-mark" viewBox="0 0 32 32" aria-hidden="true">
      <rect x="4" y="4" width="24" height="4" fill="currentColor" />
      <rect x="4" y="14" width="24" height="4" fill="currentColor" />
      <rect x="4" y="24" width="14" height="4" fill="currentColor" />
      <circle className="brand-mark__dot" cx="25" cy="26" r="3" fill="var(--fill-accent)" />
    </svg>
  );
}
