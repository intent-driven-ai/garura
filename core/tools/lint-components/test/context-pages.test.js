'use strict';
// Command standard rule 4, ADR 039 section 3: every command lists the practice pages it reads, every part
// reads the run's copies, only context-gatherer calls the context tool, and no page is left unread.
const assert = require('assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { check, NOT_FOR_A_RUN } = require('../lib/rules/context-pages');
const discover = require('../lib/discover');

let passed = 0;
function t(label, got, want) { assert.deepStrictEqual(got, want, label); passed++; console.log(`  [PASS] ${label}`); }

const RUN = `command: build-work
context:
  work: [tasks/plan.md]
  must:
    - {page: standards/rules/test-first.md, for: [write-tests], why: how a test is written}
  may:
    - {page: knowledge/review/watching.md, for: [code-reviewer], when: the change adds an endpoint}
    - {shelf: knowledge/technology/, for: [write-tests], when: it fits the stack}
steps: []
`;
const GOOD = {
  'commands/build-work/SKILL.md': '# build\nGive `<W>/pages/` to the skill.\n',
  'commands/build-work/reference/ice.md': '# ice\n',
  'commands/build-work/reference/run.yaml': RUN,
  'commands/view-work/SKILL.md': '# view\n',
  'skills/write-tests/SKILL.md': '# tests\nRead `<pages>/standards/rules/test-first.md` and what is in `<pages>/knowledge/technology/`.\n' +
    'A lesson goes on the shelf `knowledge/technology`.\n',
  'agents/code-reviewer.md': 'Read the pages your brief lists.\n',
  'agents/context-gatherer.md': 'Run context.py find; for example knowledge/technology/node.md.\n',
  'context/standards/rules/test-first.md': 'x\n',
  'context/standards/rules/_index.md': 'x\n',
  'context/standards/rules/naming.yaml': 'x: 1\n',
  'context/knowledge/review/watching.md': 'x\n',
  'context/knowledge/technology/node.md': 'x\n',
};

function found(changes = {}, layout = 'source') {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'cp-'));
  for (const [rel, text] of Object.entries({ ...GOOD, ...changes })) {
    if (text === null) continue;
    fs.mkdirSync(path.dirname(path.join(dir, rel)), { recursive: true });
    fs.writeFileSync(path.join(dir, rel), text);
  }
  return check(discover(dir, layout), dir, layout)
    .map((x) => `${path.relative(dir, x.file)}:${x.line}:${x.rule.replace('context-pages/', '')}`).sort();
}
const skill = 'skills/write-tests/SKILL.md';
const run = 'commands/build-work/reference/run.yaml';

t('a tree whose lists, parts and pages agree passes', found(), []);
t('a skill that names the tool fails, by its file or in words',
  [found({ [skill]: `${GOOD[skill]}python3 context.py read\n` }), found({ [skill]: `${GOOD[skill]}Use the context tool.\n` })],
  [[`${skill}:4:calls-the-tool`], [`${skill}:4:calls-the-tool`]]);
t('so does a command, in its steps or in its intent', found({ 'commands/build-work/reference/ice.md': 'It reads through the context tool.\n' }),
  ['commands/build-work/reference/ice.md:1:calls-the-tool']);
t('an agent other than context-gatherer fails', found({ 'agents/code-reviewer.md': 'Run `.garura/core/tools/context/context.py read`.\n' }),
  ['agents/code-reviewer.md:1:calls-the-tool']);
t('a page named by its place in context, not as the copy, fails', found({ [skill]: `${GOOD[skill]}See standards/rules/test-first.md.\n` }),
  [`${skill}:4:outside-the-run`]);
t('a skill that reads a page no list gives it fails', found({ [skill]: `${GOOD[skill]}Read <W>/pages/knowledge/review/watching.md.\n` }),
  [`${skill}:4:not-given`]);
t('a command with no context block fails, and its pages are then read by nobody', found({ [run]: 'command: build-work\nsteps: []\n' }),
  [`${run}:1:missing-block`, 'context/knowledge/review/watching.md:1:unused-page', 'context/knowledge/technology/node.md:1:unused-page',
    'context/standards/rules/test-first.md:1:unused-page', `${skill}:2:not-given`]);
t('an empty block passes for a command that reads no page', found({ [run]: 'command: build-work\ncontext: {must: [], may: []}\nsteps: []\n',
  [skill]: '# tests\n', 'context/standards/rules/test-first.md': null, 'context/knowledge/review/watching.md': null,
  'context/knowledge/technology/node.md': null }), []);
t('a listed page that does not exist fails', found({ 'context/knowledge/review/watching.md': null }), [`${run}:7:no-such-page`]);
t('a subject guide lives in the global context, so it is not looked for here',
  found({ [run]: RUN.replace('shelf: knowledge/technology/', 'shelf: knowledge/domains/'), [skill]: '# tests\ntest-first.md\n',
    'context/knowledge/technology/node.md': null }), []);
t('a reader that is no part fails', found({ [run]: RUN.replace('[code-reviewer]', '[code-reader]') }), [`${run}:7:no-such-reader`]);
t('a must page its skill never names fails', found({ [skill]: '# tests\nRead `<pages>/knowledge/technology/`.\n' }), [`${run}:5:never-read`]);
t('a review page is unused unless a list names it; a shelf entry is not enough',
  found({ 'context/knowledge/review/new.md': 'x\n', [run]: RUN.replace('steps:', '    - {shelf: knowledge/review/, for: [write-tests], when: x}\nsteps:') }),
  ['context/knowledge/review/new.md:1:unused-page']);
t('a technology page is used when its shelf is on a list', found({ 'context/knowledge/technology/rust.md': 'x\n' }), []);
t('every page left out of the check says who reads it instead', Object.values(NOT_FOR_A_RUN).every((who) => who.length > 5), true);

const check_rules = (changes) => found(changes).map((x) => x.split(':').slice(2).join(':')).map((r) => (r.includes('/') ? r : `context-pages/${r}`));

// the newer way (ADR 079): no list, a lead, and no part of the command knows a page
const NEW_RUN = 'command: design-tech\nlead: {role: tech-lead, job: design}\njobs: {design: tech-lead, review: {agent: code-reviewer}}\nsteps: []\n';
const newer = {
  'commands/design-tech/SKILL.md': '---\nname: design-tech\nuser-invocable: true\n---\nStart the `tech-lead`.\n',
  'commands/design-tech/reference/run.yaml': NEW_RUN,
  'agents/tech-lead.md': '---\nname: tech-lead\n---\nUse the skill `author-design`.\n',
  'skills/author-design/SKILL.md': '---\nname: author-design\n---\nFollow the rules for interfaces you were given.\n',
};
t('a command with a lead needs no list, and its parts name no page', found(newer), []);
t('so does one with no lead whose jobs name the roles that collect their own', found({ ...newer,
  'commands/design-tech/reference/run.yaml': NEW_RUN.replace('lead: {role: tech-lead, job: design}\n', '') }), []);
t('a command whose roles work side by side, with no lead, needs no list either', found({
  'commands/review-work/SKILL.md': '---\nname: review-work\nuser-invocable: true\n---\nStart the `tech-lead`.\n',
  'commands/review-work/reference/run.yaml': 'command: review-work\njobs: {review: [tech-lead]}\nsteps: []\n',
  'agents/tech-lead.md': newer['agents/tech-lead.md'], 'skills/author-design/SKILL.md': newer['skills/author-design/SKILL.md'] }), []);
t('it names no page, and neither does its manifest', found({ ...newer,
  'commands/design-tech/SKILL.md': `${newer['commands/design-tech/SKILL.md']}Hand over <pages>/standards/rules/test-first.md.\n`,
  'commands/design-tech/reference/run.yaml': `${NEW_RUN}# knowledge/review/watching.md\n` }).filter((x) => /names-a-page/.test(x)),
['commands/design-tech/SKILL.md:6:names-a-page', 'commands/design-tech/reference/run.yaml:5:names-a-page']);
t('its agent and its own skill name none', found({ ...newer,
  'agents/tech-lead.md': `${newer['agents/tech-lead.md']}See <pages>/standards/rules/test-first.md.\n`,
  'skills/author-design/SKILL.md': `${newer['skills/author-design/SKILL.md']}Read <pages>/knowledge/review/watching.md.\n` })
  .filter((x) => /names-a-page/.test(x)), ['agents/tech-lead.md:5:names-a-page', 'skills/author-design/SKILL.md:5:names-a-page']);
t('a command that names a skill fails: its agent uses the skill', check_rules({ ...newer,
  'commands/design-tech/SKILL.md': `${newer['commands/design-tech/SKILL.md']}Use the author-design skill.\n` }), ['command/names-a-skill']);
t('a skill that names the command or an agent fails', check_rules({ ...newer,
  'skills/author-design/SKILL.md': `${newer['skills/author-design/SKILL.md']}Used by design-tech, for the tech-lead.\n` }),
['context-pages/names-its-caller', 'context-pages/names-its-caller']);
t('a skill an older command uses too keeps the page that command gives it', found({ ...newer,
  'agents/tech-lead.md': `${newer['agents/tech-lead.md']}And write-tests.\n` }), []);
t('a page no list names is read once it says when it applies', found({ ...newer,
  'context/standards/rules/new.md': '# New\n\n## When this applies\nAlways.\n' }), []);
t('and is unused when it does not', found({ ...newer, 'context/standards/rules/new.md': '# New\n' }), ['context/standards/rules/new.md:1:unused-page']);

// the installed layout: the pages are not there, the rest still holds
const inst = fs.mkdtempSync(path.join(os.tmpdir(), 'cp-inst-'));
const put = (rel, text) => { fs.mkdirSync(path.dirname(path.join(inst, rel)), { recursive: true }); fs.writeFileSync(path.join(inst, rel), text); };
put('skills/build-work/SKILL.md', '---\nname: build-work\nuser-invocable: true\n---\nUse the context tool.\n');
put('skills/build-work/reference/run.yaml', 'command: build-work\nsteps: []\n');
t('installed layout: the tool and the missing block are still found',
  check(discover(inst, 'installed'), inst, 'installed').map((x) => x.rule).sort(), ['context-pages/calls-the-tool', 'context-pages/missing-block']);

console.log(`\n${passed} passed, 0 failed`);
