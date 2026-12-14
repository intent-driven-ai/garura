'use strict';
// Command standard rule 4, ADR 076: an agent or skill that uses the context tool points to its
// shared guide and carries no pasted protocol; the tool's old name, the memory tool, is a warning.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const { check, checkText, MISSING, PASTED, OLD } = require('../lib/rules/context-reading');
const discover = require('../lib/discover');

let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }
function rules(text) { return checkText('a.md', text, 'a').map((v) => `${v.rule}:${v.line}`); }

const FM = '---\nname: thing-keeper\ndescription: x\n---\n';
const POINTS = 'Read context only as the guide says: `.claude/rules/garura-context.md`.\n';
const PASTED_STEPS = '## Context Reading Protocol\n\nYou read context only through the context tool.\n\n' +
  '1. **Find** what the task needs:\n\n   ```\n   python3 .garura/core/tools/context/context.py find --glob "x"\n   ```\n' +
  '2. **Copy** each file.\n\n## Input Contract\n';
const ONE_LINER = "   | python3 -c 'import json,os,sys; a=json.load(sys.stdin); open(sys.argv[1], \"w\").write(a[\"text\"])' x\n";

t('an agent that names the context tool and points to the guide passes', rules(`${FM}${POINTS}Use the context tool.\n`), []);
t('the tool guide and a shared reading file also count as the guide',
  [rules(`${FM}Use context.py; see .garura/core/tools/context/GUIDE.md.\n`),
    rules(`${FM}Use context.py; see _shared/context-reading.md.\n`)], [[], []]);
t('an agent that never names the context tool passes', rules(`${FM}Writes code.\n`), []);
t('an agent that calls context.py with no pointer fails, at that line',
  rules(`${FM}Run \`python3 .garura/core/tools/context/context.py find\`.\n`), [`${MISSING}:5`]);
t('an agent that says "the context tool" with no pointer fails',
  rules(`${FM}Reach context only through the Context tool.\n`), [`${MISSING}:5`]);
t('the old memory tool with no pointer fails, and is also a warning',
  rules(`${FM}Run memory.py find.\n`), [`${MISSING}:5`, `${OLD}:5`]);
t('the old memory tool with a pointer is only a warning',
  rules(`${FM}${POINTS}Run memory.py find.\n`), [`${OLD}:6`]);
t('the old guide alone is accepted as a pointer, with a warning',
  rules(`${FM}Use context.py as .claude/rules/garura-memory.md says.\n`), [`${OLD}:5`]);
t('the old name is a warning, not an error',
  checkText('a.md', `${FM}${POINTS}memory.py\n`, 'a').map((v) => v.severity), ['warning']);
t('the pasted steps under the heading fail, even with the pointer',
  rules(`${FM}${POINTS}${PASTED_STEPS}`), [`${PASTED}:10`]);
t('the old heading, Memory Reading Protocol, is the protocol too',
  rules(`${FM}${POINTS}${PASTED_STEPS.replace('## Context', '## Memory')}`), [`${PASTED}:10`]);
t('numbered Find steps under another heading are not the protocol',
  rules(`${FM}${POINTS}## Steps\n1. **Find** the file.\n`), []);
t('a heading inside a code fence does not open the protocol',
  rules(`${FM}${POINTS}\`\`\`\n## Context Reading Protocol\n\`\`\`\n1. **Find** the file.\n`), []);
t('the inline copy command fails, wherever it is',
  rules(`${FM}${POINTS}## Notes\n${ONE_LINER}`), [`${PASTED}:7`]);
t('the missing pointer and the pasted protocol are errors',
  [...new Set(checkText('a.md', `${FM}context tool\n${PASTED_STEPS}${ONE_LINER}`, 'a').map((v) => v.severity))], ['error']);

// --- both layouts, through discover and the command line --------------------
function write(root, rel, text) {
  const full = path.join(root, rel);
  fs.mkdirSync(path.dirname(full), { recursive: true });
  fs.writeFileSync(full, text);
}
const src = fs.mkdtempSync(path.join(os.tmpdir(), 'cr-src-'));
write(src, 'agents/good-keeper.md', `${FM}${POINTS}Use the context tool.\n`);
write(src, 'agents/old-keeper.md', `${FM}${PASTED_STEPS}`);
write(src, 'skills/find-thing/SKILL.md', `${FM}Run context.py read.\n`);
write(src, 'skills/_shared/context-reading.md', `# Context Reading Protocol\n${PASTED_STEPS}`);
const names = (dir, layout) => check(discover(dir, layout)).map((v) => `${path.basename(path.dirname(v.file))}/${path.basename(v.file)}:${v.rule}`).sort();
t('source layout: the agent with the pasted protocol fails twice, the skill with no pointer fails; the shared file is not a part',
  names(src, 'source'), [`agents/old-keeper.md:${MISSING}`, `agents/old-keeper.md:${PASTED}`, `find-thing/SKILL.md:${MISSING}`]);

const proj = fs.mkdtempSync(path.join(os.tmpdir(), 'cr-inst-'));
const claude = path.join(proj, '.claude');
write(claude, 'agents/good-keeper.md', `${FM}${POINTS}Use the context tool.\n`);
write(claude, 'agents/old-keeper.md', `${FM}Use context.py.\n${ONE_LINER}`);
t('installed layout: the agent with no pointer and the copy command fails',
  names(claude, 'installed'), [`agents/old-keeper.md:${MISSING}`, `agents/old-keeper.md:${PASTED}`]);

const index = path.join(__dirname, '..', 'index.js');
let out;
try {
  out = JSON.parse(execFileSync('node', [index, '--layout', 'installed', '--target', claude], { encoding: 'utf8' }));
} catch (err) {
  out = JSON.parse(err.stdout);
}
t('the command line reports the rule',
  out.violations.filter((v) => v.rule.startsWith('context-reading/')).map((v) => v.rule).sort(), [MISSING, PASTED]);

console.log(`\n${passed} passed, 0 failed`);
