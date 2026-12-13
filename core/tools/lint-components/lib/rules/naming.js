'use strict';

// Naming rules (harness standard, ADR 046, ADR 066, ADR 073). Every rule's data lives in
// context/standards/rules/naming.yaml; this file holds no rule of its own.
//
//   naming-shape      lowercase words joined by "-", at most 64 characters
//   naming-reserved   exactly a built-in command of Claude Code or Codex
//   naming-shortened  a shortened word (arch, impl, ...) that is not an allowed industry term
//   naming-command    a command (or admin tool) is <verb>-<object>, its verb a play verb: one a
//                     role owns (play.roles) or one no role owns (play.no_role)
//   naming-skill      a skill is <verb>-<object> with a skill verb
//   naming-agent      an agent is <domain>-<role>, its last word a role noun
//   naming-duplicate  one name for one part, across commands, skills, agents and admin tools

const fs = require('fs');
const path = require('path');
const yaml = require('js-yaml');

const SHORTENED = ['arch', 'impl', 'cfg', 'env', 'util', 'utils', 'mgr', 'misc', 'tmp'];

// The naming standard: the file named with --naming, else (source layout only)
// <components>/context/standards/rules/naming.yaml, or the old memory/ place while the folder
// is being renamed. The installed layout reads context only through the context tool, so with
// no --naming it skips.
function standardFile(targetDir, opts = {}) {
  if (opts.naming) return path.resolve(process.cwd(), opts.naming);
  if (opts.layout === 'installed') return null;
  const current = path.join(targetDir, 'context', 'standards', 'rules', 'naming.yaml');
  const old = path.join(targetDir, 'memory', 'standards', 'rules', 'naming.yaml');
  if (!fs.existsSync(current) && fs.existsSync(old)) return old;
  return current;
}

function loadStandard(targetDir, opts = {}) {
  const file = standardFile(targetDir, opts);
  if (!file || !fs.existsSync(file)) return null;
  return { file, rules: yaml.load(fs.readFileSync(file, 'utf8')) };
}

function violation(component, rule, message) {
  return { file: component.file, rule, severity: 'error', message, line: 1 };
}

// The verbs a command may start with: every verb a role owns, and every verb no role owns.
// A standard with no roles falls back to the keys of play.verbs.
function commandVerbs(std) {
  const play = std.play || {};
  const owned = Object.values(play.roles || {}).flat();
  const verbs = owned.concat(play.no_role || []);
  return verbs.length ? [...new Set(verbs)] : Object.keys(play.verbs || {});
}

function checkName(component, std) {
  const out = [];
  const name = component.name;
  const words = name.split('-');
  const first = words[0];
  const terms = new Set(std.industry_terms || []);
  const reserved = new Set(std.reserved || []);

  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name) || name.length > 64) {
    out.push(violation(component, 'naming-shape', `"${name}" must be lowercase words joined by "-", at most 64 characters`));
  }
  // A name may start with a built-in command, but may not be one (ADR 066).
  if (reserved.has(name)) {
    out.push(violation(component, 'naming-reserved', `"${name}" is a Claude Code or Codex built-in command`));
  }
  for (const w of words) {
    if (SHORTENED.includes(w) && !terms.has(w)) {
      out.push(violation(component, 'naming-shortened', `"${name}" uses the shortened word "${w}"; spell it out`));
    }
  }

  if (component.type === 'command' || component.type === 'admin') {
    const verbs = commandVerbs(std);
    if (((std.play || {}).one_word || []).includes(name)) return out;
    if (!verbs.includes(first) || words.length < 2) {
      out.push(violation(component, 'naming-command',
        `command "${name}" must be <verb>-<object> with a play verb (${verbs.join(', ')})`));
    }
  } else if (component.type === 'skill') {
    const skill = std.skill || {};
    const verbs = Object.keys(skill.verbs || {});
    if ((skill.exceptions || []).includes(name)) return out;
    if (!verbs.includes(first) || words.length < 2) {
      out.push(violation(component, 'naming-skill', `skill "${name}" must be <verb>-<object> with a skill verb (${verbs.join(', ')})`));
    }
  } else if (component.type === 'agent') {
    const roles = (std.agent || {}).roles || [];
    if (words.length < 2 || !roles.includes(words[words.length - 1])) {
      out.push(violation(component, 'naming-agent', `agent "${name}" must be <domain>-<role>, ending in a role noun (${roles.join(', ')})`));
    }
  }
  return out;
}

function check(components, targetDir, opts = {}) {
  const loaded = loadStandard(targetDir, opts);
  if (!loaded) return [];
  const std = loaded.rules || {};
  const all = [].concat(components.commands || [], components.skills || [], components.agents || [], components.admin || []);
  let out = [];
  const seen = new Map();
  for (const c of all) {
    out = out.concat(checkName(c, std));
    if (seen.has(c.name)) {
      out.push(violation(c, 'naming-duplicate', `"${c.name}" is also the name of a ${seen.get(c.name)}; every name is used once`));
    } else {
      seen.set(c.name, c.type);
    }
  }
  return out;
}

module.exports = { check, checkName, standardFile, commandVerbs };
