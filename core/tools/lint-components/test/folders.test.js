'use strict';
// folders/own-folder: a script gets the home and the code from where.py, and guesses neither (#1206).
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { check, RULE_ID, OWED } = require('../lib/rules/folders');

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'folders-'));
const write = (rel, text) => { fs.mkdirSync(path.dirname(path.join(dir, rel)), { recursive: true }); fs.writeFileSync(path.join(dir, rel), text); };
write('commands/do-thing/scripts/run.py', 'p = 1\np.add_argument("--repo", default=".")\n');
write('commands/do-thing/scripts/good.py', 'where.arguments(p)\n');
write('commands/do-thing/scripts/test_run.py', 'p.add_argument("--repo")\n');
write('commands/_shared/where.py', 'p.add_argument("--home")\n');
write('skills/do-part/scripts/part.py', "p.add_argument('--root')\n");
const found = check(dir);
assert.deepStrictEqual(found.map((v) => `${path.relative(dir, v.file)}:${v.line} ${v.rule}`).sort(),
  [`commands/do-thing/scripts/run.py:2 ${RULE_ID}`, `skills/do-part/scripts/part.py:1 ${RULE_ID}`]);

// the list of what is owed names only scripts that are there and still take a folder of their own, so it gets shorter with each step
const source = path.join(__dirname, '..', '..', '..', 'components', 'commands');
for (const name of OWED) {
  const file = path.join(source, name);
  assert.ok(fs.existsSync(file) && /add_argument\(\s*["']--(?:repo|root|project)["']/.test(fs.readFileSync(file, 'utf8')), `${name} is owed no more: take it off the list`);
}
console.log('folders: passed');
