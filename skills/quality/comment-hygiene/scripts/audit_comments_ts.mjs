#!/usr/bin/env node
/**
 * Audit overlong comments in TypeScript and TSX.
 *
 * Grammar-aware: uses the TypeScript compiler scanner through the AST, so
 * template literals, regexes and JSX text are never mistaken for comments.
 *
 * Requires `typescript` to be resolvable (project node_modules, NODE_PATH or
 * --typescript <path to typescript package>).
 *
 * Usage:
 *   node audit_comments_ts.mjs --root . --format md
 *
 * Exit codes: 0 clean, 1 findings with --fail-on, 2 usage error.
 */

import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { createRequire } from "node:module";
import { createHash } from "node:crypto";

const require = createRequire(import.meta.url);

const DEFAULTS = {
  line: 100,
  run: 4,
  blockLines: 4,
  blockChars: 240,
  severeLine: 160,
  severeRun: 8,
  severeBlockLines: 10,
  severeBlockChars: 800,
  moveChars: 2000,
  moveLines: 30,
};

const LEVELS = Object.freeze({ WARN: "warn", SEVERE: "severe", MOVE: "move" });
const LEVEL_RANK = Object.freeze({ [LEVELS.WARN]: 1, [LEVELS.SEVERE]: 2, [LEVELS.MOVE]: 3 });

const EXCLUDES = new Set([
  ".git", "node_modules", ".venv", "venv", "site-packages", "dist", "build",
  ".next", ".cache", "vendor", "third-party", "generated", "gen", "coverage",
  "out", "__pycache__",
]);

const DIRECTIVE =
  /^(?:@ts-|eslint-|prettier-|biome-ignore|istanbul ignore|@format|@jsx|#region|#endregion|@vite-ignore|webpack|@preserve|@license|sourceMappingURL)/i;
const LICENSE =
  /copyright|licensed under|spdx-license-identifier|permission is hereby granted|apache license|all rights reserved|redistribution and use in source and binary forms/i;

const VALID_FORMATS = new Set(["text", "md", "tsv"]);
const INT_FLAGS = new Map([
  ["--line", "line"],
  ["--run", "run"],
  ["--block-lines", "blockLines"],
  ["--block-chars", "blockChars"],
  ["--severe-line", "severeLine"],
  ["--severe-run", "severeRun"],
  ["--severe-block-lines", "severeBlockLines"],
  ["--severe-block-chars", "severeBlockChars"],
  ["--move-chars", "moveChars"],
  ["--move-lines", "moveLines"],
]);

function usageError(msg) {
  console.error(msg);
  process.exit(2);
}

function parseArgs(argv) {
  const args = {
    roots: [],
    excludes: [],
    format: "text",
    out: null,
    failOn: null,
    typescript: null,
    baseline: null,
    writeBaseline: null,
    baselineMin: LEVELS.WARN,
    cfg: { ...DEFAULTS },
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) usageError(`missing value for ${a}`);
      return argv[++i];
    };
    if (a === "--root") args.roots.push(next());
    else if (a === "--exclude") args.excludes.push(next());
    else if (a === "--format") args.format = next();
    else if (a === "--out") args.out = next();
    else if (a === "--fail-on") args.failOn = next();
    else if (a === "--baseline") args.baseline = next();
    else if (a === "--write-baseline") args.writeBaseline = next();
    else if (a === "--baseline-min") args.baselineMin = next();
    else if (a === "--typescript") args.typescript = next();
    else if (INT_FLAGS.has(a)) {
      const raw = next();
      if (!/^\d+$/.test(raw)) usageError(`invalid integer for ${a}: ${raw}`);
      args.cfg[INT_FLAGS.get(a)] = Number(raw);
    } else if (a === "--help" || a === "-h") {
      console.log(
        "Usage: node audit_comments_ts.mjs [--root DIR]... [--exclude DIR]... " +
          "[--format text|md|tsv] [--out FILE] [--fail-on warn|severe|move] " +
          "[--baseline FILE] [--write-baseline FILE] [--baseline-min warn|severe|move] " +
          "[--line N] [--run N] [--block-lines N] [--block-chars N] " +
          "[--severe-line N] [--severe-run N] [--severe-block-lines N] [--severe-block-chars N] " +
          "[--move-chars N] [--move-lines N] [--typescript PATH]",
      );
      process.exit(0);
    } else {
      usageError(`unknown argument: ${a}`);
    }
  }
  if (!VALID_FORMATS.has(args.format)) usageError(`invalid --format: ${args.format}`);
  if (args.failOn !== null && !(args.failOn in LEVEL_RANK)) {
    usageError(`invalid --fail-on: ${args.failOn} (expected warn, severe, or move)`);
  }
  if (!(args.baselineMin in LEVEL_RANK)) {
    usageError(`invalid --baseline-min: ${args.baselineMin} (expected warn, severe, or move)`);
  }
  if (!args.roots.length) args.roots.push(".");
  return args;
}

function loadTypeScript(args) {
  const fromCwd = createRequire(path.join(process.cwd(), "package.json"));
  const candidates = [
    args.typescript,
    process.env.TS_PATH,
    "typescript",
  ].filter(Boolean);
  for (const c of candidates) {
    const spec =
      path.isAbsolute(c) || c.startsWith("./") || c.startsWith("../")
        ? path.resolve(process.cwd(), c)
        : c;
    try {
      return require(spec);
    } catch {
      try {
        return fromCwd(spec);
      } catch {
        // try the next candidate
      }
    }
  }
  console.error(
    "typescript not found. Install it (npm i -D typescript) or pass " +
      "--typescript /path/to/node_modules/typescript",
  );
  process.exit(2);
}

function walk(root, excludes) {
  const out = [];
  const stack = [root];
  while (stack.length) {
    const dir = stack.pop();
    let entries;
    try {
      entries = fs.readdirSync(dir, { withFileTypes: true });
    } catch {
      continue;
    }
    for (const e of entries) {
      const p = path.join(dir, e.name);
      if (e.isDirectory()) {
        if (excludes.has(e.name) || e.name.endsWith(".wt")) continue;
        stack.push(p);
      } else if (e.isFile()) {
        out.push(p);
      }
    }
  }
  return out;
}

const TS_FILE = /\.(ts|tsx|mts|cts)$/;

function main() {
  const args = parseArgs(process.argv.slice(2));
  const ts = loadTypeScript(args);
  const excludes = new Set([...EXCLUDES, ...args.excludes]);

  const starts = (text) => {
    const s = [0];
    for (let i = 0; i < text.length; i++) if (text[i] === "\n") s.push(i + 1);
    return s;
  };
  const lineOf = (s, pos) => {
    let lo = 0;
    let hi = s.length - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (s[mid] <= pos) lo = mid;
      else hi = mid - 1;
    }
    return lo + 1;
  };

  const clean = (raw, kind) => {
    if (kind === "line") return raw.replace(/^\/\/+/, "").trim();
    return raw
      .replace(/^\/\*+/, "")
      .replace(/\*+\/$/, "")
      .split("\n")
      .map((l) => l.trim().replace(/^\*+/, "").trim())
      .join("\n")
      .trim();
  };

  const preview = (s) => s.replace(/\s+/g, " ").trim().slice(0, 120);

  const fingerprint = (file, kind, body) => {
    const norm = body.split(/\s+/).filter(Boolean).join(" ");
    return createHash("sha256").update(`${file}\t${kind}\t${norm}`).digest("hex").slice(0, 16);
  };

  const rows = [];
  for (const root of args.roots) {
    for (const file of walk(root, excludes)) {
      if (!TS_FILE.test(file) || file.endsWith(".d.ts")) continue;
      let text;
      try {
        text = fs.readFileSync(file, "utf8");
        if (text.length > 2_000_000) continue;
      } catch {
        continue;
      }
      const s = starts(text);
      const sf = ts.createSourceFile(
        file,
        text,
        ts.ScriptTarget.Latest,
        true,
        file.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS,
      );
      const seen = new Set();
      const ranges = [];
      const add = (rs) => {
        if (!rs) return;
        for (const r of rs) {
          if (seen.has(r.pos)) continue;
          seen.add(r.pos);
          ranges.push(r);
        }
      };
      add(ts.getLeadingCommentRanges(text, 0));
      const visit = (node) => {
        add(ts.getLeadingCommentRanges(text, node.getFullStart()));
        add(ts.getTrailingCommentRanges(text, node.getEnd()));
        node.forEachChild(visit);
      };
      visit(sf);
      add(ts.getLeadingCommentRanges(text, sf.endOfFileToken.getFullStart()));
      ranges.sort((a, b) => a.pos - b.pos);

      let run = [];
      const flush = (endLine) => {
        if (!run.length) return;
        const start = run[0].line;
        const body = run.map((r) => r.text).join("\n");
        const kind = run.length >= 2 ? "run" : "line";
        push(kind, start, endLine, body);
        run = [];
      };
      const isContract = (kind, body) =>
        kind === "block" && /^\s*@(?:param|returns?|throws|yields|template|typeParam)\b/m.test(body);
      const push = (kind, start, end, body) => {
        body = body.trim();
        if (!body || LICENSE.test(body)) return;
        const lines = end - start + 1;
        const chars = body.length;
        const movable = !isContract(kind, body);
        const cfg = args.cfg;
        let level = null;
        if (movable && kind !== "line" && (chars > cfg.moveChars || lines >= cfg.moveLines)) {
          level = LEVELS.MOVE;
        } else if (kind === "line") {
          if (chars > cfg.severeLine) level = LEVELS.SEVERE;
          else if (chars > cfg.line) level = LEVELS.WARN;
        } else if (kind === "run") {
          if (lines >= cfg.severeRun || (!movable && chars > cfg.moveChars)) level = LEVELS.SEVERE;
          else if (lines >= cfg.run) level = LEVELS.WARN;
        } else {
          if (lines >= cfg.severeBlockLines || chars > cfg.severeBlockChars) level = LEVELS.SEVERE;
          else if (lines >= cfg.blockLines || chars > cfg.blockChars) level = LEVELS.WARN;
        }
        if (level) {
          rows.push([level, "ts", kind, start, end, chars, file, preview(body), fingerprint(file, kind, body)]);
        }
      };

      for (const r of ranges) {
        const start = lineOf(s, r.pos);
        const end = lineOf(s, Math.max(r.pos, r.end - 1));
        const raw = text.slice(r.pos, r.end);
        const isLine = r.kind === ts.SyntaxKind.SingleLineCommentTrivia;
        if (isLine) {
          const ownLine = text.slice(s[start - 1], r.pos).trim() === "";
          const body = clean(raw, "line");
          if (DIRECTIVE.test(body)) {
            flush(run.length ? run[run.length - 1].line : 0);
            run = [];
            continue;
          }
          if (ownLine) {
            if (run.length && start === run[run.length - 1].line + 1) {
              run.push({ line: start, text: body });
            } else {
              flush(run.length ? run[run.length - 1].line : 0);
              run = [{ line: start, text: body }];
            }
          } else {
            flush(run.length ? run[run.length - 1].line : 0);
            run = [];
            if (body) push("line", start, end, body);
          }
        } else {
          flush(run.length ? run[run.length - 1].line : 0);
          run = [];
          const body = clean(raw, "block");
          if (body && !DIRECTIVE.test(body)) push("block", start, end, body);
        }
      }
      flush(run.length ? run[run.length - 1].line : 0);
    }
  }

  if (args.writeBaseline) {
    const floor = LEVEL_RANK[args.baselineMin];
    const filtered = rows
      .filter((r) => LEVEL_RANK[r[0]] >= floor)
      .sort((a, b) => (a[6] < b[6] ? -1 : a[6] > b[6] ? 1 : a[3] - b[3]));
    const lines = ["# comment-hygiene baseline v1"];
    for (const r of filtered) {
      lines.push(`${r[8]}\t${r[1]}\t${r[2]}\t${r[3]}-${r[4]}\t${r[5]}\t${r[6]}`);
    }
    fs.writeFileSync(args.writeBaseline, lines.join("\n") + "\n");
    console.error(`wrote ${args.writeBaseline} with ${filtered.length} findings`);
    return;
  }

  let suppressed = 0;
  if (args.baseline) {
    let content = "";
    try {
      content = fs.readFileSync(args.baseline, "utf8");
    } catch (err) {
      if (err && err.code !== "ENOENT") throw err;
    }
    const known = new Set(
      content
        .split("\n")
        .filter((l) => l.trim() && !l.startsWith("#"))
        .map((l) => l.split("\t")[0]),
    );
    const before = rows.length;
    const kept = rows.filter((r) => !known.has(r[8]));
    suppressed = before - kept.length;
    rows.length = 0;
    rows.push(...kept);
  }

  const rank = { move: 0, severe: 1, warn: 2 };
  rows.sort((a, b) => rank[a[0]] - rank[b[0]] || b[5] - a[5]);
  let report = "";
  if (args.format === "tsv") {
    report =
      "severity\tlang\tkind\tlines\tchars\tfile\tpreview\n" +
      rows
        .map((r) => `${r[0]}\t${r[1]}\t${r[2]}\t${r[3]}-${r[4]}\t${r[5]}\t${r[6]}\t${r[7]}`)
        .join("\n");
  } else if (args.format === "md") {
    report =
      "| severity | lang | kind | lines | chars | location | preview |\n" +
      "|---|---|---|---|---|---|---|\n" +
      rows
        .map(
          (r) =>
            `| ${r[0]} | ${r[1]} | ${r[2]} | ${r[3]}-${r[4]} | ${r[5]} | \`${r[6]}:${r[3]}\` | ${r[7].replaceAll("|", "/")} |`,
        )
        .join("\n");
  } else {
    report = rows
      .map(
        (r) =>
          `${r[0].padEnd(6)} ${r[1].padEnd(2)} ${r[2].padEnd(9)} ${String(r[3]).padStart(5)}-${String(r[4]).padEnd(5)} ${String(r[5]).padStart(6)}c  ${r[6]}:${r[3]}  ${r[7]}`,
      )
      .join("\n");
  }
  if (args.out) fs.writeFileSync(args.out, report + "\n");
  else process.stdout.write(report + "\n");

  const moved = rows.filter((r) => r[0] === LEVELS.MOVE).length;
  const severe = rows.filter((r) => r[0] === LEVELS.SEVERE).length;
  const files = new Set(rows.map((r) => r[6])).size;
  const note = suppressed ? `, ${suppressed} baselined` : "";
  console.error(`\n${rows.length} findings (${moved} move, ${severe} severe) in ${files} files${note}`);
  if (args.failOn && rows.some((r) => LEVEL_RANK[r[0]] >= LEVEL_RANK[args.failOn])) process.exit(1);
}

main();
