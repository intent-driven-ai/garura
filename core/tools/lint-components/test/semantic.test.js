'use strict';
// semantic/skill-not-found and semantic/agent-not-found: a command or a skill that names a skill
// or an agent that does not exist.
const assert = require('assert');
const { extractSkillRefs, extractAgentRefs, check } = require('../lib/rules/semantic');
const fs = require('fs');
const os = require('os');
const path = require('path');
let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }
const names = (refs) => refs.map((r) => r.name);

t('skill references: a Skill: line, a `name` skill, a skills/<name>/SKILL.md path',
  names(extractSkillRefs('Skill: author-spec\nUse the `cut-tasks` skill.\nRead skills/check-plan/SKILL.md.\n')),
  ['author-spec', 'cut-tasks', 'check-plan']);
t('a Skill Pool table row is a skill reference',
  names(extractSkillRefs('## Skill Pool\n| Skill | Why |\n|---|---|\n| `author-spec` | x |\n\nText.\n')), ['author-spec']);
t('a word in passing and a one-word name are not references',
  names(extractSkillRefs('the skill author-spec is good; the `simplify` skill\n')), []);
t('the attribution line of an adapted file is not a reference',
  names(extractSkillRefs('Adapted from addyosmani/agent-skills@57d90c8 skills/spec-driven-development/SKILL.md (MIT)\n')), []);
t('agent references: an Agent: line, a `name` agent, an agents/<name>.md path, a subagent_type',
  names(extractAgentRefs('Agent: code-reviewer\nStart the `test-reviewer` sub-agent.\nagents/spec-reviewer.md\nsubagent_type: "plan-reviewer"\n')),
  ['code-reviewer', 'test-reviewer', 'spec-reviewer', 'plan-reviewer']);
t('an Agent boundaries table row is an agent reference',
  names(extractAgentRefs('**Agent boundaries:**\n| Agent | Never receives |\n|---|---|\n| `code-reviewer` | x |\n')), ['code-reviewer']);

const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'semantic-'));
const file = (n) => path.join(dir, n);
fs.writeFileSync(file('cmd.md'), '---\nname: build-work\n---\nUse the `author-spec` skill, then the `gone-skill` skill.\nStart the `code-reviewer` agent and the `gone-reviewer` agent.\n');
fs.writeFileSync(file('skill.md'), '---\nname: author-spec\n---\nSkill: missing-thing\n');
const out = check({
  commands: [{ file: file('cmd.md'), name: 'build-work', type: 'command' }],
  skills: [{ file: file('skill.md'), name: 'author-spec', type: 'skill' }],
  agents: [{ file: file('agent.md'), name: 'code-reviewer', type: 'agent' }],
}).map((v) => `${path.basename(v.file)}:${v.line}:${v.rule}`);
t('a command and a skill that name parts that do not exist fail, at the right line',
  out, ['cmd.md:4:semantic/skill-not-found', 'cmd.md:5:semantic/agent-not-found', 'skill.md:4:semantic/skill-not-found']);
console.log(`\n${passed} passed, 0 failed`);
