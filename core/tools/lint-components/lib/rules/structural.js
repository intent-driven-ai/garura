'use strict';

// The front matter and folder shape of each part (command standard, "What a command is").
const fs = require('fs');
const parseFrontmatter = require('../parse-frontmatter');

function hasSection(body, section) {
  const pattern = new RegExp('^## ' + section.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*$', 'm');
  return pattern.test(body);
}

function bodyOf(content) {
  if (!content.startsWith('---')) return content;
  const afterFirst = content.slice(3);
  const closeIdx = afterFirst.indexOf('\n---');
  return closeIdx === -1 ? content : afterFirst.slice(closeIdx + 4);
}

function err(component, rule, message) {
  return { file: component.file, rule, severity: 'error', message, line: 1 };
}

// Read the front matter, or report why it cannot be read.
function frontmatterOf(component, violations) {
  const content = fs.readFileSync(component.file, 'utf8');
  const fm = parseFrontmatter(content);
  if (fm.error) {
    violations.push(err(component, 'structural/frontmatter-parse-error', fm.error));
    return null;
  }
  return { fm: fm.parsed, body: bodyOf(content) };
}

function requireFields(component, fm, fields, violations) {
  for (const field of fields) {
    if (fm[field] === undefined || fm[field] === null) {
      violations.push(err(component, 'structural/missing-frontmatter-field', `Missing required frontmatter field: ${field}`));
    }
  }
}

/**
 * A skill: holds how one piece of work is done; a command uses it, a person never starts it.
 */
function checkSkill(component) {
  const violations = [];
  const parts = frontmatterOf(component, violations);
  if (!parts) return violations;
  const { fm, body } = parts;

  // The install turns a skill's `model:` hint into the host's own model choice, so an installed
  // skill has no `model:` line by design (#860).
  const fields = ['name', 'description', 'user-invocable', 'model', 'allowed-tools']
    .filter((f) => !(component.installed && f === 'model'));
  requireFields(component, fm, fields, violations);

  if (fm['user-invocable'] === true || fm['user-invokable'] === true) {
    violations.push(err(component, 'structural/skill-user-invocable',
      'A skill is used by a command, never started by a person: set `user-invocable: false`'));
  }
  if (fm['allowed-tools'] !== undefined && Array.isArray(fm['allowed-tools'])) {
    violations.push(err(component, 'structural/allowed-tools-must-be-string',
      '`allowed-tools` must be a comma-separated string, not an array'));
  }
  for (const section of ['Input', 'Process', 'Output']) {
    if (!hasSection(body, section)) {
      violations.push(err(component, 'structural/missing-section', `Missing required section: ## ${section}`));
    }
  }
  return violations;
}

/**
 * A command: one step of the work a person types. Its front matter says a person can start it.
 */
function checkCommand(component) {
  const violations = [];
  const parts = frontmatterOf(component, violations);
  if (!parts) return violations;
  const { fm } = parts;
  requireFields(component, fm, ['name', 'description'], violations);
  if (fm['user-invocable'] !== true) {
    violations.push(err(component, 'structural/command-not-invocable',
      'A command is typed by a person: set `user-invocable: true` in its front matter'));
  }
  return violations;
}

/**
 * The two admin tools (install-garura, uninstall-garura): checked like the old plays' front matter.
 */
function checkAdmin(component) {
  const violations = [];
  const parts = frontmatterOf(component, violations);
  if (!parts) return violations;
  const { fm } = parts;
  requireFields(component, fm, ['name', 'description'], violations);
  if (fm['user-invocable'] === undefined && fm['user-invokable'] === undefined) {
    violations.push(err(component, 'structural/missing-frontmatter-field',
      'Missing required frontmatter field: user-invocable'));
  }
  return violations;
}

/**
 * An agent: a persona with its own tools list and a domain or role.
 */
function checkAgent(component) {
  const violations = [];
  const parts = frontmatterOf(component, violations);
  if (!parts) return violations;
  const { fm } = parts;
  requireFields(component, fm, ['name', 'description', 'model', 'tools', 'wake'], violations);
  // How a command treats it when its job is not finished and it must be called again (handoff.py, may_wake).
  if (fm.wake !== undefined && fm.wake !== null && !/^(always|never|at [1-9]\d*)$/.test(String(fm.wake).trim())) {
    violations.push(err(component, 'structural/agent-wake',
      '`wake` is always, never, or at <tokens> (for example at 600000): woken while it holds fewer tokens than that'));
  }
  if (fm.domain === undefined && fm.role === undefined) {
    violations.push(err(component, 'structural/missing-frontmatter-field',
      'Missing required frontmatter field: domain (or role)'));
  }
  if (fm.tools !== undefined && !Array.isArray(fm.tools)) {
    violations.push(err(component, 'structural/tools-must-be-array', '`tools` must be a YAML list (array), not a string'));
  }
  return violations;
}

/**
 * @param {ReturnType<import('../discover')>} components
 */
function check(components) {
  let violations = [];
  for (const c of components.commands || []) violations = violations.concat(checkCommand(c));
  for (const c of components.skills || []) violations = violations.concat(checkSkill(c));
  for (const c of components.agents || []) violations = violations.concat(checkAgent(c));
  for (const c of components.admin || []) violations = violations.concat(checkAdmin(c));

  // plays/ holds only the admin tools now, and loops/ is gone (ADR 072, ADR 074).
  for (const p of components.strayPlays || []) {
    violations.push(err(p, 'structural/play-not-allowed',
      `plays/ holds only install-garura and uninstall-garura; "${p.name}" is a command and goes in commands/${p.name}/`));
  }
  if (components.loopsFolder) {
    violations.push(err({ file: components.loopsFolder }, 'structural/loops-not-allowed',
      'There are no loops any more (ADR 072): remove the loops/ folder'));
  }
  return violations;
}

module.exports = { check, checkSkill, checkCommand, checkAgent, checkAdmin, bodyOf };
