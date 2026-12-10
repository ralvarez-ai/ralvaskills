import { sources } from '../data/facts';
import { data } from '../data/types';
import { FamilyMark, Tag, Wordmark } from './ui';

// Counts are derived, never typed: gen-data.mjs reads them from the tree and checks the skills against the index.
const sourceRows = [
  { what: `${data.skills.length} skills`, where: 'registry/index.json · skills/*/*/SKILL.md' },
  { what: `${Object.keys(data.domains).length} domains`, where: 'skills/<domain>/' },
  { what: `${data.bundles.length} bundles`, where: 'internal/config/catalog.toml' },
  { what: `${data.commands} commands`, where: 'cmd/rsk/*.go (rootCmd.AddCommand, + cobra completion)' },
  ...sources,
];

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="container">
        <div>
          <Wordmark />
          <p style={{ marginTop: 14 }}>
            rsk {data.version} · GPL-3.0 ·{' '}
            <a href="https://github.com/ralvarezdev/ralvaskills">go.ralva.dev/ralvaskills</a>
          </p>
          <a className="family-credit" href="https://github.com/ralvarez-ai">
            <FamilyMark />
            <span>A ralvarez-ai product</span>
          </a>
        </div>
        <details>
          <summary>Where every number on this page comes from</summary>
          <p>
            Counted in the repository on 2026-11-04. Anything marked <Tag tone="sample">sample</Tag> is illustrative.
          </p>
          <ul className="source-list">
            {sourceRows.map((source) => (
              <li key={source.what}>
                <span>{source.what}</span>
                <code>{source.where}</code>
              </li>
            ))}
          </ul>
        </details>
      </div>
    </footer>
  );
}
