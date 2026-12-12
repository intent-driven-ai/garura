'use strict';
// Fixtures for lib/rules/naming.js (ADR 046, ADR 066, ADR 073): one passing and one failing name per rule.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { checkName, check, standardFile } = require('../lib/rules/naming');
const STANDARD = {
  industry_terms: ['pr', 'ux', 'tech', 'env'], reserved: ['plan', 'review', 'design', 'run', 'focus', 'ship'],
  play: {
    roles: { specifier: ['specify', 'learn'], designer: ['design'], builder: ['build', 'fix'], orchestrator: ['shape', 'view'] },
    no_role: ['review', 'merge', 'install', 'uninstall'],
    one_word: ['next'],
  },
  skill: { verbs: { author: '', check: '' }, exceptions: ['platform-adapter'] },
  agent: { roles: ['keeper', 'reviewer'] },
};
const rules = (type, name) => checkName({ type, name, file: 'x' }, STANDARD).map((v) => v.rule);
let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }

t('a command with a role verb passes', rules('command', 'specify-product'), []);
t('a command with a no-role verb passes', rules('command', 'merge-work'), []);
t('a command with no play verb fails', rules('command', 'vision'), ['naming-command']);
t('a command with a skill verb fails', rules('command', 'author-spec'), ['naming-command']);
t('a command with a verb and no object fails', rules('command', 'build'), ['naming-command']);
t('the named one-word command passes', rules('command', 'next'), []);
t('a command that starts with a built-in passes', rules('command', 'review-work'), []);
t('a command named design-<object> passes', rules('command', 'design-tech'), []);
t('a built-in name fails', rules('command', 'focus'), ['naming-reserved', 'naming-command']);
t('ship is reserved', rules('command', 'ship'), ['naming-reserved', 'naming-command']);
t('a shortened word fails', rules('command', 'design-arch'), ['naming-shortened']);
t('an allowed short word passes', rules('command', 'design-env'), []);
t('an industry term passes', rules('command', 'design-ux'), []);
t('an admin tool is named like a command', [rules('admin', 'install-garura'), rules('admin', 'garura-install')],
  [[], ['naming-command']]);
t('with no roles the play.verbs keys are the command verbs',
  checkName({ type: 'command', name: 'shape-work', file: 'x' }, { play: { verbs: { shape: '' } } }).map((v) => v.rule), []);
t('a skill with a skill verb passes', rules('skill', 'author-slice'), []);
t('a skill with no skill verb fails', rules('skill', 'draft-rca'), ['naming-skill']);
t('a skill with a command verb fails', rules('skill', 'build-work'), ['naming-skill']);
t('the named skill exception passes', rules('skill', 'platform-adapter'), []);
t('an agent <domain>-<role> passes', rules('agent', 'code-reviewer'), []);
t('an agent with no role fails', rules('agent', 'adr-thing'), ['naming-agent']);
t('an agent that is only a role fails', rules('agent', 'reviewer'), ['naming-agent']);
t('upper case fails', rules('skill', 'Author-x'), ['naming-shape', 'naming-skill']);

// Duplicates across commands, skills, agents and admin tools.
const dup = check({
  commands: [{ type: 'command', name: 'build-work', file: 'a' }],
  skills: [{ type: 'skill', name: 'build-work', file: 'b' }],
  agents: [], admin: [],
}, '/nowhere', { naming: writeStandard() }).map((v) => `${v.file}:${v.rule}`);
t('a skill with the name of a command is a duplicate', dup.includes('b:naming-duplicate'), true);

// Where the standard is found: context/ first, the old memory/ place while the folder is renamed.
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'naming-'));
fs.mkdirSync(path.join(root, 'memory', 'standards', 'rules'), { recursive: true });
fs.writeFileSync(path.join(root, 'memory', 'standards', 'rules', 'naming.yaml'), 'reserved: []\n');
t('with only memory/ the old naming file is used',
  standardFile(root), path.join(root, 'memory', 'standards', 'rules', 'naming.yaml'));
fs.mkdirSync(path.join(root, 'context', 'standards', 'rules'), { recursive: true });
fs.writeFileSync(path.join(root, 'context', 'standards', 'rules', 'naming.yaml'), 'reserved: []\n');
t('with context/ the new naming file is used',
  standardFile(root), path.join(root, 'context', 'standards', 'rules', 'naming.yaml'));
t('the installed layout with no --naming has no standard', standardFile(root, { layout: 'installed' }), null);

function writeStandard() {
  const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'naming-std-')), 'naming.yaml');
  fs.writeFileSync(f, 'play:\n  roles: { builder: [build] }\nskill:\n  verbs: { author: x }\nagent:\n  roles: [keeper]\nreserved: []\n');
  return f;
}
console.log(`\n${passed} passed, 0 failed`);
