import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

import { prerender } from '@ralvarez-ts/ui-landing/prerender';

const DEFAULT_SITE_URL = 'https://skills.ralva.dev';

await prerender({
  after: (doc, { root }) => {
    const siteUrl = (process.env.SITE_URL || DEFAULT_SITE_URL).replace(/\/$/, '');
    writeFileSync(
      resolve(root, 'dist/sitemap.xml'),
      `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${siteUrl}/</loc></url>\n</urlset>\n`,
    );
    return doc;
  },
});
