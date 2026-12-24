'use strict';

// folders/own-folder (#1206). Garura's home and the team's code may be two folders. A script that takes a folder by an option of its
// own, with the folder at hand as its default, works in the wrong one and says nothing. So a script of a command or a skill gets both
// from _shared/where.py (where.arguments and where.of), and this rule refuses one that adds --repo, --root, --project, --home or --code.
//
// HOME: scripts that work on Garura's own files alone, or are handed a folder by another script.
// OWED: scripts of the commands that cannot work with the code apart yet; each command refuses such a project in its first script
// (where.refuse) until its step of #1206 lands and takes it off this list. The list only gets shorter.
const fs = require('fs');
const path = require('path');

const RULE_ID = 'folders/own-folder';
const TAKES = /add_argument\(\s*["']--(?:repo|root|project|home|code)["']/;
const HOME = new Set(['_shared/where.py', '_shared/run_check.py', '_shared/keep_note.py', '_shared/places.py', '_shared/secret_check.py', '_shared/ramp_tests.py',
  'review-work/scripts/scan_taxonomy.py', 'review-work/scripts/merge_findings.py', 'view-work/scripts/view.py']);
const OWED = new Set(['shape-work/scripts/resolve_issue.py', 'build-work/scripts/run_checks.py', 'build-work/scripts/stage_task.py',
  'validate-work/scripts/run_eval.py', 'validate-work/scripts/own_tests.py', 'validate-work/scripts/lens_run.py',
  'learn-work/scripts/collect_lessons_input.py', 'design-tech/scripts/check_tech_design.py',
  'merge-work/scripts/left_behind.py', 'merge-work/scripts/merge_run.py', 'merge-work/scripts/ready_check.py', 'merge-work/scripts/changelog.py',
  'view-orchestrator/scripts/hand_out.py', 'view-orchestrator/scripts/check_work.py', 'view-orchestrator/scripts/work_list.py',
  'view-orchestrator/scripts/copies.py']);

function scripts(dir) {
  if (!fs.existsSync(dir)) return [];
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, e.name);
    if (e.isDirectory() && !['__pycache__', 'node_modules', 'fixtures'].includes(e.name)) out.push(...scripts(full));
    else if (e.isFile() && e.name.endsWith('.py') && !e.name.startsWith('test_')) out.push(full);
  }
  return out;
}

function check(target, layout = 'source') {
  const out = [];
  for (const top of layout === 'installed' ? ['skills'] : ['commands', 'skills']) {
    const base = path.join(target, top);
    for (const file of scripts(base)) {
      const name = path.relative(base, file).split(path.sep).join('/');
      if (HOME.has(name) || OWED.has(name)) continue;
      fs.readFileSync(file, 'utf8').split('\n').forEach((line, i) => {
        if (TAKES.test(line)) {
          out.push({ file, rule: RULE_ID, severity: 'error', line: i + 1,
            message: `The script ${name} takes a folder by an option of its own: get the home and the code from _shared/where.py (where.arguments, where.of)` });
        }
      });
    }
  }
  return out;
}

module.exports = { check, RULE_ID, OWED };
