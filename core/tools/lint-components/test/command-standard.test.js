'use strict';
// The rules the command standard adds (docs/standards/command-standard.md): command/missing-ice,
// command/too-long, command/missing-check, command/missing-run-manifest, agent/missing-never-receives.
// The tree is test/fixtures/command-standard/:
//   commands/build-work   meets every rule; scripts/fixtures/sample.py has no test, and is no script
//   commands/shape-work   no reference/ice.md; no reference/run.yaml; a script with no test
//   commands/_shared      agent_limits.yaml, with the limits of code-reviewer only
//   commands/fix-work     its run.yaml starts test-reviewer, which has no limits; 151 lines; ice.md has no ## Expectation, no Scenario line, and 61 lines
//   skills/author-spec    250 lines
//   skills/author-tasks   251 lines
//   agents/code-reviewer  has "## Never receives"
//   agents/spec-reviewer  has no Never receives list
//   agents/test-reviewer  121 lines, with a bold "Never receives:" line
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const discover = require('../lib/discover');
const command = require('../lib/rules/command');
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

t('missing-check: a file under scripts/fixtures/ is no script and needs no test',
  command.checkScriptsTested(parts.commands.find((c) => c.name === 'build-work')), []);
const two = fs.mkdtempSync(path.join(os.tmpdir(), 'lint-scripts-'));
fs.mkdirSync(path.join(two, 'scripts'));
fs.writeFileSync(path.join(two, 'SKILL.md'), '# x\n');
fs.writeFileSync(path.join(two, 'scripts', 'run.py'), 'print(1)\n');
fs.writeFileSync(path.join(two, 'scripts', 'plan.py'), 'print(2)\n');
fs.writeFileSync(path.join(two, 'scripts', 'cut.py'), 'print(3)\n');
fs.writeFileSync(path.join(two, 'scripts', 'test_run.py'), 'import os\nimport run  # noqa\nPATH = "cut.py"\n');
const flagged = command.checkScriptsTested({ name: 'shape-work', type: 'command', dir: two, file: path.join(two, 'SKILL.md') });
t('missing-check: a command with scripts and one test is flagged for each script no test imports or names, naming it',
  flagged.map((x) => x.message), ['The command shape-work has the script plan.py with no test_*.py beside it that imports or names it: ' +
    'every script has its own test']);
t('missing-check: a test that imports a module among others, or from it, names it',
  [command.testNames('import json, plan\n', 'plan.py'), command.testNames('from plan import x\n', 'plan.py'),
    command.testNames('import planner\n', 'plan.py')], [true, true, false]);
fs.rmSync(two, { recursive: true, force: true });

// command/missing-run-manifest
t('missing-run-manifest: no run.yaml fails, and so does an agent with no limits; a manifest whose agent has limits passes',
  where('command/missing-run-manifest'), ['commands/fix-work/SKILL.md:error', 'commands/shape-work/SKILL.md:error']);
t('missing-run-manifest names the agent with no limits',
  found.some((v) => v.rule === 'command/missing-run-manifest' && /agent test-reviewer/.test(v.message)), true);
t('missing-run-manifest: view-orchestrator works on no single issue, so it needs none',
  command.checkRunManifest({ name: 'view-orchestrator', dir: '/nowhere', file: '/nowhere/SKILL.md' }, []), []);
t('missing-run-manifest: view-work only reads, so it needs none',
  command.checkRunManifest({ name: 'view-work', dir: '/nowhere', file: '/nowhere/SKILL.md' }, []), []);

// agent/missing-never-receives
t('missing-never-receives: only the agent with no Never receives heading or line fails',
  where('agent/missing-never-receives'), ['agents/spec-reviewer.md:error']);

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
  ['agent/missing-never-receives', 'command/missing-check', 'command/missing-ice',
    'command/missing-run-manifest', 'command/too-long'].every((r) => rules.includes(r)), true);
t('the fixture tree is checked against the linter\'s own naming standard',
  (out.notes || []).some((n) => n.startsWith('naming rules skipped')), false);
let installed;
try {
  installed = JSON.parse(execFileSync('node', [index, '--target', tree, '--layout', 'installed'], { encoding: 'utf8' }));
} catch (err) {
  installed = JSON.parse(err.stdout);
}
t('an installed tree with no --naming has no naming standard, and the output says so',
  (installed.notes || []).some((n) => n.startsWith('naming rules skipped')), true);

// The command line refuses what it cannot check, and says how many parts it read.
function exits(args) {
  try {
    return [0, execFileSync('node', [index, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })];
  } catch (err) {
    return [err.status, String(err.stderr) || String(err.stdout)];
  }
}
t('an unknown option exits 2 and names it',
  exits(['--target', tree, '--bogus']), [2, 'lint-components: unknown option --bogus. Known: --target, --layout, --naming, --output.\n']);
t('an option with no value exits 2', exits(['--target']), [2, 'lint-components: --target needs a value.\n']);
const empty = fs.mkdtempSync(path.join(os.tmpdir(), 'lint-empty-'));
t('an empty folder exits 2 and says where to run it', exits(['--target', empty]),
  [2, `lint-components: no part found at ${empty}. Run it from the repository root with --target core/components.\n`]);
fs.rmSync(empty, { recursive: true, force: true });
t('the summary counts the parts read', out.summary.parts, 8);
const text = exits(['--target', tree, '--output', 'text'])[1];
t('the text summary says how many parts were read', /\d+ errors, \d+ warnings, \d+ infos, 8 parts read\n$/.test(text), true);

console.log(`\n${passed} passed, 0 failed`);
