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
 *   importantOk:    "src/styles/motion.css" the one file (relative to cwd) allowed to use !important; omit to ban everywhere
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

const configPath = args[configAt + 1];
let config;
try {
  config = JSON.parse(readFileSync(configPath, "utf8"));
} catch (err) {
  console.error(`failed to read config ${configPath}: ${err.message}`);
  process.exit(2);
}
if (!config || typeof config !== "object" || Array.isArray(config)) {
  console.error(`config ${configPath} must be a JSON object`);
  process.exit(2);
}

const roots = args.filter((_, i) => i !== configAt && i !== configAt + 1);
if (roots.length === 0) {
  console.error("give at least one source root");
  process.exit(2);
}

for (const root of roots) {
  let st;
  try {
    st = statSync(root);
  } catch (err) {
    console.error(`source root not found: ${root} (${err.code || err.message})`);
    process.exit(2);
  }
  if (!st.isDirectory()) {
    console.error(`source root is not a directory: ${root}`);
    process.exit(2);
  }
}

let settled;
let tokenFiles;
try {
  settled = (config.settled ?? []).map((rule) => ({ prop: new RegExp(rule.prop), values: rule.values }));
  tokenFiles = config.tokenFiles ? new RegExp(config.tokenFiles) : null;
} catch (err) {
  console.error(`invalid regex in config ${configPath}: ${err.message}`);
  process.exit(2);
}

const classAllow = new Map(Object.entries(config.classAllow ?? {}));
const inlineVars = new Map(Object.entries(config.inlineVars ?? {}));
const foreign = config.foreignPrefixes ?? [];
const dynamicExtra = config.dynamicPrefixes ?? [];
const varPrefixes = config.varPrefixes ?? [];
const importantOk = config.importantOk || null;

const SKIP_DIRS = new Set(["node_modules", "dist", "build", "coverage"]);
const SOURCE = /\.(ts|tsx|js|jsx|mjs|cjs|mts|cts|html|vue|svelte|astro|mdx)$/;
const MARKUP = /\.(html|vue|svelte|astro|mdx)$/;
const JS_EXT = /\.(ts|tsx|js|jsx|mjs|cjs|mts|cts)$/;

function walk(dir, out = []) {
  for (const entry of readdirSync(dir)) {
    if (SKIP_DIRS.has(entry) || entry.startsWith(".")) continue;
    const path = join(dir, entry);
    if (statSync(path).isDirectory()) walk(path, out);
    else out.push(path);
  }
  return out;
}

/** Strip JS/TS/JSX comments while preserving strings and template literals. */
function stripJsComments(text) {
  let out = "";
  let i = 0;
  const n = text.length;
  while (i < n) {
    const ch = text[i];
    if (ch === '"' || ch === "'" || ch === "`") {
      const quote = ch;
      let j = i + 1;
      while (j < n) {
        if (text[j] === "\\") {
          j += 2;
          continue;
        }
        if (text[j] === quote) {
          j += 1;
          break;
        }
        j += 1;
      }
      out += text.slice(i, j);
      i = j;
      continue;
    }
    if (ch === "{" && text[i + 1] === "/" && text[i + 2] === "*") {
      const end = text.indexOf("*/", i + 3);
      if (end !== -1) {
        let k = end + 2;
        while (k < n && (text[k] === " " || text[k] === "\t" || text[k] === "\r" || text[k] === "\n")) k += 1;
        if (text[k] === "}") {
          out += " ";
          i = k + 1;
          continue;
        }
      }
    }
    if (ch === "/" && text[i + 1] === "*") {
      const end = text.indexOf("*/", i + 2);
      out += " ";
      i = end === -1 ? n : end + 2;
      continue;
    }
    if (ch === "/" && text[i + 1] === "/") {
      const end = text.indexOf("\n", i + 2);
      if (end === -1) break;
      out += "\n";
      i = end + 1;
      continue;
    }
    out += ch;
    i += 1;
  }
  return out;
}

function stripSourceComments(text, file) {
  let out = text;
  if (MARKUP.test(file)) {
    out = out.replace(/<!--[\s\S]*?-->/g, " ");
    out = out.replace(/\{\/\*[\s\S]*?\*\/\}/g, " ");
    if (/\.astro$/i.test(file)) {
      out = out.replace(/^---\r?\n([\s\S]*?)\r?\n---/, (_, fm) => `---\n${stripJsComments(fm)}\n---`);
    }
    return out;
  }
  if (JS_EXT.test(file)) {
    return stripJsComments(out);
  }
  return out;
}

const files = roots.flatMap((dir) => walk(dir));
const css = files.filter((f) => f.endsWith(".css"));
const code = files.filter((f) => SOURCE.test(f));
const codeByFile = new Map(code.map((f) => [f, stripSourceComments(readFileSync(f, "utf8"), f)]));
const codeText = [...codeByFile.values()].join("\n");
const cssText = new Map(css.map((f) => [f, readFileSync(f, "utf8")]));
const comment = (text) => text.replace(/\/\*[\s\S]*?\*\//g, "");
const where = (file) => relative(process.cwd(), file);

/** Replace string literals and url(...) arguments with empty shells, keeping quotes/parens intact. */
function stripStringsAndUrls(text) {
  let out = "";
  let i = 0;
  while (i < text.length) {
    const ch = text[i];
    if (ch === '"' || ch === "'") {
      const quote = ch;
      out += quote;
      i += 1;
      while (i < text.length && text[i] !== quote) {
        i += text[i] === "\\" ? 2 : 1;
      }
      if (i < text.length) {
        out += quote;
        i += 1;
      }
      continue;
    }
    if (
      (ch === "u" || ch === "U") &&
      (i === 0 || !/[\w-]/.test(text[i - 1])) &&
      /^url\(\s*/i.test(text.slice(i))
    ) {
      const open = text.indexOf("(", i);
      let j = open + 1;
      let depth = 1;
      while (j < text.length && depth > 0) {
        const c = text[j];
        if (c === '"' || c === "'") {
          const q = c;
          j += 1;
          while (j < text.length && text[j] !== q) j += text[j] === "\\" ? 2 : 1;
          j += 1;
          continue;
        }
        if (c === "(") depth += 1;
        else if (c === ")") depth -= 1;
        j += 1;
      }
      out += "url()";
      i = j;
      continue;
    }
    out += ch;
    i += 1;
  }
  return out;
}

/** Collect selector headers only (skips declarations, @import, @layer, @font-face, strings and urls). */
function extractSelectors(text) {
  const selectors = [];
  let buf = "";
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (ch === "{") {
      const header = buf.trim();
      if (header && !header.startsWith("@")) selectors.push(header);
      buf = "";
    } else if (ch === ";" || ch === "}") {
      buf = "";
    } else {
      buf += ch;
    }
  }
  return selectors.join("\n");
}

/** Extract declaration statements at any nesting depth (handles @media/@layer/nesting and omitted trailing semicolons). */
function extractDeclarations(text) {
  const decls = [];
  let buf = "";
  let depth = 0;
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (ch === "{") {
      depth += 1;
      buf = "";
    } else if (ch === ";") {
      if (depth > 0 && buf.trim()) decls.push(buf);
      buf = "";
    } else if (ch === "}") {
      if (depth > 0 && buf.trim()) decls.push(buf);
      if (depth > 0) depth -= 1;
      buf = "";
    } else if (depth > 0) {
      buf += ch;
    }
  }
  return decls;
}

/** Yield { name, hasFallback } for every var() call, including nested calls inside fallbacks. */
function extractVarCalls(text, out = []) {
  const re = /(?<![\w-])var\(/g;
  let m;
  while ((m = re.exec(text)) !== null) {
    const start = m.index + m[0].length;
    let i = start;
    let depth = 1;
    while (i < text.length && depth > 0) {
      if (text[i] === "(") depth += 1;
      else if (text[i] === ")") depth -= 1;
      i += 1;
    }
    if (depth !== 0) break;
    const inside = text.slice(start, i - 1);
    let innerDepth = 0;
    let commaAt = -1;
    for (let j = 0; j < inside.length; j += 1) {
      if (inside[j] === "(") innerDepth += 1;
      else if (inside[j] === ")") innerDepth -= 1;
      else if (inside[j] === "," && innerDepth === 0) {
        commaAt = j;
        break;
      }
    }
    const name = (commaAt >= 0 ? inside.slice(0, commaAt) : inside).trim();
    if (/^--[\w-]+$/.test(name)) {
      out.push({ name, hasFallback: commaAt >= 0 });
    }
    if (commaAt >= 0) {
      extractVarCalls(inside.slice(commaAt + 1), out);
    }
    re.lastIndex = i;
  }
  return out;
}

/** Collect referenced CSS basenames from import/require/href/src/@import statements. */
function collectCssReferences(codeMap, cssMap) {
  const refs = new Set();
  const addSpec = (rawSpec) => {
    const clean = rawSpec.split(/[?#]/, 1)[0];
    if (clean.endsWith(".css")) {
      refs.add(basename(clean));
    }
  };
  const codeImportRe = /(?:(?:import|from)\s*(?:\(\s*)?|require\s*\(\s*)['"]([^'"]+\.css[^'"]*)['"]/g;
  const htmlAttrRe = /(?:href|src)\s*=\s*['"]([^'"]+\.css[^'"]*)['"]/gi;
  for (const [file, text] of codeMap) {
    for (const m of text.matchAll(codeImportRe)) addSpec(m[1]);
    if (MARKUP.test(file)) {
      for (const m of text.matchAll(htmlAttrRe)) addSpec(m[1]);
    }
  }
  const cssImportRe = /@import\s+(?:url\(\s*)?['"]?([^'")\s;]+)['"]?/gi;
  const refsByCss = new Map();
  for (const [file, raw] of cssMap) {
    const stripped = comment(raw);
    const localRefs = new Set();
    for (const m of stripped.matchAll(cssImportRe)) {
      const clean = m[1].split(/[?#]/, 1)[0];
      if (clean.endsWith(".css")) localRefs.add(basename(clean));
    }
    refsByCss.set(file, localRefs);
  }
  return { codeRefs: refs, refsByCss };
}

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
  const text = stripStringsAndUrls(comment(raw));
  const selectors = extractSelectors(text);
  const name = where(file);

  // Dead classes: named by no source. Only a source keeps a class alive, not another stylesheet.
  const classes = new Set([...selectors.matchAll(/\.(-?[A-Za-z_][\w-]*)/g)].map((m) => m[1]));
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
    for (const decl of extractDeclarations(text)) {
      const m = decl.match(/^\s*(?<![\w-])([a-zA-Z][a-zA-Z0-9-]*)\s*:\s*([^;{}]+?)\s*$/);
      if (!m) continue;
      const prop = m[1].toLowerCase();
      if (prop.startsWith("--")) continue;
      const value = m[2].replace(/\s*!important\s*$/i, "").trim();
      if (value.includes("var(")) continue;
      for (const rule of settled) {
        if (!rule.prop.test(prop)) continue;
        const token = rule.values[value];
        if (token) problems.push(`${name}: ${prop}: ${value} is the literal of ${token}`);
      }
    }
  }

  if (name !== importantOk && /!important/.test(text)) {
    const suffix = importantOk ? ` outside ${importantOk}` : " (not allowed)";
    problems.push(`${name}: !important${suffix}`);
  }
}

// Variables used but never defined.
const defined = new Set();
for (const raw of cssText.values()) {
  for (const m of stripStringsAndUrls(comment(raw)).matchAll(/(--[\w-]+)\s*:/g)) defined.add(m[1]);
}
const used = new Map();
for (const [file, raw] of cssText) {
  for (const call of extractVarCalls(stripStringsAndUrls(comment(raw)))) {
    if (call.hasFallback) continue; // a fallback is a definition the compiler can see
    if (!used.has(call.name)) used.set(call.name, new Set());
    used.get(call.name).add(where(file));
  }
}
for (const [name, at] of used) {
  if (defined.has(name) || inlineVars.has(name)) continue;
  if (varPrefixes.some((p) => name.startsWith(p))) continue;
  problems.push(`${[...at].join(", ")}: var(${name}) is never defined`);
}

// Stylesheets no import reaches.
const { codeRefs, refsByCss } = collectCssReferences(codeByFile, cssText);
for (const file of css) {
  const base = basename(file);
  const importedByCode = codeRefs.has(base);
  const importedByCss = [...refsByCss].some(([f, localRefs]) => f !== file && localRefs.has(base));
  if (!importedByCode && !importedByCss) problems.push(`${where(file)}: no stylesheet or source imports it`);
}

if (problems.length > 0) {
  for (const problem of problems.sort()) console.error(problem);
  console.error(`\n${problems.length} problem(s).`);
  process.exit(1);
}
console.log("css: the classes, variables, settled values and !importants all resolve.");
