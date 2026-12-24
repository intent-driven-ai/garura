import type { EngineInterface, Register } from 'claude-code'

import type { Stands } from '../types'

/** The agents that review work they did not make. Each starts fresh, and runs inside the session whose work it reviews. */
export const REVIEWERS = ['code-reviewer', 'security-auditor', 'coverage-reviewer', 'fresh-eyes-reviewer']

/** How long ago, from a time in seconds. */
export const since = (from: number | undefined): string => {
  if (!from) return ''
  const minutes = Math.floor((Date.now() / 1000 - from) / 60)
  return minutes < 1 ? 'just now' : minutes < 60 ? `${minutes} min` : minutes < 1440 ? `${Math.floor(minutes / 60)} h` : `${Math.floor(minutes / 1440)} days`
}

// A LEVEL is told by its form: an intent is bold cyan, the same in Now as in Next, an issue stands one step in, and what it says is
// grey. White blurs for the person, and a filled band drowns the issue under it. A STATE is told by its own hue, each light enough
// for a dark terminal and far from the others: violet has an agent on it, yellow waits on the person, coral is held up by other
// work, and sky blue comes next. A colour means the same in both panels.
export const INTENT = '#22D3EE'
export const WORKING = '#C4B5FD'
export const WAITING = '#FACC15'
export const HELD = '#FF8A65'
export const COMING = '#BAE6FD'
/** The intents of Next, first to last, from strong to soft, so that the eye lands on what comes first. */
export const FADE = [INTENT, '#35C4DB', '#48B5C8', '#5CA6B6', '#6F97A3']

/** One look for each way a piece of work stands. */
export const LOOK: Record<Stands, { mark: string; color?: string }> = {
  waiting: { mark: '●', color: WAITING },
  working: { mark: '●', color: WORKING },
  stopped: { mark: '●' },
  held: { mark: '■', color: HELD },
  queued: { mark: '○', color: COMING },
  listed: { mark: '' },
}

export const parse = (text: string): any => {
  try {
    return JSON.parse(text)
  } catch {
    return undefined
  }
}

export const strings = (value: unknown): string[] =>
  Array.isArray(value) ? value.filter((one): one is string => typeof one === 'string') : []

export const short = (text: string, most: number): string => {
  const flat = text.replace(/[`*]/g, '').replace(/\s+/g, ' ').trim()
  return flat.length > most ? flat.slice(0, most - 1).trimEnd() + '…' : flat
}

/** An issue as it is written where nothing else can stand: #12, or a key such as PAY-123. */
const ANY = '(?:#\\d+|[A-Z][A-Z0-9_]*-[1-9]\\d*)'
const bare = (id: string): string => id.replace('#', '')

/** The word before the dash where this project's tracker names its issues by a key, as its settings say; '' where they are numbers. */
let keyWord = ''
export function useKeys(word: unknown) {
  keyWord = typeof word === 'string' ? word : ''
}
/** An issue in a name somebody wrote. A key counts only with the project's own word, so ADR-081 and UTF-8 are never issues. */
const own = (): string => (keyWord === '' ? '#\\d+' : `(?<![\\w-])${keyWord}-[1-9]\\d*(?!\\w)`)

/** An issue as a person reads it: #12, and PAY-123 as it is. */
export const shownId = (id: string | number): string => (/^\d+$/.test(String(id)) ? `#${id}` : String(id))

/** The issue a line of the list is about: the one it starts with, or ends with in brackets. */
export const idIn = (line: string): string =>
  bare(line.match(new RegExp(`^${ANY}`))?.[0] ?? line.match(new RegExp(`\\((${ANY})\\)$`))?.[1] ?? '')

/** The issues a session has: every one its name starts with, else the one it names. */
export const idsIn = (called: string): string[] => {
  const start = called.match(new RegExp(`^(?:${own()}[\\s,:]*)+`))?.[0]
  return [...(start ?? called).matchAll(new RegExp(own(), 'g'))].slice(0, start === undefined ? 1 : undefined).map(one => bare(one[0]))
}

/** A session's name without the issues it names. */
export const withoutIds = (text: string): string => text.replace(new RegExp(`\\(?(?:${own()})\\)?[,:]?`, 'g'), '').trim()

export async function read($: EngineInterface, path: string): Promise<string> {
  return $.fs.read(path).catch(() => '')
}

export type Place = { project: string; profile: string; list: string }

/** Two folders can give one name to a list, such as my-app and my_app. The list says which folder it is for. */
export const isOfAnother = (list: any, project: string): boolean => typeof list?.project === 'string' && list.project !== project

/** The project's main folder, also from a worktree, and the person's own list for it, kept in the profile they work in. */
export async function placeOf($: EngineInterface): Promise<Place> {
  const root = await $.session.root()
  const git = await $.process
    .run(['git', '-C', root, 'rev-parse', '--path-format=absolute', '--git-common-dir'])
    .catch(() => undefined)
  const common = git?.exitCode === 0 ? git.stdout.trim() : ''
  const project = common.endsWith('/.git') ? common.slice(0, -'/.git'.length) : root
  const profile = (await $.env.get('CLAUDE_CONFIG_DIR')) || `${(await $.env.get('HOME')) ?? ''}/.claude`
  return { project, profile, list: `${profile}/work-tracker/${project.replace(/[^A-Za-z0-9]+/g, '-')}.json` }
}

/** The lines of JSON one of Garura's scripts prints, or undefined. The installed scripts are in the project's main folder. */
export async function ask($: EngineInterface, place: Place, script: string, args: string[]): Promise<any> {
  const ran = await $.process
    .run(['python3', `${place.project}/.claude/skills/${script}`, '--project', place.project, ...args], { cwd: place.project })
    .catch(() => undefined)
  return ran ? parse(ran.stdout) : undefined
}

/** The lines a person can open, in the order they are drawn, and the one the keyboard is on. */
export type Lines = { drawn: string[]; at: string }

/** A panel is taller than its window, and there the arrows would only scroll: they move from line to line instead, and past
 *  the first and the last one they show what stands above and below. A page with no line to open scrolls as it always does. */
export function walk(on: Parameters<Register>[0], pane: string, lines: Lines) {
  on('ui.focus', { requestId: pane }, async ($, e, next) => {
    const moved = await next(e)
    if (e.element) lines.at = e.element
    return moved
  }).catch(($, e, next) => next(e))

  on('ui.key', { component: 'Pane', requestId: pane, key: ['up', 'down'] }, async ($, e, next) => {
    if (lines.drawn.length === 0) return next(e)
    const to = lines.drawn[lines.drawn.indexOf(lines.at) + (e.key === 'down' ? 1 : -1)]
    if (to === undefined) void $.ui.scroll({ in: pane, to: e.key === 'down' ? 'end' : 'start' }).catch(() => undefined)
    else goTo($, pane, lines, to)
    return {}
  }).catch(($, e, next) => next(e))
}

export function goTo($: EngineInterface, pane: string, lines: Lines, key: string) {
  lines.at = key
  void $.ui.focus({ requestId: pane, key }).catch(() => undefined)
  void $.ui.scroll({ in: pane, to: { key }, block: 'center' }).catch(() => undefined)
}
