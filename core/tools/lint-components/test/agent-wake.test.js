'use strict';
// #1108: each agent says in its front matter how a command treats it when its job is not finished and the command
// must call it again: `wake: always`, `wake: never` or `wake: at <tokens>`. An agent with none, or with another value, fails.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { checkAgent } = require('../lib/rules/structural');
let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }
function agent(wake) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'agent-'));
  const file = path.join(dir, 'tech-lead.md');
  fs.writeFileSync(file, `---\nname: tech-lead\ndescription: x\nrole: lead\nmodel: opus\ntools:\n  - Read\n${wake === null ? '' : `wake: ${wake}\n`}---\n\n# tech-lead\n`);
  return checkAgent({ file, name: 'tech-lead', type: 'agent' }).map((v) => v.rule).filter((r) => r.startsWith('structural/agent-wake') || r === 'structural/missing-frontmatter-field');
}
t('wake: always passes', agent('always'), []);
t('wake: never passes', agent('never'), []);
t('wake: at a number of tokens passes', agent('at 600000'), []);
t('no wake line fails', agent(null), ['structural/missing-frontmatter-field']);
for (const bad of ['sometimes', 'at', 'at many', '600000', 'at 0']) t(`wake: ${bad} fails`, agent(bad), ['structural/agent-wake']);
console.log(`\n${passed} passed, 0 failed`);
