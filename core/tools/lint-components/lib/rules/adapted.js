'use strict';

// adapted/missing-attribution (command standard, "Practice adapted from Addy Osmani's
// agent-skills"; ADR 077). Any file under the components folder that names "agent-skills" is
// taken as adapted from it, and must start with the line
//   Adapted from addyosmani/agent-skills@57d90c8 <path> (MIT)
// "Start" means the first line that is not blank, after the front matter when the file has one
// (a SKILL.md must open with its front matter). A comment marker before the line is allowed
// (#, //, <!--), so a script can carry it too. Dev tests, caches and node_modules are not read.
const fs = require('fs');
const path = require('path');

const RULE_ID = 'adapted/missing-attribution';
const MARK = 'Adapted from addyosmani/agent-skills@57d90c8';
const NAMES_SOURCE = /agent-skills/;
const TEXT_EXT = new Set(['.md', '.py', '.js', '.yaml', '.yml', '.json', '.sh', '.txt', '']);

function filesUnder(dir) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name === '__pycache__' || e.name === 'node_modules' || e.name.startsWith('.')) continue;
    const full = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...filesUnder(full));
    else if (e.isFile() && TEXT_EXT.has(path.extname(e.name))) out.push(full);
  }
  return out;
}

// The first line that is not blank, after any front matter, with a comment marker taken off.
function openingLine(text) {
  let lines = text.split('\n');
  if (lines[0] === '---') {
    const end = lines.indexOf('---', 1);
    if (end > 0) lines = lines.slice(end + 1);
  }
  if (lines[0] && lines[0].startsWith('#!')) lines = lines.slice(1);
  const first = lines.find((l) => l.trim() !== '');
  if (first === undefined) return '';
  return first.trim().replace(/^(?:#+|\/\/+|<!--)\s*/, '');
}

function checkText(file, text) {
  if (!NAMES_SOURCE.test(text)) return [];
  if (openingLine(text).startsWith(MARK)) return [];
  const i = text.split('\n').findIndex((l) => NAMES_SOURCE.test(l));
  return [{
    file,
    rule: RULE_ID,
    severity: 'error',
    message: `This file names agent-skills but does not start with "${MARK} <path> (MIT)". ` +
      'Put that line first (after the front matter), or take out the mention if nothing here is adapted.',
    line: i + 1,
  }];
}

/**
 * @param {string} targetDir - the components folder (source) or .claude / .agents (installed)
 */
function check(targetDir) {
  let out = [];
  for (const file of filesUnder(targetDir)) {
    if (/^test_.*\.py$/.test(path.basename(file)) || /\.test\.js$/.test(file)) continue;
    // Index and design pages list the adapted files without being adapted themselves.
    if (/^_(index|DESIGN|TEMPLATE)\.md$/.test(path.basename(file))) continue;
    out = out.concat(checkText(file, fs.readFileSync(file, 'utf8')));
  }
  return out;
}

module.exports = { check, checkText, openingLine, RULE_ID, MARK };
