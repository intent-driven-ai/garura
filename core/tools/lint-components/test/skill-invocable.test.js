'use strict';
// #778: skills are used by commands, never started by a person — a skill with user-invocable: true
// fails. A command is typed by a person — a command without user-invocable: true fails. plays/
// holds only the two admin tools, and loops/ is gone.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { checkSkill, checkCommand, check } = require('../lib/rules/structural');
const discover = require('../lib/discover');
let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }
function skill(invocable) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'skill-'));
  const file = path.join(dir, 'SKILL.md');
  fs.writeFileSync(file, `---\nname: author-thing\ndescription: x\nuser-invocable: ${invocable}\nmodel: opus\nallowed-tools: Read\n---\n\n# author-thing\n\n## Input\nx\n## Process\nx\n## Output\nx\n`);
  return checkSkill({ file, name: 'author-thing', type: 'skill' }).map((v) => v.rule).filter((r) => r === 'structural/skill-user-invocable');
}
t('a skill a person can start fails', skill('true'), ['structural/skill-user-invocable']);
t('a skill only commands use passes', skill('false'), []);

function command(frontmatter) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'command-'));
  const file = path.join(dir, 'SKILL.md');
  fs.writeFileSync(file, `---\n${frontmatter}---\n\n# build-work\n`);
  return checkCommand({ file, name: 'build-work', type: 'command' }).map((v) => v.rule);
}
t('a command a person can type passes', command('name: build-work\ndescription: x\nuser-invocable: true\n'), []);
t('a command with user-invocable: false fails',
  command('name: build-work\ndescription: x\nuser-invocable: false\n'), ['structural/command-not-invocable']);
t('a command with no user-invocable line fails',
  command('name: build-work\ndescription: x\n'), ['structural/command-not-invocable']);
t('a command with no description fails',
  command('name: build-work\nuser-invocable: true\n'), ['structural/missing-frontmatter-field']);

// plays/ and loops/
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'layout-'));
for (const name of ['install-garura', 'uninstall-garura', 'design-slice']) {
  fs.mkdirSync(path.join(root, 'plays', name), { recursive: true });
  fs.writeFileSync(path.join(root, 'plays', name, 'SKILL.md'), `---\nname: ${name}\ndescription: x\nuser-invocable: true\n---\n`);
}
fs.mkdirSync(path.join(root, 'loops', 'loop-spec-code'), { recursive: true });
const parts = discover(root);
t('the admin tools are found as admin, not as commands',
  [parts.admin.map((c) => c.name).sort(), parts.commands], [['install-garura', 'uninstall-garura'], []]);
t('any other play, and a loops/ folder, fail',
  check(parts).map((v) => `${path.relative(root, v.file)}:${v.rule}`).sort(),
  ['loops:structural/loops-not-allowed', 'plays/design-slice/SKILL.md:structural/play-not-allowed']);
console.log(`\n${passed} passed, 0 failed`);
