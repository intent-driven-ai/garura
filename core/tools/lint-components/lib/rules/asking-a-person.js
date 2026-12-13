'use strict';

// asking-a-person/missing-pointer. A command asks the person; a skill never does (command
// standard, "What a command is"). A command whose steps ask a person a question must point to
// the shared rule for asking a person, skills/_shared/asking-a-person.md, by the path it has when
// installed: _shared/asking-a-person.md (beside the installed skills).
//
// The rule runs only while that shared file exists: in the source layout under
// <components>/skills/_shared/, in the installed layout under <target>/skills/_shared/. With no
// such file there is nothing to point to, and the rule is skipped.
//
// A command asks a person when a line of its steps says so: "ask(s) the person / user / product
// owner", "stop(s) for a person", "wait(s) for their yes", or a `human:` stop key (rule 7 of the
// command standard). Its steps are the body after the front matter, minus the reference and
// note sections (References, Related, Notes). The front matter is never read.

const fs = require('fs');
const path = require('path');

const RULE_ID = 'asking-a-person/missing-pointer';
const RULE_FILE = '_shared/asking-a-person.md';

const NOT_STEPS = /^(?:references?|related|notes?|see also)\b/i;
const ASKS = [
  /\bask(?:s|ed|ing)?\b[^.\n]{0,40}\b(?:person|people|user|product owner|owner)\b/i,
  /\bstops?\s+for\s+(?:a|the)\s+person\b/i,
  /\bwaits?\s+for\s+(?:a|the|their)\s+(?:typed\s+)?(?:yes|reply|answer|approval)\b/i,
  /(?:^|[\s`])human:/,
];

// Split the file into level-2 sections, skipping the front matter and ignoring headings inside
// code fences. Each section: { title, lines: [{ n, text }] }.
function sections(content) {
  const lines = content.split('\n');
  let start = 0;
  if (lines[0] === '---') {
    const end = lines.indexOf('---', 1);
    if (end > 0) start = end + 1;
  }
  const out = [{ title: '', lines: [] }];
  let inFence = false;
  for (let i = start; i < lines.length; i++) {
    const text = lines[i];
    if (/^\s*(```|~~~)/.test(text)) inFence = !inFence;
    const h = !inFence && /^##\s+(.*)$/.exec(text);
    if (h) out.push({ title: h[1].trim(), lines: [] });
    out[out.length - 1].lines.push({ n: i + 1, text });
  }
  return out;
}

function stepLines(content) {
  return sections(content).filter((s) => !NOT_STEPS.test(s.title)).flatMap((s) => s.lines);
}

function asksAPerson(content) {
  return stepLines(content).some((l) => ASKS.some((re) => re.test(l.text)));
}

function namesTheRule(content) {
  return stepLines(content).some((l) => l.text.includes(RULE_FILE));
}

function checkPart(component) {
  const content = fs.readFileSync(component.file, 'utf8');
  if (!asksAPerson(content) || namesTheRule(content)) return [];
  return [{
    file: component.file,
    rule: RULE_ID,
    severity: 'error',
    message: `command "${component.name}" asks a person but does not point to the shared rule ${RULE_FILE} ` +
      `(source: skills/${RULE_FILE}); name that file in the step where it asks`,
    line: 1,
  }];
}

// The shared rule file, if it is there to point to.
function ruleFileIn(targetDir) {
  if (!targetDir) return null;
  const file = path.join(targetDir, 'skills', RULE_FILE);
  return fs.existsSync(file) ? file : null;
}

/**
 * @param {ReturnType<import('../discover')>} components
 * @param {string} [targetDir] - when given, the rule runs only if the shared file exists there
 */
function check(components, targetDir) {
  if (targetDir !== undefined && !ruleFileIn(targetDir)) return [];
  let out = [];
  for (const c of components.commands || []) out = out.concat(checkPart(c));
  return out;
}

module.exports = { check, checkPart, asksAPerson, namesTheRule, ruleFileIn, RULE_ID, RULE_FILE };
