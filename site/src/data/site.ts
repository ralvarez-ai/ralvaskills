import type { NavItem } from '../components/Header';
import type { RailItem } from '../components/Rail';
import type { FilmStepOption } from '../components/ui/FilmControl';

export type ApprovalState = 'pending' | 'allowed' | 'denied';
export type FilePhase = 'all' | 'new' | 'install';
export type ToolTier = 'all' | 'ro' | 'de' | 'res';

/** Teal & Sand browser chrome colors (matches index.html <meta name="theme-color">). */
export const THEME_COLORS = {
  light: '#f6f1e7',
  dark: '#0d1514',
} as const;

export const NAV_ITEMS: NavItem[] = [
  { label: 'How it works', href: '#top', optional: true },
  { label: 'Catalogue', href: '#catalogue', optional: true },
  { label: 'Trade-off', href: '#trade', optional: true },
  { label: 'Install', href: '#start' },
];

export const PAGE_SECTIONS: RailItem[] = [
  { id: 'top', label: 'The loop' },
  { id: 'writes', label: 'What it writes' },
  { id: 'files', label: 'rsk new' },
  { id: 'catalogue', label: 'Catalogue' },
  { id: 'tools', label: 'Tools' },
  { id: 'profile', label: 'Detection' },
  { id: 'this-repo', label: 'Real file' },
  { id: 'commands', label: 'Commands' },
  { id: 'trade', label: 'Trade-off' },
  { id: 'start', label: 'Install' },
  { id: 'faq', label: 'FAQ' },
];

export const HERO_STEPS: FilmStepOption[] = [
  { label: '01 Profile', at: 1300, phase: 1 },
  { label: '02 Approve', at: 3200, phase: 2 },
  { label: '03 Install', at: 5900, phase: 3 },
];

export const MANIFEST_STEPS: FilmStepOption[] = [
  { label: '01 rsk new', at: 1300, phase: 1 },
  { label: '02 install_skills', at: 3700, phase: 2 },
  { label: '03 rsk pin', at: 5400, phase: 3 },
];

export const UNTOUCHED_FILES = ['go.mod', 'Dockerfile', 'cmd/demo/main.go'] as const;

export const NEW_FILES: readonly (readonly [string, string, (readonly number[])?])[] = [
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

export const INSTALL_FILES: readonly (readonly [string, string])[] = [
  ['.rsk/rsk.lock', 'Exact versions and sources. Commit it, like go.sum.'],
  ['.claude/skills/<name>', 'A symlink into rsk’s cache under ~/.config/rsk/. OpenCode reads the same folder.'],
  [
    '.agents/skills/<name>',
    'The shared Agent Skills path: Codex, Antigravity, Kimi, Droid, Gemini, Qwen, Cursor and Amp read it, so one link serves them all.',
  ],
];

export const FILE_PHASE_OPTIONS: readonly { id: FilePhase; label: string }[] = [
  { id: 'all', label: 'All (10)' },
  { id: 'new', label: 'rsk new (7)' },
  { id: 'install', label: 'rsk install (3)' },
];

export const TOOL_ANNOTATIONS = {
  ro: 'readOnlyHint: true\ndestructiveHint: false\nidempotentHint: true',
  de: 'readOnlyHint: false\ndestructiveHint: true\n_meta: anthropic/\n  requiresUserInteraction',
} as const;

export const TOOL_TIER_OPTIONS: readonly { id: ToolTier; label: string }[] = [
  { id: 'all', label: 'All (10)' },
  { id: 'ro', label: 'Read-only (6)' },
  { id: 'de', label: 'Write-guarded (3)' },
  { id: 'res', label: 'Resource (1)' },
];
