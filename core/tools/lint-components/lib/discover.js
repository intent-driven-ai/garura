'use strict';

const fs = require('fs');
const path = require('path');

// The two admin tools. They live in plays/ in the source, run from Garura's own repository, and
// are linted as source-only parts, never as commands (command standard, ADR 074).
const ADMIN_TOOLS = new Set(['install-garura', 'uninstall-garura']);

/**
 * Discover all Garura parts under the target directory.
 *
 * Source layout (the default), the components folder:
 *   commands/<name>/SKILL.md   a command a person types (user-invocable: true)
 *   skills/<name>/SKILL.md     a skill a command uses (user-invocable: false)
 *   agents/<name>.md           a persona that works in a fresh context
 *   plays/<name>/SKILL.md      only install-garura and uninstall-garura (admin tools)
 * Folders whose name starts with "_" hold shared files and are not parts.
 *
 * Installed layout (.claude or .agents): commands and skills both sit in skills/<name>/SKILL.md
 * and agents in agents/*.md. The install manifest says which is which when it records it; else
 * a SKILL.md that says `user-invocable: true` is a command, and the rest are skills.
 *
 * @param {string} targetDir - Absolute path to the components folder, or to .claude / .agents
 * @param {'source'|'installed'} [layout]
 * @returns {{
 *   commands: Array<{file: string, name: string, type: 'command', dir: string}>,
 *   skills: Array<{file: string, name: string, type: 'skill', dir: string}>,
 *   agents: Array<{file: string, name: string, type: 'agent'}>,
 *   admin: Array<{file: string, name: string, type: 'admin', dir: string}>,
 *   strayPlays: Array<{file: string, name: string}>,
 *   loopsFolder: string|null
 * }}
 */

// The kind of each installed part, from the install manifest when it records one
// (record.kinds: {".claude/skills/<name>": "command" | "play" | "skill" | "agent"}).
function manifestKinds(targetDir) {
  const root = path.dirname(targetDir);
  const file = path.join(root, '.garura', 'install-manifest.json');
  try {
    const kinds = (JSON.parse(fs.readFileSync(file, 'utf8')).record || {}).kinds || {};
    const out = {};
    for (const [rel, kind] of Object.entries(kinds)) out[path.resolve(root, rel)] = kind;
    return out;
  } catch (err) {
    return {};
  }
}

// With no manifest record, the front matter tells the kind: a person can start a command, and
// never a skill.
function kindFromText(text) {
  const fm = (text.match(/^---\n([\s\S]*?)\n---/) || [])[1] || '';
  if (/^user-invo[ck]able:\s*true\s*$/m.test(fm)) return 'command';
  return 'skill';
}

function partFolders(dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true })
    .filter((e) => e.isDirectory() && !e.name.startsWith('_') && !e.name.startsWith('.'))
    .map((e) => ({ name: e.name, dir: path.join(dir, e.name), file: path.join(dir, e.name, 'SKILL.md') }))
    .filter((p) => fs.existsSync(p.file));
}

function agentFiles(dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true })
    .filter((e) => e.isFile() && e.name.endsWith('.md'))
    .map((e) => ({ file: path.join(dir, e.name), name: e.name.slice(0, -3), type: 'agent' }));
}

function discoverInstalled(targetDir) {
  const recorded = manifestKinds(targetDir);
  const commands = [];
  const skills = [];
  const admin = [];
  for (const p of partFolders(path.join(targetDir, 'skills'))) {
    const text = fs.readFileSync(p.file, 'utf8');
    let kind = recorded[p.dir] || kindFromText(text);
    if (kind === 'play') kind = 'command';
    if (ADMIN_TOOLS.has(p.name)) {
      admin.push({ ...p, type: 'admin', installed: true });
    } else if (kind === 'command') {
      commands.push({ ...p, type: 'command', installed: true });
    } else {
      skills.push({ ...p, type: 'skill', installed: true });
    }
  }
  const agents = agentFiles(path.join(targetDir, 'agents')).map((a) => ({ ...a, installed: true }));
  return { commands, skills, agents, admin, strayPlays: [], loopsFolder: null };
}

function discover(targetDir, layout = 'source') {
  if (layout === 'installed') return discoverInstalled(targetDir);
  const commands = partFolders(path.join(targetDir, 'commands')).map((p) => ({ ...p, type: 'command' }));
  const skills = partFolders(path.join(targetDir, 'skills')).map((p) => ({ ...p, type: 'skill' }));
  const agents = agentFiles(path.join(targetDir, 'agents'));
  const admin = [];
  const strayPlays = [];
  for (const p of partFolders(path.join(targetDir, 'plays'))) {
    if (ADMIN_TOOLS.has(p.name)) admin.push({ ...p, type: 'admin' });
    else strayPlays.push({ file: p.file, name: p.name });
  }
  const loops = path.join(targetDir, 'loops');
  return { commands, skills, agents, admin, strayPlays, loopsFolder: fs.existsSync(loops) ? loops : null };
}

module.exports = discover;
module.exports.kindFromText = kindFromText;
module.exports.ADMIN_TOOLS = ADMIN_TOOLS;
