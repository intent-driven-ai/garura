#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');
const discover = require('./lib/discover');
const structural = require('./lib/rules/structural');
const semantic = require('./lib/rules/semantic');
const naming = require('./lib/rules/naming');
const askingAPerson = require('./lib/rules/asking-a-person');
const installedPaths = require('./lib/rules/installed-paths');
const layoutRule = require('./lib/rules/layout');
const folders = require('./lib/rules/folders');
const contextReading = require('./lib/rules/context-reading');
const contextPages = require('./lib/rules/context-pages');
const command = require('./lib/rules/command');
const reporter = require('./lib/reporter');

const OPTIONS = ['--target', '--layout', '--naming', '--output'];

function refuse(message) {
  process.stderr.write(`lint-components: ${message}\n`);
  process.exit(2);
}

// Every option takes a value, as `--name value` or `--name=value`. An unknown option, or one with no
// value, is refused with exit 2: a run that ignored it would report 0 errors for a check it never made.
function parseArgs(argv) {
  const args = {
    target: 'core/components',
    layout: 'source',
    naming: null,
    output: 'json',
  };

  for (let i = 2; i < argv.length; i++) {
    const arg = argv[i];
    const eq = arg.indexOf('=');
    const name = arg.startsWith('--') && eq > 0 ? arg.slice(0, eq) : arg;
    if (!OPTIONS.includes(name)) {
      refuse(`unknown option ${name}. Known: ${OPTIONS.join(', ')}.`);
    }
    let value;
    if (eq > 0 && name !== arg) {
      value = arg.slice(eq + 1);
    } else {
      value = argv[i + 1];
      if (value === undefined || value.startsWith('--')) value = '';
      else i++;
    }
    if (!value) refuse(`${name} needs a value.`);
    args[name.slice(2)] = value;
  }

  return args;
}

async function main() {
  const args = parseArgs(process.argv);

  // Resolve target relative to cwd
  const targetDir = path.resolve(process.cwd(), args.target);
  if (args.layout !== 'source' && args.layout !== 'installed') {
    process.stderr.write(`Unknown layout '${args.layout}': use source or installed\n`);
    process.exit(2);
  }

  // Step 1: Discover all parts. The source layout is a components folder (commands/, skills/,
  // agents/, and plays/ for the two admin tools); the installed layout is .claude or .agents
  // (skills/<name>/SKILL.md for commands and skills, and agents/*.md).
  const components = discover(targetDir, args.layout);
  const parts = ['commands', 'skills', 'agents', 'admin'].reduce((n, k) => n + (components[k] || []).length, 0);
  if (!fs.existsSync(targetDir) || parts === 0) {
    refuse(`no part found at ${args.target}. Run it from the repository root with --target core/components.`);
  }
  const notes = [];
  const namingFile = naming.standardFile(targetDir, { layout: args.layout, naming: args.naming });
  if (!namingFile) {
    notes.push('naming rules skipped: no naming standard given (--naming <naming.yaml>)');
  } else if (!fs.existsSync(namingFile)) {
    notes.push(`naming rules skipped: no naming standard at ${namingFile}`);
  }

  if (!askingAPerson.ruleFileIn(targetDir)) {
    notes.push(`asking-a-person rule skipped: no skills/${askingAPerson.RULE_FILE} to point to`);
  }

  // Steps 2-4: Run rule sets, collect violations
  let violations = [];

  violations = violations.concat(structural.check(components));
  violations = violations.concat(semantic.check(components));
  violations = violations.concat(command.check(components));
  violations = violations.concat(naming.check(components, targetDir, { layout: args.layout, naming: args.naming }));
  violations = violations.concat(askingAPerson.check(components, targetDir));
  violations = violations.concat(installedPaths.check(targetDir, args.layout));
  violations = violations.concat(layoutRule.check(targetDir, args.layout));
  violations = violations.concat(folders.check(targetDir, args.layout));
  violations = violations.concat(contextReading.check(components));
  violations = violations.concat(contextPages.check(components, targetDir, args.layout));

  // Step 5: Build summary
  const summary = {
    errors: violations.filter((v) => v.severity === 'error').length,
    warnings: violations.filter((v) => v.severity === 'warning').length,
    infos: violations.filter((v) => v.severity === 'info').length,
    parts,
  };

  // Step 6: Report, with every path relative to where the linter ran: a report is often
  // committed as a review record, and an absolute path names the machine and its user.
  const here = process.cwd() + path.sep;
  const relative = (text) => (typeof text === 'string' ? text.split(here).join('') : text);
  violations = violations.map((v) => ({ ...v, file: relative(v.file), message: relative(v.message) }));
  reporter.report({ violations, summary, layout: args.layout, notes: notes.map(relative) }, args.output);

  // Step 7: Exit code
  process.exit(summary.errors > 0 ? 1 : 0);
}

main().catch((err) => {
  process.stderr.write('Fatal error: ' + err.message + '\n');
  process.exit(2);
});
