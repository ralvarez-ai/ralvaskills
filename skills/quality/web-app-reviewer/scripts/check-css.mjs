#!/usr/bin/env node
/**
 * A stylesheet gate for a web app: the problems a compiler cannot see in CSS.
 *
 * Checks, over the source roots given:
 *  - a class defined in CSS that no TS/TSX/JS/HTML source names (a dead rule, or a renamed class);
 *  - a `var(--x)` with no definition anywhere (a typo or renamed token: the element renders unstyled);
 *  - `!important` outside the one file where it is the mechanism (reduced motion);
 *  - a value the app's scale has settled, written as a literal (the config lists the settled values);
 *  - a stylesheet no import reaches.
 *
 * False positives are declared in the config with a reason, never ignored globally: a class drawn by a third party,
 * a variable only set inline from code, a class assembled at runtime.
 *
 * Usage: node check-css.mjs --config gate.json <root> [root...]
 *
 * Config (JSON, every key optional):
 *   settled:        [{ "prop": "font-size", "values": { "0.75rem": "--text-sm" } }]  (prop is a regex source)
 *   classAllow:     { "class-name": "why a third party draws it" }
 *   inlineVars:     { "--var": "file that sets it, and why" }
 *   foreignPrefixes: ["hljs-"]          class families drawn outside the sources
 *   dynamicPrefixes: ["btn-"]           classes built at runtime
 *   varPrefixes:    ["--ptc-"]          variable families defined outside the roots
 *   importantOk:    "styles/motion.css" the one file allowed to use !important
 *   tokenFiles:     "styles/(base|tokens)" regex: files that define values, not use them
 */
import { readdirSync, readFileSync, statSync } from "node:fs";
import { basename, join, relative } from "node:path";

const args = process.argv.slice(2);
const configAt = args.indexOf("--config");
if (configAt < 0 || !args[configAt + 1]) {
  console.error("usage: check-css.mjs --config gate.json <root> [root...]");
  process.exit(2);
}
const config = JSON.parse(readFileSync(args[configAt + 1], "utf8"));
const roots = args.filter((_, i) => i !== configAt && i !== configAt + 1);
if (roots.length === 0) {
  console.error("give at least one source root");
  process.exit(2);
}

const settled = (config.settled ?? []).map((rule) => ({ prop: new RegExp(rule.prop), values: rule.values }));
const classAllow = new Map(Object.entries(config.classAllow ?? {}));
const inlineVars = new Map(Object.entries(config.inlineVars ?? {}));
const foreign = config.foreignPrefixes ?? [];
const dynamicExtra = config.dynamicPrefixes ?? [];
const varPrefixes = config.varPrefixes ?? [];
const importantOk = config.importantOk ?? null;
const tokenFiles = config.tokenFiles ? new RegExp(config.tokenFiles) : null;
const SOURCE = /\.(ts|tsx|js|jsx|mjs|html|vue|svelte)$/;

function walk(dir, out = []) {
  for (const entry of readdirSync(dir)) {
    if (entry === "node_modules" || entry.startsWith(".")) continue;
    const path = join(dir, entry);
    if (statSync(path).isDirectory()) walk(path, out);
    else out.push(path);
  }
  return out;
}

const files = roots.flatMap((dir) => walk(dir));
const css = files.filter((f) => f.endsWith(".css"));
const code = files.filter((f) => SOURCE.test(f));
const codeText = code.map((f) => readFileSync(f, "utf8")).join("\n");
const cssText = new Map(css.map((f) => [f, readFileSync(f, "utf8")]));
const comment = (text) => text.replace(/\/\*[\s\S]*?\*\//g, "");
const where = (file) => relative(process.cwd(), file);

/** `${fragment}` in the sources: a class name built at runtime. Short fragments are too broad to trust. */
function dynamicPrefixes(text) {
  const found = new Set(dynamicExtra);
  for (const m of text.matchAll(/([a-z][\w-]*)\$\{/g)) {
    if (m[1].endsWith("-") || m[1].length >= 6) found.add(m[1]);
  }
  return [...found];
}
const dynamic = dynamicPrefixes(codeText);

const problems = [];
const deadSeen = new Set();

for (const [file, raw] of cssText) {
  const text = comment(raw);
  const name = where(file);

  // Dead classes: named by no source. Only a source keeps a class alive, not another stylesheet.
  const classes = new Set([...text.matchAll(/\.(-?[A-Za-z_][\w-]*)/g)].map((m) => m[1]));
  for (const cls of classes) {
    if (classAllow.has(cls)) continue;
    if (foreign.some((p) => cls.startsWith(p))) continue;
    if (dynamic.some((p) => cls === p.replace(/-$/, "") || cls.startsWith(p))) continue;
    const escaped = cls.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const named = new RegExp(`(^|[^\\w-])${escaped}([^\\w-]|$)`);
    if (!named.test(codeText) && !deadSeen.has(cls)) {
      deadSeen.add(cls);
      problems.push(`${name}: .${cls} is named by no source (a rule left behind, or a class renamed)`);
    }
  }

  // Settled values written as literals.
  if (!tokenFiles || !tokenFiles.test(file)) {
    for (const m of text.matchAll(/([a-zA-Z-]+)\s*:\s*([^;{}]+);/g)) {
      const prop = m[1].toLowerCase();
      const value = m[2].trim();
      if (value.includes("var(")) continue;
      for (const rule of settled) {
        if (!rule.prop.test(prop)) continue;
        const token = rule.values[value];
        if (token) problems.push(`${name}: ${prop}: ${value} is the literal of ${token}`);
      }
    }
  }

  if (importantOk && name !== importantOk && /!important/.test(text)) {
    problems.push(`${name}: !important outside ${importantOk}`);
  }
}

// Variables used but never defined.
const defined = new Set();
for (const raw of cssText.values()) {
  for (const m of comment(raw).matchAll(/(--[\w-]+)\s*:/g)) defined.add(m[1]);
}
const used = new Map();
for (const [file, raw] of cssText) {
  for (const m of comment(raw).matchAll(/var\(\s*(--[\w-]+)([^)]*)\)/g)) {
    if (m[2].includes(",")) continue; // a fallback is a definition the compiler can see
    if (!used.has(m[1])) used.set(m[1], new Set());
    used.get(m[1]).add(where(file));
  }
}
for (const [name, at] of used) {
  if (defined.has(name) || inlineVars.has(name)) continue;
  if (varPrefixes.some((p) => name.startsWith(p))) continue;
  problems.push(`${[...at].join(", ")}: var(${name}) is never defined`);
}

// Stylesheets no import reaches.
for (const file of css) {
  const base = basename(file);
  const importedByCode = codeText.includes(base);
  const importedByCss = [...cssText].some(([f, t]) => f !== file && t.includes(base));
  if (!importedByCode && !importedByCss) problems.push(`${where(file)}: no stylesheet or source imports it`);
}

if (problems.length > 0) {
  for (const problem of problems.sort()) console.error(problem);
  console.error(`\n${problems.length} problem(s).`);
  process.exit(1);
}
console.log("css: the classes, variables, settled values and !importants all resolve.");
