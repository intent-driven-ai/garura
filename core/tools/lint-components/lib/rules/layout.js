'use strict';

// layout/outside-the-layout (#1119). Everything Garura writes sits under .garura/, in the layout the
// product owner set on 2026-04-13:
//
//   .garura/core/                          config, tools, context
//   .garura/product/{product,ux,arch}/     the product model, the screens, the design and its records
//   .garura/project/issues/<n>/{specs,evidence,checkpoint,context,review}/
//   .garura/copies/<n>/<repository>/      each executor's copy of the team's code (#1206); no work of Garura's
//
// Commands, skills and agents name these places by the words of _shared/places.py (<product>, <ux>,
// <arch>, <specs>, <evidence>, <checkpoint>, <context>, <review>), and scripts ask places.py. This rule
// refuses, in a command, a skill, an agent, a shared file or a script:
//   - a folder under .garura/ that is not in the layout (.garura/tasks/, .garura/product/design/,
//     .garura/project/specs/, an issue's runs/);
//   - a place the commands wrote before the layout: product/, design/, tasks/ or docs/adr/ at the
//     project's root, and an issue's runs/, status/, briefs/, eval/ or tasks/ (<I>/runs/ ...);
//   - in a script, a folder of the old places joined by hand: os.path.join(..., "runs", ...).
// A file directly in .garura/, .garura/project/ or an issue's folder (install-manifest.json,
// agent-usage.json) is no folder and passes. The two admin tools pass: the install moves the
// old places into the layout, so it names them. Dev tests and their fixtures pass. A line that reads a
// project's own folder, never Garura's, says so with "(not Garura's)" and passes.
const fs = require('fs');
const path = require('path');
const installedPaths = require('./installed-paths');

const RULE_ID = 'layout/outside-the-layout';

const TOP = new Set(['core', 'product', 'project', 'copies']);
const PRODUCT = new Set(['product', 'ux', 'arch']);
const PROJECT = new Set(['issues']);
const ISSUE = new Set(['specs', 'evidence', 'checkpoint', 'context', 'review']);
const OLD_IN_ISSUE = ['runs', 'status', 'briefs', 'eval', 'tasks'];

const BEFORE = String.raw`(?<![\w.\/<>@$:-])`;
const OLD_ROOT = new RegExp(`${BEFORE}(product|design|tasks)/(?=[\\w*<\\[{.-]|$|[\\s\`'")\\]])|${BEFORE}docs/adr\\b`, 'g');
const OLD_ISSUE = new RegExp(`(?:<I>|issues/(?:<[\\w-]+>|\\*|[\\w-]+|\\{[^}]*\\}|%s|%d))/(${OLD_IN_ISSUE.join('|')})\\b(?!\\.)`, 'g');
const GARURA = /\.garura\/([\w<*][\w.<>*-]*)(\/[\w.<>*-]+)?(\/[\w.<>*{}%-]+)?(\/[\w.<>*-]+)?/g;
const JOINED = new RegExp(`os\\.path\\.join\\((?:[^()]*,\\s*)?"(${['product', 'design', 'tasks', 'runs', 'status', 'briefs'].join('|')})"`);

function isFile(name) {
  return /\.[A-Za-z0-9]+$/.test(name) && !name.includes('*');
}

/** The part of a .garura/ path that is outside the layout, or null. */
function outside(m) {
  const parts = [m[1], m[2], m[3], m[4]].map((p) => (p || '').replace(/^\//, ''));
  const [top, second, third, fourth] = parts;
  const word = (p) => p.startsWith('<') || p.includes('*') || p === '';
  if (word(top) || isFile(top) && !second) return null;
  if (!TOP.has(top)) return `.garura/${top}/`;
  if (top === 'product' && second && !word(second) && !PRODUCT.has(second)) return `.garura/product/${second}/`;
  if (top === 'project' && second && !word(second) && !PROJECT.has(second) && !(isFile(second) && !third)) return `.garura/project/${second}/`;
  if (top === 'project' && second === 'issues' && fourth && !word(fourth) && !ISSUE.has(fourth) && !(isFile(fourth))) {
    return `.garura/project/issues/${third}/${fourth}/`;
  }
  return null;
}

function scanLine(line, isScript) {
  if (line.includes("(not Garura's)")) return null;
  for (const m of line.matchAll(GARURA)) {
    const bad = outside(m);
    if (bad) return `names ${bad}, a folder outside the layout of .garura/`;
  }
  for (const m of line.matchAll(OLD_ISSUE)) {
    return `names an issue's ${m[1]}/ (${m[0]}), a folder from before the layout: use <evidence>, <checkpoint>, ` +
      '<context>/briefs, <evidence>/eval or <specs>';
  }
  for (const m of line.matchAll(OLD_ROOT)) {
    return `names ${m[0]} at the project's root, a place from before the layout: use <product>, <ux>, <arch> or <specs>`;
  }
  if (isScript) {
    const j = line.match(JOINED);
    if (j) return `joins the folder "${j[1]}" by hand: ask places.py for the place`;
  }
  return null;
}

function scanFile(file, label) {
  const out = [];
  const isScript = /\.(py|js|sh)$/.test(file);
  fs.readFileSync(file, 'utf8').split('\n').forEach((line, i) => {
    const why = scanLine(line, isScript);
    if (why) {
      out.push({
        file,
        rule: RULE_ID,
        severity: 'error',
        message: `${label} ${why}. Garura's work sits only in the layout (_shared/places.py), named by its words.`,
        line: i + 1,
      });
    }
  });
  return out;
}

/**
 * @param {string} targetDir - the components folder (source layout) or .claude / .agents (installed)
 * @param {'source'|'installed'} layout
 */
function check(targetDir, layout = 'source') {
  let out = [];
  for (const part of installedPaths.partsOf(targetDir, layout)) {
    if (installedPaths.SOURCE_ONLY_PARTS.has(part.name) || part.name.startsWith('tool:')) continue;
    for (const file of part.files) {
      if (file.split(path.sep).includes('fixtures')) continue;
      out = out.concat(scanFile(file, part.label));
    }
  }
  return out;
}

module.exports = { check, scanLine, RULE_ID };
