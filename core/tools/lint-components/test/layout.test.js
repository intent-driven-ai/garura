'use strict';
// #1119: a command, skill, agent, shared file or script names no folder outside the layout of .garura/
// (layout/outside-the-layout), and none of the places the commands wrote before it.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { check, scanLine, RULE_ID } = require('../lib/rules/layout');

let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }

function write(root, rel, text) {
  const full = path.join(root, rel);
  fs.mkdirSync(path.dirname(full), { recursive: true });
  fs.writeFileSync(full, text);
}
const refused = (line, script = false) => scanLine(line, script) !== null;

t('a folder under .garura/ outside the layout is refused',
  ['Write `.garura/tasks/plan.md`.', 'Keep it in .garura/product/design/DESIGN.md', 'the specs in .garura/project/specs/',
    'records in .garura/project/issues/12/runs/x.md', '.garura/project/issues/<n>/status/x.json'].map((l) => refused(l)),
  [true, true, true, true, true]);
t('a place from before the layout is refused: at the root, and in an issue',
  ['Read `tasks/plan.md`.', 'a record in docs/adr/001-java.md', 'the design, design/DESIGN.md', 'the model under product/',
    'Write `<I>/status/build-work.json`.', 'the eval in <I>/eval/', 'briefs in issues/*/briefs/build-work'].map((l) => refused(l)),
  [true, true, true, true, true, true, true]);
t('a script that joins an old folder by hand is refused; one that asks places.py passes',
  [refused('path = os.path.join(issue_dir, "runs", name)', true), refused('os.path.join(root, places.path("product", root), "x")', true)],
  [true, false]);
t('the layout, its words, the files beside its folders and paths that only look alike pass',
  ['Write `<arch>/DESIGN.md` and `<specs>/plan.md`.', '.garura/product/arch/adr/001-java.md', '.garura/project/issues/<n>/evidence/eval/',
    '.garura/project/issues/12/context/briefs/build-work/x.md', '.garura/install-manifest.json', '.garura/project/agent-usage.json',
    '.garura/project/issues/12/issue.md', 'see https://example.com/design/tokens', 'src/product/cart.py', '.garura/core/tools/context/',
    '.garura/copies/12/web-app/', '.garura/CLAUDE.md', 'present("docs/adr")  # (not Garura\'s)', 'the design under .garura/. The run'].map((l) => refused(l)),
  Array(14).fill(false));

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'layout-'));
write(dir, 'commands/do-thing/SKILL.md', '---\nname: do-thing\n---\nWrite `tasks/plan.md`.\nWrite `<specs>/plan.md`.\n');
write(dir, 'commands/do-thing/scripts/run.py', 'OUT = os.path.join(issue, "status", "x.json")\n');
write(dir, 'commands/do-thing/scripts/test_run.py', 'write("product/README.md")\n');
write(dir, 'commands/do-thing/scripts/fixtures/a.json', '{"file": "design/DESIGN.md"}\n');
write(dir, 'skills/_shared/note.md', 'Keep it in .garura/project/issues/<n>/runs/.\n');
write(dir, 'agents/thing-keeper.md', '---\nname: thing-keeper\n---\nNever open docs/adr/.\n');
write(dir, 'plays/install-garura/SKILL.md', '---\nname: install-garura\n---\nMoves product/ to .garura/product/product/.\n');
const found = check(dir, 'source').map((v) => `${path.relative(dir, v.file)}:${v.line}`).sort();
t('in a command, a script, a shared file and an agent it is an error; the install, dev tests and fixtures pass',
  found, ['agents/thing-keeper.md:4', 'commands/do-thing/SKILL.md:4', 'commands/do-thing/scripts/run.py:1', 'skills/_shared/note.md:1']);
t('the rule id is layout/outside-the-layout, an error', [...new Set(check(dir, 'source').map((v) => `${v.rule}/${v.severity}`))], [`${RULE_ID}/error`]);

console.log(`layout: ${passed} passed`);
