import type { EngineInterface } from 'claude-code'

import type { Stands } from '../types'

// Phoenix purple (#7C3AED) and cyan (#0891B2), each in a lighter shade that reads on a dark terminal.
export const PURPLE = '#A78BFA'
export const PINK = '#F472B6'
export const LIGHT = '#BAE6FD'
/** The intents of Next, first to last, from strong to soft, so that the eye lands on what comes first. */
export const FADE = ['#22D3EE', '#35C4DB', '#48B5C8', '#5CA6B6', '#6F97A3']

/** One look for each way a piece of work stands. A colour means the same in both panels. */
export const LOOK: Record<Stands, { mark: string; color?: string }> = {
  waiting: { mark: '●', color: 'warning' },
  working: { mark: '●', color: PURPLE },
  finishing: { mark: '◆', color: PURPLE },
  stopped: { mark: '●' },
  held: { mark: '■', color: 'error' },
  queued: { mark: '○', color: LIGHT },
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

export async function read($: EngineInterface, path: string): Promise<string> {
  return $.fs.read(path).catch(() => '')
}

export type Place = { project: string; profile: string; list: string }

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
