'use strict';

// A command or a skill that names a skill or an agent that does not exist
// (semantic/skill-not-found, semantic/agent-not-found).
//
// A name counts as a reference only where the text plainly says what kind of part it is, so a
// word in passing is never taken for a part:
//   skill: "Skill: <name>", "`<name>` skill", "skills/<name>/SKILL.md", a row of a "Skill Pool" table
//   agent: "Agent: <name>", "`<name>` agent", "agents/<name>.md", subagent_type "<name>",
//          a row of an "Agent boundaries" table
// Only hyphenated names (<verb>-<object>, <domain>-<role>) are taken, and text inside code
// fences is read too, since a command often shows its own calls there. The attribution line of an
// adapted file ("Adapted from addyosmani/agent-skills@...") is skipped.
const fs = require('fs');
const { bodyOf } = require('./structural');

const NAME = '[a-z][a-z0-9]*(?:-[a-z0-9]+)+';

const SKILL_PATTERNS = [
  new RegExp(`^\\s*[-*]?\\s*Skill:\\s*\`?(${NAME})\`?`, 'g'),
  new RegExp(`\`(${NAME})\`\\s+skill\\b`, 'g'),
  new RegExp(`(?<![\\w.-])skills/(${NAME})/SKILL\\.md`, 'g'),
];
const AGENT_PATTERNS = [
  new RegExp(`^\\s*[-*]?\\s*Agent:\\s*\`?(${NAME})\`?`, 'g'),
  new RegExp(`\`(${NAME})\`\\s+(?:sub-?)?agent\\b`, 'g'),
  new RegExp(`(?<![\\w.-])agents/(${NAME})\\.md`, 'g'),
  new RegExp(`subagent_type["']?\\s*[:=]\\s*["']?(${NAME})`, 'g'),
];

// Rows of a table under a heading or bold label: the first cell's `name`.
function tableRefs(lines, startRe, headerRe) {
  const refs = [];
  let inSection = false;
  let headerSeen = false;
  lines.forEach((line, i) => {
    if (startRe.test(line)) { inSection = true; headerSeen = false; return; }
    if (!inSection) return;
    if (!headerSeen) {
      if (headerRe.test(line)) headerSeen = true;
      else if (/^##\s/.test(line)) inSection = false;
      return;
    }
    if (/^\|[-| :]+\|\s*$/.test(line)) return;
    if (line.startsWith('|')) {
      const m = line.match(new RegExp(`^\\|\\s*\`(${NAME})\``));
      if (m) refs.push({ name: m[1], line: i + 1 });
      return;
    }
    inSection = false;
    headerSeen = false;
  });
  return refs;
}

// The attribution line of an adapted file names a path in agent-skills, not a part here.
const ATTRIBUTION = /Adapted from addyosmani\/agent-skills@/;

function patternRefs(lines, patterns) {
  const refs = [];
  lines.forEach((line, i) => {
    if (ATTRIBUTION.test(line)) return;
    for (const re of patterns) {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(line)) !== null) refs.push({ name: m[1], line: i + 1 });
    }
  });
  return refs;
}

function extractSkillRefs(body) {
  const lines = body.split('\n');
  return patternRefs(lines, SKILL_PATTERNS)
    .concat(tableRefs(lines, /^##\s+Skill Pool/, /^\|[^|]*Skill[^|]*\|/));
}

function extractAgentRefs(body) {
  const lines = body.split('\n');
  return patternRefs(lines, AGENT_PATTERNS)
    .concat(tableRefs(lines, /\*\*Agent boundaries:\*\*|^##\s+Agent Boundaries|Agent boundaries:/i, /^\|\s*Agent\s*\|/i));
}

function uniqueByNameLine(refs) {
  const seen = new Set();
  return refs.filter((r) => {
    const key = `${r.name}:${r.line}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

/**
 * @param {ReturnType<import('../discover')>} components
 */
function check(components) {
  const violations = [];
  const knownSkills = new Set((components.skills || []).map((s) => s.name));
  const knownAgents = new Set((components.agents || []).map((a) => a.name));
  const readers = [].concat(components.commands || [], components.skills || []);

  for (const part of readers) {
    const content = fs.readFileSync(part.file, 'utf8');
    const body = bodyOf(content);
    // Line numbers count from the top of the file, front matter included.
    const offset = content.slice(0, content.length - body.length).split('\n').length - 1;

    for (const ref of uniqueByNameLine(extractSkillRefs(body))) {
      if (!knownSkills.has(ref.name)) {
        violations.push({
          file: part.file,
          rule: 'semantic/skill-not-found',
          severity: 'error',
          message: `The ${part.type} names the skill '${ref.name}', which is not among the skills`,
          line: ref.line + offset,
        });
      }
    }
    for (const ref of uniqueByNameLine(extractAgentRefs(body))) {
      if (!knownAgents.has(ref.name)) {
        violations.push({
          file: part.file,
          rule: 'semantic/agent-not-found',
          severity: 'error',
          message: `The ${part.type} names the agent '${ref.name}', which is not among the agents`,
          line: ref.line + offset,
        });
      }
    }
  }
  return violations;
}

module.exports = { check, extractSkillRefs, extractAgentRefs };
