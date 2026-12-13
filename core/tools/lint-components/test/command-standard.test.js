'use strict';
// The rules the command standard adds (docs/standards/command-standard.md): command/missing-ice,
// command/too-long, command/missing-check, command/missing-run-manifest, agent/missing-never-receives,
// adapted/missing-attribution. The tree is test/fixtures/command-standard/:
//   commands/build-work   meets every rule
//   commands/shape-work   no reference/ice.md; no reference/run.yaml; a script with no test
//   commands/_shared      agent_limits.yaml, with the limits of code-reviewer only
//   commands/fix-work     its run.yaml starts test-reviewer, which has no limits; 151 lines; ice.md has no ## Expectation, no Scenario line, and 61 lines
//   skills/author-spec    250 lines, adapted, with the mark
//   skills/author-tasks   251 lines, names agent-skills with no mark; its script has the mark
//   agents/code-reviewer  has "## Never receives"
//   agents/spec-reviewer  has no Never receives list
//   agents/test-reviewer  121 lines, with a bold "Never receives:" line
const assert = require('assert');
const path = require('path');
const { execFileSync } = require('child_process');
const discover = require('../lib/discover');
const command = require('../lib/rules/command');
const adapted = require('../lib/rules/adapted');
const semantic = require('../lib/rules/semantic');

let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }

const tree = path.join(__dirname, 'fixtures', 'command-standard');
const parts = discover(tree);
const found = command.check(parts);
const where = (rule) => found.filter((v) => v.rule === rule)
  .map((v) => `${path.relative(tree, v.file)}:${v.severity}`).sort();

t('discover finds the commands, skills and agents of the new layout',
  [parts.commands.map((c) => c.name).sort(), parts.skills.map((c) => c.name).sort(), parts.agents.map((c) => c.name).sort()],
  [['build-work', 'fix-work', 'shape-work'], ['author-spec', 'author-tasks'], ['code-reviewer', 'spec-reviewer', 'test-reviewer']]);

// command/missing-ice
t('missing-ice: no ice.md, and an ice.md with no Expectation heading and no Scenario line',
  where('command/missing-ice'),
  ['commands/fix-work/reference/ice.md:error', 'commands/fix-work/reference/ice.md:error', 'commands/shape-work/SKILL.md:error']);
t('missing-ice names the missing heading',
  found.some((v) => v.rule === 'command/missing-ice' && /## Expectation/.test(v.message) && !/## Intent/.test(v.message)), true);

// command/too-long
t('too-long: a command over 150, a skill over 250 and an agent over 120 are errors; ice.md over 60 is a warning',
  where('command/too-long'),
  ['agents/test-reviewer.md:error', 'commands/fix-work/SKILL.md:error', 'commands/fix-work/reference/ice.md:warning',
    'skills/author-tasks/SKILL.md:error']);
t('countLines counts a last line with or without a newline the same',
  [command.countLines('a\nb\n'), command.countLines('a\nb'), command.countLines('')], [2, 2, 0]);

// command/missing-check
t('missing-check: a command with scripts and no test_*.py fails; one with a test, or no scripts, passes',
  where('command/missing-check'), ['commands/shape-work/SKILL.md:error']);

// command/missing-run-manifest
t('missing-run-manifest: no run.yaml fails, and so does an agent with no limits; a manifest whose agent has limits passes',
  where('command/missing-run-manifest'), ['commands/fix-work/SKILL.md:error', 'commands/shape-work/SKILL.md:error']);
t('missing-run-manifest names the agent with no limits',
  found.some((v) => v.rule === 'command/missing-run-manifest' && /agent test-reviewer/.test(v.message)), true);
t('missing-run-manifest: view-work only reads, so it needs none',
  command.checkRunManifest({ name: 'view-work', dir: '/nowhere', file: '/nowhere/SKILL.md' }, []), []);

// agent/missing-never-receives
t('missing-never-receives: only the agent with no Never receives heading or line fails',
  where('agent/missing-never-receives'), ['agents/spec-reviewer.md:error']);

// adapted/missing-attribution
t('missing-attribution: the file that names agent-skills with no mark fails; the marked skill and script pass',
  adapted.check(tree).map((v) => `${path.relative(tree, v.file)}:${v.line}`), ['skills/author-tasks/SKILL.md:15']);
t('the mark may follow a comment marker or a shebang',
  [adapted.checkText('a.py', '#!/usr/bin/env python3\n# Adapted from addyosmani/agent-skills@57d90c8 x (MIT)\n'),
    adapted.checkText('a.md', '<!-- Adapted from addyosmani/agent-skills@57d90c8 x (MIT) -->\n')], [[], []]);
t('the mark must be first: a mark further down fails',
  adapted.checkText('a.md', '# Title\n\nAdapted from addyosmani/agent-skills@57d90c8 x (MIT)\n').length, 1);
t('a file that never names agent-skills passes', adapted.checkText('a.md', '# Title\n'), []);

// semantic: the build-work command names a skill and an agent that exist
t('semantic: a command that names a skill and an agent that exist passes', semantic.check(parts), []);

// The command line runs every new rule on the tree.
const index = path.join(__dirname, '..', 'index.js');
let out;
try {
  out = JSON.parse(execFileSync('node', [index, '--target', tree], { encoding: 'utf8' }));
} catch (err) {
  out = JSON.parse(err.stdout);
}
const rules = [...new Set(out.violations.map((v) => v.rule))].sort();
t('the command line reports each new rule',
  ['adapted/missing-attribution', 'agent/missing-never-receives', 'command/missing-check', 'command/missing-ice',
    'command/missing-run-manifest', 'command/too-long'].every((r) => rules.includes(r)), true);
t('the fixture tree has no naming standard, and the output says so',
  (out.notes || []).some((n) => n.startsWith('naming rules skipped')), true);

console.log(`\n${passed} passed, 0 failed`);
