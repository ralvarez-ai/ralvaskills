import { m } from 'motion/react';
import { useState } from 'react';

import { CodeRegion, Eyebrow, Panel, Section, Tag } from '../components/ui';
import { rskNewClaudeMd } from '../data/facts';
import { SPRING_SNAPPY, useCanMotion } from '../lib/motion';

type FilePhase = 'all' | 'new' | 'install';

const CLAUDE_LINES = rskNewClaudeMd.split('\n');

const NEW_FILES: [string, string, number[]?][] = [
  ['.rsk/rsk.mod', 'The manifest: which tools, which skills, which are pinned. Commit it.'],
  ['.rsk/CLAUDE.md', 'Imports for pinned skills; empty until you pin one. Commit it.', [1]],
  [
    'CLAUDE.md',
    'Starts with @AGENTS.md, then @.rsk/CLAUDE.md, then a short note for the agent.',
    [0, 1, 3, 4, 5, 6, 7],
  ],
  ['AGENTS.md', 'A skeleton, only when the project has none. An existing one is never touched.', [0]],
  ['.mcp.json', 'Registers rsk mcp for Claude Code.', [6]],
  ['opencode.json', 'Registers rsk mcp for OpenCode.'],
  [
    '.agents/mcp_config.json',
    'Registers rsk mcp for Antigravity. Kimi, Droid, Gemini, Qwen, Cursor and Amp write their own file; the README lists all ten.',
  ],
];

const INSTALL_FILES: [string, string][] = [
  ['.rsk/rsk.lock', 'Exact versions and sources. Commit it, like go.sum.'],
  ['.claude/skills/<name>', 'A symlink into rsk’s cache under ~/.config/rsk/. OpenCode reads the same folder.'],
  [
    '.agents/skills/<name>',
    'The shared Agent Skills path: Codex, Antigravity, Kimi, Droid, Gemini, Qwen, Cursor and Amp read it, so one link serves them all.',
  ],
];

const PHASE_OPTIONS: { id: FilePhase; label: string }[] = [
  { id: 'all', label: 'All (10)' },
  { id: 'new', label: 'rsk new (7)' },
  { id: 'install', label: 'rsk install (3)' },
];

export function Files() {
  const canMotion = useCanMotion();
  const [phase, setPhase] = useState<FilePhase>('all');
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [hoveredFile, setHoveredFile] = useState<string | null>(null);
  const activeFile = hoveredFile ?? selectedFile;

  const litLines = new Set<number>(activeFile ? (NEW_FILES.find(([p]) => p === activeFile)?.[2] ?? []) : []);

  return (
    <Section id="files" labelledBy="a-files-h">
      <div className="container manifest-section">
        <div className="reveal">
          <div className="rule" aria-hidden="true" />
          <Eyebrow reveal={false}>Before and after</Eyebrow>
          <h2 id="a-files-h">
            What <code>rsk new</code> actually writes.
          </h2>
          <p className="lede">
            Six files in the project root and <code>.rsk/</code>, from a real run on a three-file Go project. Installing
            adds the lock and the links. Select a linked file to highlight the matching lines in <code>CLAUDE.md</code>.
          </p>

          <fieldset
            className={`tier-filter${canMotion ? ' has-spring-pill' : ''}`}
            aria-label="Filter file tree by phase"
          >
            {PHASE_OPTIONS.map((opt) => {
              const selected = phase === opt.id;
              return (
                <button
                  key={opt.id}
                  type="button"
                  className="tier-filter__btn"
                  aria-pressed={selected}
                  onClick={() => setPhase(opt.id)}
                >
                  {selected && canMotion ? (
                    <m.span
                      layoutId="files-phase-pill"
                      className="tier-filter__pill"
                      transition={SPRING_SNAPPY}
                      aria-hidden="true"
                    />
                  ) : null}
                  {opt.label}
                </button>
              );
            })}
          </fieldset>

          <div className={`file-tree-group${phase === 'install' ? ' is-muted' : ''}`}>
            <p className="step-label">
              rsk new <Tag tone="readonly">real run</Tag>
            </p>
            <ul className="file-tree" aria-label="Files after rsk new">
              {['go.mod', 'Dockerfile', 'cmd/demo/main.go'].map((path) => (
                <li key={path}>
                  <span aria-hidden="true" />
                  <span className="file-tree__own">{path}</span>
                  <span className="file-tree__note">yours, untouched</span>
                </li>
              ))}
              {NEW_FILES.map(([path, note, lines]) => {
                const isLit = activeFile === path;
                return (
                  <li
                    key={path}
                    className={isLit ? 'is-lit' : undefined}
                    onPointerEnter={() => lines && setHoveredFile(path)}
                    onPointerLeave={() => lines && setHoveredFile(null)}
                  >
                    <span className="gutter" aria-hidden="true">
                      +
                    </span>
                    <span>
                      {lines ? (
                        <button
                          type="button"
                          className="file-tree__btn"
                          aria-pressed={selectedFile === path}
                          onClick={() => setSelectedFile((cur) => (cur === path ? null : path))}
                        >
                          {path}
                        </button>
                      ) : (
                        path
                      )}
                      <span className="sr-only"> (new)</span>
                    </span>
                    <span className="file-tree__note">{note}</span>
                  </li>
                );
              })}
            </ul>
          </div>

          <div className={`file-tree-group${phase === 'new' ? ' is-muted' : ''}`}>
            <p className="step-label">
              rsk install go-grpc <Tag tone="sample">from the code</Tag>
            </p>
            <ul className="file-tree" aria-label="Files added by rsk install">
              {INSTALL_FILES.map(([path, note]) => (
                <li key={path}>
                  <span className="gutter" aria-hidden="true">
                    +
                  </span>
                  <span>
                    {path}
                    <span className="sr-only"> (new)</span>
                  </span>
                  <span className="file-tree__note">{note}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="reveal claude-panel">
          <Panel
            title={activeFile ? `CLAUDE.md · linked from ${activeFile}` : 'CLAUDE.md, as rsk new wrote it'}
            action={<Tag tone="readonly">real</Tag>}
            flush
          >
            <CodeRegion className="panel__body" label="CLAUDE.md written by rsk new: what it writes">
              {CLAUDE_LINES.map((line, i) => (
                <span
                  // biome-ignore lint/suspicious/noArrayIndexKey: static file lines with empty separator rows
                  key={i}
                  className={`claude-line${litLines.has(i) ? ' is-lit' : ''}`}
                >
                  {line || ' '}
                </span>
              ))}
            </CodeRegion>
          </Panel>
          <p style={{ marginTop: 16, color: 'var(--text-muted)', fontSize: 'var(--text-sm)' }}>
            <code>@AGENTS.md</code> stays the first line so the guide you wrote loads before anything rsk generates.{' '}
            <code>rsk destroy</code> removes the note and the MCP registration and leaves <code>AGENTS.md</code> alone.
          </p>
        </div>
      </div>
    </Section>
  );
}
