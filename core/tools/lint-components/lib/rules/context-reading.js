'use strict';

// How a part may speak of the context tool (command standard, rule 4; ADR 076). Who may use the tool at
// all is the rule context-pages: only the agent context-gatherer. A part that does points to the one
// shared guide, and does not carry its own pasted copy of the steps.
//
//   context-reading/missing-pointer  an agent or skill names the context tool (context.py, or
//                                    "context tool") and points to none of the shared guides
//   context-reading/pasted-protocol  it carries the pasted steps: numbered "1. **Find**" steps
//                                    under a "## Context Reading Protocol" (or the old "## Memory
//                                    Reading Protocol") heading, or the inline
//                                    `python3 -c 'import json,os,sys; a=json.load(sys.stdin)` copy
//   context-reading/old-name         (warning) a part written for an older install: it calls the
//                                    context tool by its name before ADR 076 (memory.py, the
//                                    memory tool) or points to its old guide; the tool is now
//                                    .garura/core/tools/context/context.py
//
// The shared guides, by their installed place: the rules file the install writes for every
// session (.claude/rules/garura-context.md), the tool's own guide (tools/context/GUIDE.md), or a
// shared reading file beside the skills (_shared/context-reading.md, or _shared/collecting-context.md).
const fs = require('fs');

const MISSING = 'context-reading/missing-pointer';
const PASTED = 'context-reading/pasted-protocol';
const OLD = 'context-reading/old-name';

const GUIDES = ['rules/garura-context.md', 'tools/context/GUIDE.md', '_shared/context-reading.md', '_shared/collecting-context.md'];
const OLD_GUIDES = ['rules/garura-memory.md', '_shared/memory-reading.md'];

const USES_TOOL = /context\.py\b|context tool/i;
const USES_OLD_TOOL = /memory\.py\b|memory tool/i;
const HEADING = /^##\s+(?:Context|Memory) Reading Protocol\s*$/;
const FIND_STEP = /^\s*1\.\s+\*\*Find\*\*/;
const ONE_LINER = /python3\s+-c\s+['"]\s*import\s+json\s*,\s*os\s*,\s*sys\s*;\s*a\s*=\s*json\.load\(\s*sys\.stdin\s*\)/;

function firstLine(lines, re) {
  const i = lines.findIndex((l) => re.test(l));
  return i < 0 ? 1 : i + 1;
}

/**
 * The violations of one agent's or skill's text.
 * @param {string} file
 * @param {string} content
 * @param {string} name
 * @param {string} [kind] - 'agent' or 'skill'
 */
function checkText(file, content, name, kind = 'agent') {
  const out = [];
  const lines = content.split('\n');
  const usesNew = USES_TOOL.test(content);
  const usesOld = USES_OLD_TOOL.test(content);
  const pointsNew = GUIDES.some((g) => content.includes(g));
  const pointsOld = OLD_GUIDES.some((g) => content.includes(g));

  if ((usesNew || usesOld) && !pointsNew && !pointsOld) {
    out.push({
      file,
      rule: MISSING,
      severity: 'error',
      message: `The ${kind} ${name} uses the context tool and does not point to its shared guide. ` +
        `Point to .claude/${GUIDES[0]} (its installed place), and keep only what this ${kind} itself reads.`,
      line: firstLine(lines, usesNew ? USES_TOOL : USES_OLD_TOOL),
    });
  }
  if (usesOld) {
    out.push({
      file,
      rule: OLD,
      severity: 'warning',
      message: `The ${kind} ${name} calls the context tool by its old name, the memory tool (ADR 076): ` +
        'call .garura/core/tools/context/context.py.',
      line: firstLine(lines, USES_OLD_TOOL),
    });
  }
  if (pointsOld && !pointsNew) {
    out.push({
      file,
      rule: OLD,
      severity: 'warning',
      message: `The ${kind} ${name} points to the context guide by its old name. Point to .claude/${GUIDES[0]}.`,
      line: firstLine(lines, new RegExp(OLD_GUIDES.map((g) => g.replace(/[.]/g, '\\.')).join('|'))),
    });
  }

  let inFence = false;
  let inProtocol = false;
  lines.forEach((text, i) => {
    if (ONE_LINER.test(text)) {
      out.push({
        file,
        rule: PASTED,
        severity: 'error',
        message: `The ${kind} ${name} carries the pasted copy command. Read through the context tool, ` +
          'as its shared guide says.',
        line: i + 1,
      });
    }
    if (/^\s*(```|~~~)/.test(text)) { inFence = !inFence; return; }
    if (inFence) return;
    if (/^##\s/.test(text)) { inProtocol = HEADING.test(text); return; }
    if (inProtocol && FIND_STEP.test(text)) {
      out.push({
        file,
        rule: PASTED,
        severity: 'error',
        message: `The ${kind} ${name} carries the pasted reading steps. Delete them and point to the ` +
          'shared guide, which holds them once.',
        line: i + 1,
      });
    }
  });
  return out;
}

/**
 * @param {ReturnType<import('../discover')>} components - from discover (either layout)
 * @returns {Array<object>} violations
 */
function check(components) {
  let out = [];
  for (const part of [].concat(components.agents || [], components.skills || [])) {
    let content;
    try {
      content = fs.readFileSync(part.file, 'utf8');
    } catch (_) {
      continue;
    }
    out = out.concat(checkText(part.file, content, part.name, part.type));
  }
  return out;
}

module.exports = { check, checkText, MISSING, PASTED, OLD, GUIDES, OLD_GUIDES };
