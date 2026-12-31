import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig, loadEnv } from 'vite';

// The landing page is a single static document: one HTML entry, no router, no
// API. Everything the page says about rsk comes from src/data/catalog.json,
// generated from the repository by scripts/gen-data.py — the build never reads
// a live registry.
// The public host is configuration: SITE_URL (https://<SITE_HOST>) is set by `task site:deploy`
// and the deploy workflow. Without it the document carries no canonical, og:url or og:image,
// so a build cannot advertise a URL nobody owns.
declare const process: { env: Record<string, string | undefined>; cwd: () => string };
const siteUrl = (process.env.SITE_URL ?? '').trim().replace(/\/+$/, '');

/** Registry index URL, from VITE_REGISTRY_HOST (the same setting the page reads, never a
 * literal); empty when unset or malformed, so the file never names a registry nobody owns. */
function registryIndexUrl(mode: string): string {
  const host = (loadEnv(mode, process.cwd()).VITE_REGISTRY_HOST ?? '').trim().toLowerCase();
  return /^([a-z0-9-]+\.)+[a-z]{2,}$/.test(host) ? `https://${host}/index.json` : '';
}

/** llmstxt.org: one H1, a blockquote summary, then sections of absolute links, each with a
 * description. Only URLs this build owns or the page already names appear here. */
function llmsTxt(registryIndex: string): string {
  const bullets = [
    `- [Landing page](${siteUrl}/): what rsk is and how an install is proposed and approved.`,
    '- [Source code and README](https://github.com/ralvarezdev/ralvaskills): install instructions, the CLI and the skill catalogue.',
  ];
  if (registryIndex) {
    bullets.push(
      `- [Skill registry index](${registryIndex}): the published JSON index of every skill, with versions and release dates.`,
    );
  }
  return [
    '# rsk',
    '',
    '> rsk installs versioned skills into ten coding clients. Its MCP server proposes them from your project; every write asks you first.',
    '',
    '## Documentation',
    '',
    ...bullets,
    '',
  ].join('\n');
}

/** Canonical, og:url and the absolute og:image, only when a host is configured. */
function deployMeta(registryIndex: string) {
  return {
    name: 'deploy-meta',
    transformIndexHtml() {
      if (!siteUrl) return [];
      const url = `${siteUrl}/`;
      const image = `${siteUrl}/og.png`;
      return [
        { tag: 'link', attrs: { rel: 'canonical', href: url }, injectTo: 'head' as const },
        { tag: 'meta', attrs: { property: 'og:url', content: url }, injectTo: 'head' as const },
        { tag: 'meta', attrs: { property: 'og:image', content: image }, injectTo: 'head' as const },
        { tag: 'meta', attrs: { name: 'twitter:image', content: image }, injectTo: 'head' as const },
      ];
    },
    /** robots.txt always; the sitemap and its Sitemap line need the absolute origin, so only with a host. */
    generateBundle(this: { emitFile: (file: { type: 'asset'; fileName: string; source: string }) => string }) {
      const sitemap = siteUrl ? `${siteUrl}/sitemap.xml` : '';
      this.emitFile({
        type: 'asset',
        fileName: 'robots.txt',
        source: `User-agent: *\nAllow: /\n${sitemap ? `\nSitemap: ${sitemap}\n` : ''}`,
      });
      if (!siteUrl) return;
      this.emitFile({
        type: 'asset',
        fileName: 'sitemap.xml',
        source: `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${siteUrl}/</loc></url>\n</urlset>\n`,
      });
      // llms.txt is optional (search engines ignore it), so it follows the sitemap gate:
      // absolute canonical URLs only, never emitted without a host.
      this.emitFile({ type: 'asset', fileName: 'llms.txt', source: llmsTxt(registryIndex) });
    },
  };
}

export default defineConfig(({ mode }) => {
  const registryIndex = registryIndexUrl(mode);
  return {
    plugins: [react(), tailwindcss(), deployMeta(registryIndex)],
    build: {
      target: 'es2022',
      cssCodeSplit: false,
      sourcemap: false,
    },
    preview: { port: 4173 },
    server: { port: 5173 },
  };
});
