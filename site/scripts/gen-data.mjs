/**
 * Generate src/data/catalog.json from the repository.
 *
 * The page may only state numbers the tree can prove, so the data is derived,
 * never typed by hand. This runs before `dev` and `build` (see package.json) and
 * fails — not warns — when the tree drifts from the anchors the copy relies on:
 *
 *   skills: counted from the tree, every one must have a live registry index entry
 *   subcommands on the root (counted, not pinned) · 17 bundles
 *   9 MCP tools, exactly three mutating · rsk://catalog present
 *
 * Hand-checked constants that cannot be derived (a real `rsk new` run, the real
 * project_profile response) live in src/data/facts.ts.
 *
 *   pnpm data
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { parse as parseToml } from 'smol-toml';

const WEB = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const REPO = resolve(WEB, '..');
const OUT = join(WEB, 'src/data/catalog.json');

const read = (p) => readFileSync(join(REPO, p), 'utf8');

function assert(ok, message) {
  if (!ok) {
    console.error(`gen-data: ${message}`);
    process.exit(1);
  }
}

/** Every folder that directly contains a SKILL.md, as [domain, name]. */
function skillDirs() {
  const out = [];
  const skillsRoot = join(REPO, 'skills');
  for (const domain of readdirSync(skillsRoot)) {
    const domainDir = join(skillsRoot, domain);
    if (!statSync(domainDir).isDirectory()) continue;
    for (const name of readdirSync(domainDir)) {
      const dir = join(domainDir, name);
      if (statSync(dir).isDirectory() && statSync(join(dir, 'SKILL.md')).isFile()) {
        out.push([domain, name]);
      }
    }
  }
  return out.sort((a, b) => a[0].localeCompare(b[0]) || a[1].localeCompare(b[1]));
}

function firstSentence(s) {
  const m = s.trim().match(/^(.+?[.!?])(\s|$)/);
  return (m ? m[1] : s).trim();
}

function main() {
  const index = JSON.parse(read('registry/index.json')).skills;
  const dirs = skillDirs();

  const skills = dirs.map(([domain, name]) => {
    const entry = index[name];
    assert(entry, `${name} is on disk but missing from registry/index.json`);
    return {
      name,
      domain,
      latest: entry.latest,
      releases: Object.keys(entry.versions).length,
      personal: Boolean(entry.personal),
      desc: firstSentence(entry.description),
    };
  });
  // Deprecated entries (a renamed skill's old name) stay in the index so the
  // alias keeps resolving, but they are not skills on disk any more.
  const live = Object.keys(index).filter((name) => !index[name].deprecated);
  assert(
    skills.length > 0 && skills.length === live.length,
    `found ${skills.length} skills on disk and ${live.length} live index entries; they must match`,
  );

  const domains = {};
  for (const s of skills) {
    domains[s.domain] ??= [];
    domains[s.domain].push(s);
  }

  const bundles = parseToml(read('internal/config/catalog.toml')).bundle;
  assert(bundles.length === 17, `expected 17 bundles, found ${bundles.length}`);
  const names = new Set(skills.map((s) => s.name));
  const shaped = bundles.map((b) => ({
    name: b.name,
    description: b.description ?? '',
    inCatalogue: b.skills.filter((s) => names.has(s.name)).map((s) => s.name),
    official: b.skills.filter((s) => s.source === 'official').map((s) => s.name),
    external: b.skills.filter((s) => String(s.source).startsWith('@')).map((s) => `${s.source}/${s.name}`),
    missing: b.skills
      .filter((s) => s.source !== 'official' && !String(s.source).startsWith('@') && !names.has(s.name))
      .map((s) => s.name),
  }));

  // Every subcommand registered on the root, in any file of the package, plus cobra's
  // own `completion` unless it is disabled. Cobra's `help` is left out, as the page always did.
  const cli = readdirSync(join(REPO, 'cmd/rsk'))
    .filter((f) => f.endsWith('.go') && !f.endsWith('_test.go'))
    .map((f) => read(`cmd/rsk/${f}`))
    .join('\n');
  const registered = (cli.match(/rootCmd\.AddCommand\(/g) ?? []).length;
  const completion = /DisableDefaultCmd\s*:\s*true/.test(cli) ? 0 : 1;
  const commands = registered + completion;
  assert(commands > 0, 'no subcommands found under cmd/rsk');

  const toolsGo = read('internal/mcp/tools.go') + read('internal/mcp/sources_tools.go');
  const tools = [...toolsGo.matchAll(/Name:\s+"([a-z_]+)"/g)].map((m) => m[1]);
  assert(
    tools.join() ===
      'project_profile,search_skills,install_skills,list_sources,test_source,scan_source,resolve_reference,add_source,remove_source',
    `unexpected MCP tools: ${tools.join()}`,
  );
  assert(
    (toolsGo.match(/mcpserver\.WriteAnnotations\("/g) ?? []).length === 3,
    'expected exactly three mutating tools',
  );

  const resource = read('internal/mcp/resource.go');
  assert(resource.includes('"rsk://catalog"') && resource.includes('"rsk-catalog"'), 'rsk://catalog is missing');

  const version = execFileSync('git', ['describe', '--tags', '--abbrev=0', '--match', 'v*'], { cwd: REPO })
    .toString()
    .trim()
    .replace(/^v/, '');

  const stamps = Object.values(index).flatMap((e) => Object.values(e.versions).map((v) => new Date(v.published_at)));
  const first = new Date(Math.min(...stamps.map((d) => d.getTime())));
  const week0 = new Date(first);
  week0.setUTCDate(week0.getUTCDate() - ((week0.getUTCDay() + 6) % 7));
  week0.setUTCHours(0, 0, 0, 0);
  const weeks = new Map();
  for (const d of stamps) {
    const i = Math.floor((d - week0) / (7 * 24 * 3600 * 1000));
    weeks.set(i, (weeks.get(i) ?? 0) + 1);
  }
  const nweeks = Math.max(...weeks.keys()) + 1;
  const hist = Array.from({ length: nweeks }, (_, i) => {
    const day = new Date(week0.getTime() + i * 7 * 24 * 3600 * 1000);
    return [day.toISOString().slice(0, 10), weeks.get(i) ?? 0];
  });

  const mod = read('.rsk/rsk.mod');
  const lock = parseToml(read('.rsk/rsk.lock')).skills;

  const catalog = {
    version,
    commands,
    skills,
    domains,
    bundles: shaped,
    releases: stamps.length,
    first: first.toISOString().slice(0, 10),
    hist,
    latest: Object.fromEntries(skills.map((s) => [s.name, s.latest])),
    repoMod: mod,
    repoLock: lock,
    repoPinned: parseToml(mod).pinned,
    personal: skills.filter((s) => s.personal).length,
  };

  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(OUT, `${JSON.stringify(catalog, null, 1)}\n`);
  console.log(
    `catalog.json <- ${skills.length} skills, ${shaped.length} bundles, ${stamps.length} releases, ` +
      `${Object.keys(domains).length} domains (rsk ${version})`,
  );
}

main();
