import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

import { prerender } from '@ralvarez-ts/ui-landing/prerender';

const DEFAULT_SITE_URL = 'https://rsk.ralva.dev';

await prerender({
  after: (doc, { root }) => {
    const siteUrl = (process.env.SITE_URL || DEFAULT_SITE_URL).replace(/\/$/, '');
    const software = {
      '@context': 'https://schema.org',
      '@type': 'SoftwareApplication',
      name: 'rsk',
      applicationCategory: 'DeveloperApplication',
      operatingSystem: 'Linux, macOS, Windows',
      description:
        'rsk installs versioned skills into ten coding clients. Its MCP server proposes them from your project; every write asks you first.',
      url: `${siteUrl}/`,
    };
    const jsonLd = `<script type="application/ld+json">${JSON.stringify(software)}</script>`;
    writeFileSync(
      resolve(root, 'dist/sitemap.xml'),
      `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${siteUrl}/</loc></url>\n</urlset>\n`,
    );
    return doc.replace('</head>', `${jsonLd}</head>`);
  },
});
