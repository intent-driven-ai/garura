'use strict';
// #821, #854; command standard: a command asks the person, a skill never does. A command whose
// steps ask a person must point to _shared/asking-a-person.md. The rule runs only while
// skills/_shared/asking-a-person.md exists.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const { checkPart, check, asksAPerson, RULE_ID } = require('../lib/rules/asking-a-person');
let passed = 0;
const madeDirs = [];
function tempDir() {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'asking-'));
  madeDirs.push(d);
  return d;
}
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }

const ASKS = '3. Show the draft, and ask the product owner to type **yes**, or **change: <what>**.\n';
const POINTER = 'Every question asked follows `_shared/asking-a-person.md`.\n';
const OLD_POINTER = 'Every question asked follows `standards/rules/asking-a-person.md`.\n';
const SILENT = '1. Count the files with the script; no one is asked.\n';

function part(kind, name, body, opts = {}) {
  const dir = opts.dir || tempDir();
  const folder = kind === 'command' ? 'commands' : 'skills';
  fs.mkdirSync(path.join(dir, folder, name), { recursive: true });
  const file = path.join(dir, folder, name, 'SKILL.md');
  fs.writeFileSync(file, `---\nname: ${name}\ndescription: ${opts.description || 'x'}\nuser-invocable: ${kind === 'command'}\n---\n\n# ${name}\n\n` +
    `## Steps\n${body}${opts.after || ''}`);
  return { dir, file };
}
function rules(body, opts = {}) {
  const kind = opts.kind || 'command';
  const name = opts.name || 'shape-work';
  const { file } = part(kind, name, body, opts);
  return check({ [kind === 'command' ? 'commands' : 'skills']: [{ file, name, type: kind }] }).map((v) => v.rule);
}

t('a command that asks the person with no pointer fails', rules(ASKS), [RULE_ID]);
t('a command that asks the person with the pointer passes', rules(ASKS + POINTER), []);
t('a command that asks no one passes', rules(SILENT), []);
t('the old path of the rule does not count', rules(ASKS + OLD_POINTER), [RULE_ID]);
t('a skill is never checked: a skill does not ask a person', rules(ASKS, { kind: 'skill', name: 'author-thing' }), []);
t('the signals of asking: ask the user, stop for a person, wait for their yes, a human: key',
  ['Ask the user which file.', 'This stops for a person.', 'It waits for their yes.', 'The stop is `human: plan`.']
    .map(asksAPerson), [true, true, true, true]);
t('asking an agent is not asking a person', asksAPerson('Ask the reviewer agent for its findings.'), false);
t('pointer only under References fails', rules(ASKS, { after: '\n## References\n- ' + POINTER }), [RULE_ID]);
t('asking only under Notes is not a step', rules(SILENT, { after: '\n## Notes\n' + ASKS }), []);
t('pointer only in the front matter fails', rules(ASKS, { description: 'Follows _shared/asking-a-person.md.' }), [RULE_ID]);
t('checkPart names the command',
  checkPart({ file: part('command', 'build-work', ASKS).file, name: 'build-work', type: 'command' })[0].message.includes('"build-work"'), true);

// Through the linter itself: the rule runs only when the shared file exists in the target.
function lint(build, withShared) {
  const dir = tempDir();
  build(dir);
  if (withShared) {
    fs.mkdirSync(path.join(dir, 'skills', '_shared'), { recursive: true });
    fs.writeFileSync(path.join(dir, 'skills', '_shared', 'asking-a-person.md'), '# Asking a person\n');
  }
  let out;
  try {
    out = execFileSync('node', [path.join(__dirname, '..', 'index.js'), '--target', dir], { encoding: 'utf8' });
  } catch (e) { out = e.stdout; }
  const parsed = JSON.parse(out);
  return [parsed.violations.filter((v) => v.rule === RULE_ID).length,
    (parsed.notes || []).some((n) => n.startsWith('asking-a-person rule skipped'))];
}
t('the linter names a command with no pointer (--target)',
  lint((dir) => part('command', 'shape-work', ASKS, { dir }), true), [1, false]);
t('the linter passes a command with the pointer (--target)',
  lint((dir) => part('command', 'shape-work', ASKS + POINTER, { dir }), true), [0, false]);
t('with no shared file the rule is skipped, and the output says so',
  lint((dir) => part('command', 'shape-work', ASKS, { dir }), false), [0, true]);

for (const d of madeDirs) fs.rmSync(d, { recursive: true, force: true });
console.log(`\n${passed} passed, 0 failed`);
