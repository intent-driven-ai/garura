'use strict';

// The rules of the command standard (docs/standards/command-standard.md) that a machine can check.
//
//   command/missing-ice              a command has no reference/ice.md, or it lacks an ## Intent,
//                                    ## Context or ## Expectation heading, or holds no
//                                    "Scenario:" line (rule 1)
//   command/too-long                 a command's SKILL.md is over 150 lines, a skill's over 250, an
//                                    agent's over 120 (errors); an ice.md over 60 (a warning)
//   command/missing-check            a command has scripts but no test_*.py among them (rule 2)
//   agent/missing-never-receives     an agent has no "Never receives" heading or list (rule 3)
const fs = require('fs');
const path = require('path');

const LIMITS = { command: 150, skill: 250, agent: 120 };
const ICE_LIMIT = 60;
const ICE_HEADINGS = ['Intent', 'Context', 'Expectation'];
const SCENARIO = /^\s*(?:[-*]\s+)?(?:\*\*)?Scenario\b[^:\n]*:/m;
const NEVER_RECEIVES = /^\s*(?:#{1,6}\s+|[-*]\s+)?(?:\*\*)?Never receives\b/im;

function countLines(text) {
  if (text === '') return 0;
  const n = text.split('\n').length;
  return text.endsWith('\n') ? n - 1 : n;
}

function v(file, rule, message, severity = 'error', line = 1) {
  return { file, rule, severity, message, line };
}

function checkIce(command) {
  const ice = path.join(command.dir || path.dirname(command.file), 'reference', 'ice.md');
  if (!fs.existsSync(ice)) {
    return [v(command.file, 'command/missing-ice',
      `The command ${command.name} has no reference/ice.md: write its Intent, Context and Expectation there`)];
  }
  const text = fs.readFileSync(ice, 'utf8');
  const out = [];
  const missing = ICE_HEADINGS.filter((h) => !new RegExp(`^##\\s+${h}\\b`, 'm').test(text));
  if (missing.length) {
    out.push(v(ice, 'command/missing-ice', `ice.md lacks the heading${missing.length > 1 ? 's' : ''} ` +
      missing.map((h) => `## ${h}`).join(', ')));
  }
  if (!SCENARIO.test(text)) {
    out.push(v(ice, 'command/missing-ice', 'ice.md holds no "Scenario:" line; each checkable scenario starts with "- Scenario: S1 — ..."'));
  }
  const n = countLines(text);
  if (n > ICE_LIMIT) {
    out.push(v(ice, 'command/too-long', `ice.md is ${n} lines; the limit is ${ICE_LIMIT}`, 'warning'));
  }
  return out;
}

function checkLength(part) {
  const limit = LIMITS[part.type];
  if (!limit) return [];
  const n = countLines(fs.readFileSync(part.file, 'utf8'));
  if (n <= limit) return [];
  return [v(part.file, 'command/too-long', `The ${part.type} ${part.name} is ${n} lines; the limit is ${limit}`)];
}

function isTest(name) {
  return /^test_.*\.py$/.test(name);
}

function filesIn(dir) {
  if (!fs.existsSync(dir)) return [];
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name === '__pycache__' || e.name === 'node_modules' || e.name.startsWith('.')) continue;
    const full = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...filesIn(full));
    else if (e.isFile()) out.push(full);
  }
  return out;
}

function checkScriptsTested(part) {
  const scripts = path.join(part.dir || path.dirname(part.file), 'scripts');
  const files = filesIn(scripts);
  if (!files.length) return [];
  if (files.some((f) => isTest(path.basename(f)))) return [];
  return [v(part.file, 'command/missing-check',
    `The ${part.type} ${part.name} has scripts but no test_*.py beside them: every script has a test`)];
}

function checkNeverReceives(agent) {
  const text = fs.readFileSync(agent.file, 'utf8');
  if (NEVER_RECEIVES.test(text)) return [];
  return [v(agent.file, 'agent/missing-never-receives',
    `The agent ${agent.name} has no "Never receives" list: name what the command must never pass it`)];
}

/**
 * @param {ReturnType<import('../discover')>} components
 */
function check(components) {
  let out = [];
  for (const c of components.commands || []) {
    out = out.concat(checkIce(c), checkLength(c), checkScriptsTested(c));
  }
  for (const s of components.skills || []) {
    out = out.concat(checkLength(s));
  }
  for (const a of components.agents || []) {
    out = out.concat(checkLength(a), checkNeverReceives(a));
  }
  return out;
}

module.exports = { check, checkIce, checkLength, checkScriptsTested, checkNeverReceives, countLines, LIMITS, ICE_LIMIT };
