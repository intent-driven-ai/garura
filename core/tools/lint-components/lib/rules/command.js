'use strict';

// The rules of the command standard (docs/standards/command-standard.md) that a machine can check.
//
//   command/missing-ice              a command has no reference/ice.md, or it lacks an ## Intent,
//                                    ## Context or ## Expectation heading, or holds no
//                                    "Scenario:" line (rule 1)
//   command/too-long                 a command's SKILL.md is over 150 lines, a skill's over 250, an
//                                    agent's over 120 (errors); an ice.md over 60 (a warning)
//   command/missing-check            a command has scripts but no test_*.py among them, or a .py script
//                                    (not a test, not under fixtures/) with no test_*.py in its folder that
//                                    imports it or names <script>.py (rule 2)
//   command/missing-run-manifest     a command that works on one issue (all but those in NO_RUN) has no
//                                    reference/run.yaml, or it cannot be read or holds no steps; or
//                                    an agent the command uses has no entry in
//                                    _shared/agent_limits.yaml (rule 13)
//   agent/missing-never-receives     an agent has no "Never receives" heading or list (rule 3)
const fs = require('fs');
const path = require('path');
const yaml = require('js-yaml');

const LIMITS = { command: 150, skill: 250, agent: 120 };
const ICE_LIMIT = 60;
// view-work only reads, and view-orchestrator runs a whole project's work: neither belongs to one issue, so neither has a run to prove
const NO_RUN = new Set(['view-work', 'view-orchestrator']);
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

function escape(text) {
  return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// True when a test imports the module (import x, from x import, import a, x) or names its file.
function testNames(testText, script) {
  const mod = escape(path.basename(script, '.py'));
  return testText.includes(path.basename(script)) ||
    new RegExp(`^\\s*(?:from\\s+${mod}\\s+import\\b|import\\s+(?:[\\w.]+\\s*,\\s*)*${mod}\\b)`, 'm').test(testText);
}

function checkScriptsTested(part) {
  const scripts = path.join(part.dir || path.dirname(part.file), 'scripts');
  const files = filesIn(scripts);
  if (!files.length) return [];
  if (!files.some((f) => isTest(path.basename(f)))) {
    return [v(part.file, 'command/missing-check',
      `The ${part.type} ${part.name} has scripts but no test_*.py beside them: every script has a test`)];
  }
  const out = [];
  for (const f of files) {
    const rel = path.relative(scripts, f);
    if (!f.endsWith('.py') || isTest(path.basename(f)) || rel.split(path.sep).includes('fixtures')) continue;
    const tests = fs.readdirSync(path.dirname(f)).filter(isTest)
      .map((t) => fs.readFileSync(path.join(path.dirname(f), t), 'utf8'));
    if (!tests.some((t) => testNames(t, f))) {
      out.push(v(part.file, 'command/missing-check',
        `The ${part.type} ${part.name} has the script ${rel} with no test_*.py beside it that imports or names it: every script has its own test`));
    }
  }
  return out;
}

// The agents that have limits: agent_limits.yaml in the _shared/ folder beside the command.
function limitedAgents(command) {
  const dir = command.dir || path.dirname(command.file);
  try {
    const data = yaml.load(fs.readFileSync(path.join(dir, '..', '_shared', 'agent_limits.yaml'), 'utf8'));
    return new Set(Object.keys((data && data.agents) || {}));
  } catch (err) {
    return new Set();
  }
}

function checkRunManifest(command, agents) {
  if (NO_RUN.has(command.name)) return [];
  const rule = 'command/missing-run-manifest';
  const file = path.join(command.dir || path.dirname(command.file), 'reference', 'run.yaml');
  const out = [];
  const used = new Set();
  if (!fs.existsSync(file)) {
    out.push(v(command.file, rule, `The command ${command.name} has no reference/run.yaml: list its steps and what ` +
      'each must leave, so run_check.py can prove a run did them'));
  } else {
    let data = null;
    try {
      data = yaml.load(fs.readFileSync(file, 'utf8'));
    } catch (err) {
      out.push(v(file, rule, `run.yaml cannot be read: ${err.message.split('\n')[0]}`));
    }
    if (data !== null || !out.length) {
      const steps = (data && Array.isArray(data.steps) ? data.steps : []).flatMap((s) => (s && s.steps) || [s]);
      if (!steps.length) out.push(v(file, rule, 'run.yaml holds no steps'));
      if (data && data.command !== command.name) {
        out.push(v(file, rule, `run.yaml names the command ${data.command}, not ${command.name}`));
      }
      steps.forEach((s) => [].concat((s && s.agent) || []).forEach((a) => used.add(a)));
    }
  }
  const text = fs.readFileSync(command.file, 'utf8');
  for (const a of agents || []) {
    if (new RegExp(`(?<![\\w-])${a.name}(?![\\w-])`).test(text)) used.add(a.name);
  }
  const limited = limitedAgents(command);
  for (const name of [...used].sort()) {
    if (!limited.has(name)) {
      out.push(v(command.file, rule, `The command ${command.name} uses the agent ${name}, which has no entry in ` +
        '_shared/agent_limits.yaml: add its "Never receives" list there'));
    }
  }
  return out;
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
    out = out.concat(checkIce(c), checkLength(c), checkScriptsTested(c), checkRunManifest(c, components.agents));
  }
  for (const s of components.skills || []) {
    out = out.concat(checkLength(s));
  }
  for (const a of components.agents || []) {
    out = out.concat(checkLength(a), checkNeverReceives(a));
  }
  return out;
}

module.exports = { check, checkIce, checkLength, checkScriptsTested, testNames, checkRunManifest, checkNeverReceives, countLines, LIMITS, ICE_LIMIT };
