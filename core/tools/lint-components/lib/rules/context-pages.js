'use strict';

// A run reads context as copies in its own folder (command standard, rule 4; ADR 039, section 3).
// Each command lists the pages it may have under `context` in its reference/run.yaml; a script and
// the context-gatherer agent copy them to the run's pages folder; every skill and agent reads the
// copies. This rule holds the parts, the lists and the pages together, so no request for a page can
// fail unseen and no practice page sits unread.
//
//   context-pages/calls-the-tool     a command or a skill names the context tool, or an agent other
//                                    than context-gatherer does
//   context-pages/outside-the-run    a command, a skill or an agent names a context page by a path
//                                    that is not in the run's pages folder (<pages>/ or <W>/pages/)
//   context-pages/missing-block      a command's run.yaml has neither a context block with must and may, nor a
//                                    lead, the role that does its work and collects its own context (ADR 079), nor the jobs
//                                    of the roles that work side by side, each collecting its own
//   context-pages/no-such-page       a list names a page or a shelf that context/ does not hold
//   context-pages/no-such-reader     a list gives a page to a part that does not exist
//   context-pages/not-given          a skill or a command reads a page that no list gives it
//   context-pages/never-read         a list gives a skill a must page that the skill never names
//   context-pages/unused-page        a practice page that no list names
//
// A command with no context block works the newer way: its roles ask for what they must know, and no part of it knows
// a page. Its own parts are the command, the agents it starts, and the skills only those agents use.
//   context-pages/names-a-page       one of those parts names a page of the context, also a copy of one
//   context-pages/names-its-caller   one of those skills names the command or an agent: a skill knows neither
//   command/names-a-skill            the command names a skill: it holds the workflow, and its agents use the skills
// Once one command works that way, a page no list names is still read, when it says at its top when it applies. One
// that does not say it cannot be found, and is unused as before.
//
// The last four of the first list need the pages themselves or every part, so they run on the source layout only.
const fs = require('fs');
const path = require('path');
const yaml = require('js-yaml');

const GATHERER = 'context-gatherer';
const READS_ONLY = new Set(['view-work']); // it has no run.yaml, and it reads no page

// Every page on these shelves must be named, one by one, by at least one command's list.
const NAMED_SHELVES = ['knowledge/review/', 'standards/rules/', 'standards/templates/', 'standards/schemas/'];
// A page on these is chosen by the subject or the technology of the work, so a shelf entry is enough.
const CHOSEN_SHELVES = ['knowledge/architecture/', 'knowledge/technology/', 'knowledge/domains/'];
// The subject guides are kept in Phoenix context, the global one, and not in Garura's source.
const ELSEWHERE = ['knowledge/domains/'];
// Pages no run reads, each with who does.
const NOT_FOR_A_RUN = {
  'standards/rules/naming.md': 'the people who name a part of Garura',
  'standards/rules/naming.yaml': 'this linter',
  'standards/rules/rename-map.yaml': 'the install',
  'standards/rules/user-facing-voice.md': 'every session, from the project instructions the install lays',
  'standards/schemas/pr-findings.yaml': 'the people who change the scan script that writes that file',
  'standards/rules/pr.md': 'the mechanical scan of review-work, a script that asks the context tool for it',
  'standards/rules/self-review.md': 'the people who change the self-review script of review-work, which carries its checks',
  'standards/rules/concurrent-fanout.md': 'the people who write a command that starts agents side by side; review-work and validate-work carry it in their steps',
};

const TOOL = /context\.py\b|\bcontext tool\b/i;
const PAGE = /(?<![\w./>-])(?:(<pages>\/|<W>\/pages\/))?((?:knowledge|standards)\/[\w./-]*[\w-]+\.(?:md|yaml))/g;

function v(file, rule, message, line = 1, severity = 'error') {
  return { file, rule: `context-pages/${rule}`, severity, message, line };
}

function read(file) {
  try { return fs.readFileSync(file, 'utf8'); } catch (_) { return ''; }
}

const list = (x) => (Array.isArray(x) ? x : x ? [x] : []);

/** The texts of a part that tell a model what to do: its own file and its reference pages. */
function textsOf(part) {
  const files = [part.file];
  const ref = part.dir && path.join(part.dir, 'reference');
  if (ref && fs.existsSync(ref)) files.push(...fs.readdirSync(ref).filter((f) => f.endsWith('.md')).map((f) => path.join(ref, f)));
  return files;
}

/** Violations in one text, and the pages it reads from the run's folder: [{ page, line }]. */
function checkText(file, text, part) {
  const out = [];
  const pages = [];
  text.split('\n').forEach((line, i) => {
    if (TOOL.test(line) && part.name !== GATHERER) {
      out.push(v(file, 'calls-the-tool', `The ${part.type} ${part.name} names the context tool. Only the agent ${GATHERER} ` +
        'uses it: put the page in the context block of reference/run.yaml, and read its copy in <pages>/.', i + 1));
    }
    for (const m of line.matchAll(PAGE)) {
      if (m[1]) pages.push({ page: m[2], line: i + 1 });
      else if (part.name !== GATHERER) { // its paths are the tool's own
        out.push(v(file, 'outside-the-run', `The ${part.type} ${part.name} names the context page ${m[2]}, and not the run's copy ` +
          `of it. Write <pages>/${m[2]}.`, i + 1));
      }
    }
  });
  return { out, pages };
}

/** The context block of a command: { file, must, may } and what is wrong with its form. */
function blockOf(command) {
  const file = path.join(command.dir, 'reference', 'run.yaml');
  if (READS_ONLY.has(command.name) || !fs.existsSync(file)) return { file, must: [], may: [], out: [] }; // command/missing-run-manifest says it
  let data;
  try { data = yaml.load(read(file)); } catch (_) { return { file, must: [], may: [], out: [] }; }
  const block = data && data.context;
  if (data && !('context' in data) && (data.lead || data.jobs)) return { file, must: [], may: [], out: [], collects: true, data };
  if (!block || !('must' in block) || !('may' in block)) {
    return { file, must: [], may: [], out: [v(file, 'missing-block', `The command ${command.name} does not say which practice pages it reads: ` +
      'give its run.yaml a context block with must and may ("context: {must: [], may: []}" when it reads none), or a lead or the jobs of its roles, ' +
      'the role that does its work and collects its own context.')] };
  }
  return { file, must: list(block.must), may: list(block.may), out: [] };
}

/** The skills a text names. */
function skillsIn(text, skills) {
  return skills.filter((s) => new RegExp(`(?<![\\w/-])${s.name}(?![\\w-])`).test(text));
}

/** The violations of the parts of the commands whose roles collect their own context. */
function checkNewer(newer, commands, skills, agents) {
  const out = [];
  const older = commands.filter((c) => !newer.some((b) => b.command === c.name));
  const listed = new Set(older.flatMap((c) => blockOf(c)).flatMap((b) => b.must.concat(b.may)).flatMap((e) => list(e.for)));
  for (const b of newer) {
    const command = commands.find((c) => c.name === b.command);
    const started = new Set(Object.values(b.data.jobs || {}).flatMap((j) => list(j && j.agent ? j.agent : j)));
    const mine = agents.filter((a) => started.has(a.name));
    const own = skillsIn(mine.map((a) => read(a.file)).join('\n'), skills)
      .filter((s) => !listed.has(s.name) && !older.some((c) => skillsIn(read(c.file), [s]).length));
    for (const file of textsOf(command)) {
      for (const s of skillsIn(read(file), skills)) {
        out.push({ ...v(file, 'x', `The command ${command.name} names the skill ${s.name}. It holds the workflow only: the agent that ` +
          'does the work uses the skill.', lineOf(file, s.name)), rule: 'command/names-a-skill' });
      }
    }
    for (const part of [command, ...mine, ...own]) {
      const files = part === command ? textsOf(part).concat(b.file) : textsOf(part);
      for (const file of files) {
        for (const m of read(file).matchAll(PAGE)) {
          out.push(v(file, 'names-a-page', `The ${part.type} ${part.name} names the context page ${m[2]}. Its roles ask for what they ` +
            'must know: say which kind of knowledge it is, never the page.', lineOf(file, m[2])));
        }
      }
    }
    for (const s of own) {
      for (const who of [command, ...agents]) {
        if (new RegExp(`(?<![\\w-])${who.name}(?![\\w-])`).test(read(s.file))) {
          out.push(v(s.file, 'names-its-caller', `The skill ${s.name} names the ${who.type} ${who.name}. A skill says how one piece of work ` +
            'is done, and knows neither who asked for it nor what comes next.', lineOf(s.file, who.name)));
        }
      }
    }
  }
  return out;
}

const SAYS_WHEN = /^#+ .*\b(when this applies|when to choose|conditions|when to use|topic)\b|^conditions:|^\*\*Applies\*\*/im;

function lineOf(file, name) {
  const i = read(file).split('\n').findIndex((l) => l.includes(name));
  return i < 0 ? 1 : i + 1;
}

function practicePages(contextDir) {
  const out = [];
  const walk = (dir) => {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, e.name);
      if (e.isDirectory()) walk(full);
      else if (/\.(md|yaml)$/.test(e.name) && !e.name.startsWith('_')) out.push(path.relative(contextDir, full).split(path.sep).join('/'));
    }
  };
  for (const shelf of [...NAMED_SHELVES, ...CHOSEN_SHELVES]) {
    if (fs.existsSync(path.join(contextDir, shelf))) walk(path.join(contextDir, shelf));
  }
  return out.sort();
}

/**
 * @param {ReturnType<import('../discover')>} components
 * @param {string} targetDir - the components folder (source layout) or .claude (installed)
 * @param {'source'|'installed'} [layout]
 */
function check(components, targetDir, layout = 'source') {
  const commands = components.commands || [];
  const skills = components.skills || [];
  const agents = components.agents || [];
  let out = [];
  const reads = {}; // part name -> [{ page, line, file }]
  for (const part of [].concat(commands, skills, agents)) {
    for (const file of textsOf(part)) {
      const found = checkText(file, read(file), part);
      out = out.concat(found.out);
      reads[part.name] = (reads[part.name] || []).concat(found.pages.map((p) => ({ ...p, file })));
    }
  }
  const blocks = commands.map((c) => ({ command: c.name, ...blockOf(c) }));
  blocks.forEach((b) => { out = out.concat(b.out); });
  const newer = blocks.filter((b) => b.collects);
  out = out.concat(checkNewer(newer, commands, skills, agents));

  const contextDir = path.join(targetDir, 'context');
  if (layout === 'installed' || !fs.existsSync(contextDir)) return out;

  const parts = new Set([].concat(commands, skills, agents).map((p) => p.name));
  const given = {}; // part name -> the pages and shelves the lists give it
  const named = new Set();
  const shelves = new Set();
  for (const b of blocks) {
    for (const entry of b.must.concat(b.may)) {
      const name = entry.page || entry.shelf || '';
      const at = lineOf(b.file, name);
      const there = fs.existsSync(path.join(contextDir, name)) || ELSEWHERE.some((s) => name.startsWith(s));
      if (!name || !there) {
        out.push(v(b.file, 'no-such-page', `The list of /${b.command} names ${name || 'nothing'}, which context/ does not hold.`, at));
      }
      if (entry.page) named.add(entry.page);
      else shelves.add(name);
      for (const reader of list(entry.for)) {
        if (!parts.has(reader)) {
          out.push(v(b.file, 'no-such-reader', `The list of /${b.command} gives ${name} to ${reader}, which is no command, skill or agent.`, at));
        }
        (given[reader] = given[reader] || []).push(name);
      }
    }
    for (const entry of b.must) {
      for (const skill of skills.filter((s) => list(entry.for).includes(s.name))) {
        if (entry.page && !read(skill.file).includes(path.posix.basename(entry.page))) {
          out.push(v(b.file, 'never-read', `The list of /${b.command} gives ${entry.page} to the skill ${skill.name}, which never names it.`,
            lineOf(b.file, entry.page)));
        }
      }
    }
  }
  for (const part of [].concat(commands, skills)) {
    for (const r of reads[part.name] || []) {
      if (!(given[part.name] || []).some((g) => g === r.page || (g.endsWith('/') && r.page.startsWith(g)))) {
        out.push(v(r.file, 'not-given', `The ${part.type} ${part.name} reads ${r.page}, and no command's list gives it that page: ` +
          'it would not be there.', r.line));
      }
    }
  }
  for (const page of practicePages(contextDir)) {
    if (named.has(page) || page in NOT_FOR_A_RUN) continue;
    const chosen = CHOSEN_SHELVES.some((s) => page.startsWith(s)) && [...shelves].some((s) => page.startsWith(s));
    if (!chosen && newer.length && SAYS_WHEN.test(read(path.join(contextDir, page)).slice(0, 4000))) continue;
    if (!chosen) {
      out.push(v(path.join(contextDir, page), 'unused-page', `No command's list names ${page}, so nobody ever reads it: name it in the ` +
        'context block of the command that needs it, or delete it.'));
    }
  }
  return out;
}

module.exports = { check, checkText, NAMED_SHELVES, CHOSEN_SHELVES, NOT_FOR_A_RUN, GATHERER };
