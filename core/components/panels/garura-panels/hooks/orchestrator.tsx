import { atom, read as see, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Board, Group, Piece, Report } from '../types'
import type { Model } from './model'
import { intentBy, modelOf, servedIn, wordsIn } from './model'
import type { Lines, Place } from './shared'
import { FADE, INTENT, LOOK, REVIEWERS, WAITING, WORKING, ask, idIn, idsIn, isOfAnother, parse, placeOf, read, short, shownId, since, strings, useKeys, walk, withoutIds } from './shared'

export const ORCHESTRATOR = 'garura-orchestrator'
// Listing the sessions takes about 0.1 s, and it runs only while the panel is open.
const EVERY_MS = 2_000
const TRACKER_EVERY_MS = 60_000
const REPORTED = 7
const DONE = 7
const SCRIPT = 'view-orchestrator/scripts/work_list.py'
const EMPTY: Board = {
  now: [], idle: [], groups: [], unjudged: [], later: [], done: [], reported: [], drift: [], driftSays: '', notes: [], hasModel: false, isOwnOrder: false,
}
const board = atom({ plugin: 'garura-panels', key: 'board' } as const, EMPTY, { shape: 'board-2' })
/** The piece of work that is open on the panel, by its key; '' is the whole board. */
const open = atom({ plugin: 'garura-panels', key: 'open' } as const, '', { shape: 'open-1' })

type Session = { id?: string; pid?: number; sessionId: string; cwd?: string; name?: string; status?: string; state?: string; startedAt?: number }
type Issue = { number: number | string; title: string; hurts: string | null; serves: string[]; says: string[] }
/** What the script found in the tracker and the model, once a minute. */
type Minute = { ok: boolean; open: Issue[]; done: { number: number | string; title: string }[]; drift: { number: number | string; title: string | null }[]; drift_says?: string; notes: string[]; code?: string[] }

let place: Place | undefined
let minute: Minute | undefined
/** The list as it was read last, and as it stood when the tracker was asked last. */
let listNow = '', listAsked = ''
let model: { at: string; parts: Model } = { at: '', parts: new Map() }
/** What each agent a session started is, by its id: that never changes. */
const roles = new Map<string, string>()
/** How often an agent's role was looked for in vain: its record may come a moment after it, and not after a minute. */
const looked = new Map<string, number>()
const LOOKS = 30
let timers: { cancel: () => void }[] = []
let isLooking = false
let isAsking = false
const lines: Lines = { drawn: [], at: '' }

/** Why a piece of work stands where it stands: how badly it hurts, how big it is, what it waits for. */
const reasons = (hurts: unknown, blast: unknown, after: unknown): string => {
  const first = strings(after).map(shownId)
  return [hurts, blast, first.length > 0 && 'after ' + first.join(', ')].filter(Boolean).join(' · ')
}

/** The models of the project, read again only when an index was written since. */
async function modelNow($: EngineInterface, list: any): Promise<Model> {
  const folder = `${place!.project}/.garura/product/product`
  const there = (await $.fs.list(folder).catch(() => [])).map((one: any) => String(one.name ?? one))
  const first = strings(list?.products).filter(name => there.includes(name))
  const names = [...first, ...there.filter(name => !first.includes(name)).sort()]
  const paths = names.map(name => [name, `${folder}/${name}/_index.yaml`] as const)
  const at = (await Promise.all(paths.map(async ([name, path]) => `${name}@${(await $.fs.stat(path).catch(() => undefined) as any)?.mtimeMs ?? ''}`))).join()
  if (at !== model.at) model = { at, parts: modelOf(await Promise.all(paths.map(async ([name, path]) => [name, await read($, path)] as [string, string]))) }
  return model.parts
}

/** The reviewers a session runs now. Claude Code lists a session's running agents in its state, and names the role of each in the
 *  agent's own record, which stands under the folder the session worked in when it started the agent: the project's or a worktree's. */
async function reviewsOf($: EngineInterface, one: Session, state: any): Promise<string[]> {
  const running = one.pid === undefined || !Array.isArray(state?.fan) ? [] : state.fan.filter((it: any) => it?.kind === 'agent' && !it.doneAt && /^[\w-]+$/.test(String(it.id)))
  if (running.length === 0) return []
  const unknown = running.filter((it: any) => !roles.has(it.id) && (looked.get(it.id) ?? 0) < LOOKS)
  if (unknown.length > 0) {
    const all = `${place!.profile}/projects`
    const own = place!.project.replace(/[^A-Za-z0-9]/g, '-')
    const folders = (await $.fs.list(all).catch(() => [])).map((it: any) => String(it.name ?? it)).filter(name => name === own || name.startsWith(own + '--'))
    for (const it of unknown) {
      looked.set(it.id, (looked.get(it.id) ?? 0) + 1)
      const records = await Promise.all(folders.map(folder => read($, `${all}/${folder}/${one.sessionId}/subagents/agent-${it.id}.meta.json`)))
      const role = records.map(text => parse(text)?.agentType).find(type => typeof type === 'string')
      if (role) roles.set(it.id, role.split(':').pop())
    }
  }
  return running.filter((it: any) => REVIEWERS.includes(roles.get(it.id) ?? ''))
    .map((it: any) => `${roles.get(it.id)!.replace(/-/g, ' ')}, ${since(it.startedAt / 1000)}`)
}

async function look($: EngineInterface): Promise<Board> {
  const at = place!
  const mine = await $.session.id()
  listNow = await read($, at.list)
  const kept = parse(listNow) ?? {}
  const isAnothers = isOfAnother(kept, at.project)
  const list = isAnothers ? {} : kept
  const parts = await modelNow($, list)
  const issues = new Map((minute?.open ?? []).map(one => [String(one.number), one]))
  // its own lists: what is kept in the state cannot be written to
  const got: Board = { ...EMPTY, now: [], idle: [], isOwnOrder: list.order === 'project', hasModel: parts.size > 0, drift: (minute?.drift ?? []).map(one => `${one.title ? short(one.title, 60) : 'Its title was not read'} (${shownId(one.number)})`), driftSays: minute?.drift_says ?? '', notes: [...(minute?.notes ?? [])] }
  if (isAnothers && got.notes.length === 0) got.notes.push(`The list of this folder's name is of another project, ${kept.project}, so it is not shown.`)

  /** The person's words, or the title of the model's intent that says the same: one intent, and never two of it. */
  const titled = (words: string | undefined) => words && (intentBy(parts, words)?.title ?? words)

  /** Where the code is in repositories of its own, the one a session's name says: "#17 web-app: reset link". */
  const codeOf = (called: string) => (minute?.code ?? []).find(name => withoutIds(called).startsWith(name + ': '))

  /** A piece of work with what its issue serves. A short name kept in the list stands for an issue's long title. */
  const piece = (issue: string, called: string, rest: Partial<Piece>): Piece => {
    const known = issues.get(issue)
    const at_ = codeOf(called)
    const words = (at_ ? at_ + ': ' : '') + (list.names?.[issue] || withoutIds(called).slice(at_ ? at_.length + 2 : 0) || known?.title || '')
    const one: Piece = { key: issue || called, name: issue ? `${shownId(issue)} ${short(words, 60)}`.trim() : called, stands: 'listed', detail: '', children: [], ...rest }
    // the person's own words for what the work is part of: they stand where the intent would, whatever the model holds
    const home = String(list.home?.[issue]?.[0] ?? '')
    const own = home !== '' && !/^(?:[a-z0-9-]+:)?bi-\d+$/.test(home) ? home : undefined
    const said = [list.serves?.[issue] ?? []].flat().map(String)
    const names = known?.serves.length ? known.serves : said.length > 0 ? said : own ? ['intent: ' + own] : []
    const theirs = titled(own ?? names.map(wordsIn).find(Boolean))
    if (parts.size > 0) {
      const served = servedIn(parts, names)
      const first = parts.get(home)?.title
      const intents = first && served.intents.includes(first) ? [first, ...served.intents.filter(title => title !== first)] : served.intents
      Object.assign(one, { parts: served.parts, intent: intents[0] ?? '', otherIntents: intents.slice(1), capability: served.capability, missing: served.missing, says: known?.says ?? [] })
    }
    if (theirs) Object.assign(one, { intent: theirs, otherIntents: [one.intent, ...(one.otherIntents ?? [])].filter(title => title && title !== theirs) })
    return one
  }

  /** One issue in two repositories names both: "#17 web-app, api: reset link". */
  const bothOf = (first: Piece, second: Piece): Partial<Piece> => {
    const codes = [first, second].map(one => codeOf(one.session ?? ''))
    if (!codes[0] || !codes[1] || codes[0] === codes[1]) return {}
    return { name: first.name.replace(`${codes[0]}: `, `${codes[0]}, ${codes[1]}: `) }
  }

  /** Two sessions on one issue are one piece of work: it stands as the more urgent of the two. */
  const add = (one: Piece) => {
    const urgent = ['waiting', 'working', 'stopped']
    const at_ = got.now.findIndex(other => other.key === one.key)
    const other = got.now[at_]
    if (!other) got.now.push(one)
    else got.now[at_] = { ...(urgent.indexOf(one.stands) < urgent.indexOf(other.stands) ? one : other), ...bothOf(other, one), session: `${other.session}" and "${one.session}`, reviews: [...(other.reviews ?? []), ...(one.reviews ?? [])] }
  }

  const under = new Map(Object.entries(list.under ?? {}).map(([child, parent]) => [child, String(parent)]))
  // what waits for other work, and what other work waits for, has not landed either
  const inList = new Set([...[...strings(list.next), ...strings(list.later)].map(idIn), ...under.keys(), ...under.values()])
  /** Started, and its issue still waits to land: what a session left behind is not done, and nobody may start it again. */
  const isOwed = (issue: string) => issue !== '' && (inList.has(issue) || issues.has(issue))
  const ran = await $.process.run(['claude', 'agents', '--json']).catch(() => undefined)
  const sessions = ran?.exitCode === 0 ? parse(ran.stdout) : undefined
  if (!Array.isArray(sessions)) got.notes.push('Could not list the sessions.')
  for (const one of (Array.isArray(sessions) ? sessions : []) as Session[]) {
    if (one.sessionId === mine || (one.cwd !== at.project && !one.cwd?.startsWith(at.project + '/'))) continue
    const called = one.name || one.sessionId.slice(0, 8)
    const numbers = idsIn(called)
    const has = numbers.length > 0 ? numbers : [String(list.sessions?.[called] ?? '')]
    const kept = one.id ? parse(await read($, `${at.profile}/jobs/${one.id}/state.json`)) : undefined
    const says = String(kept?.needs ?? kept?.detail ?? '')
    if (one.state === 'done' && one.pid === undefined && !has.some(isOwed)) continue
    const reviews = await reviewsOf($, one, kept)
    for (const issue of has) {
      const own_ = codeOf(called)
      const work = issue === '' ? undefined : parse(await read($, `${at.project}/.garura/project/issues/${issue}/checkpoint/executor${own_ ? '@' + own_ : ''}.json`))?.summary
      const phase = work?.phase ? `${work.phase}, ${work.done} of ${work.total} done` : undefined
      // of several issues in one session, each is called by its own words
      const own = has.length > 1 ? shownId(issue) : called
      const session = issue === has[0] ? { session: called, phase, reviews } : { session: called, phase, sameAs: shownId(has[0]!) }
      if (one.state === 'blocked') add(piece(issue, own, { stands: 'waiting', detail: says, ...session }))
      else if (one.state === 'working' || one.status === 'busy') add(piece(issue, own, { stands: 'working', detail: says, ...session }))
      else if (isOwed(issue)) add(piece(issue, own, { stands: 'stopped', detail: 'its session stopped, and it has not landed', ...session }))
      else got.idle.push(piece(issue, own, {}).name)
    }
  }

  const listed = (line: string): Piece => {
    const issue = idIn(line)
    const why = list.rank?.[issue]
    return piece(issue, line, { detail: why?.hurts ? reasons(why.hurts, why.blast, why.after) : '' })
  }
  // An issue a session works on has left Next and Later.
  const isFree = (one: Piece) => !got.now.some(other => other.key === one.key)
  const next = strings(list.next).map(listed).filter(isFree)
  const later = strings(list.later).map(listed).filter(isFree)

  // What waits for work that is going on stands under it, and comes back by itself when that has landed.
  const all = new Map([...later, ...next, ...got.now].map(one => [one.key, one]))
  const isUnderNow = (one: Piece): boolean => {
    const seen = new Set([one.key])
    for (let up = under.get(one.key); up !== undefined; up = under.get(up)) {
      if (seen.has(up) || !all.has(up)) return false
      seen.add(up)
      if (!under.has(up) || !all.has(under.get(up)!)) return got.now.some(top => top.key === up)
    }
    return false
  }
  const nested = [...all.values()].filter(isUnderNow)
  /** Built on code that has not landed: which, and why. It says so also when nobody works on the other yet. */
  const needsOf = (one: Piece): string | undefined => {
    const first = all.has(under.get(one.key) ?? '') ? under.get(one.key)! : undefined
    const why = String(list.why?.[one.key] ?? '')
    return first && `Needs ${shownId(first)} on main${why && ': ' + why}`
  }
  const grow = (one: Piece, isTop: boolean): Piece => {
    // While it builds it is at work, and it is held up once that is all it waits for. A question for the person stays in view.
    const needs = needsOf(one)
    const isAtWork = one.stands === 'waiting' || one.stands === 'working'
    return {
      ...one, needs,
      stands: isAtWork ? one.stands : needs && one.session ? 'held' : isTop ? one.stands : 'queued',
      detail: needs && one.stands !== 'waiting' ? needs : one.detail,
      children: nested.filter(child => under.get(child.key) === one.key).map(child => grow(child, false)),
    }
  }
  const isNested = (one: Piece) => nested.some(other => other.key === one.key)
  const waits = (one: Piece): boolean => one.stands === 'waiting' || one.children.some(waits)
  got.now = got.now.filter(one => !isNested(one)).map(one => grow(one, true))
  const rowOf = (one: Piece) => (waits(one) ? 0 : one.stands === 'stopped' ? 2 : 1)
  got.now = [0, 1, 2].flatMap(at_ => got.now.filter(one => rowOf(one) === at_))

  // The groups the list's script made, in its order, each issue as it stands in the list.
  const free = next.filter(one => !isNested(one)).map(one => ({ ...one, needs: needsOf(one) }))
  got.groups = (Array.isArray(list.groups) ? list.groups : []).flatMap((group: any): Group[] => {
    const pieces = strings(group.issues).flatMap(issue => free.filter(one => one.key === issue))
    if (pieces.length === 0) return []
    return [{
      intent: parts.get(String(group.intent))?.title ?? (titled(String(group.intent ?? '')) || 'No business intent'),
      isNamed: !group.capability && !!group.intent && !parts.has(String(group.intent)),
      capability: String(list.capabilities?.[group.capability] ?? parts.get(String(group.capability))?.title ?? group.capability ?? ''),
      why: !group.hurts ? 'not judged yet' : reasons(group.hurts, group.blast, group.after) + (strings(group.after).length > 0 ? '' : ' · can start now'),
      pieces,
    }]
  })
  got.unjudged = free.filter(one => !got.groups.some(group => group.pieces.some(other => other.key === one.key)))
  got.later = later.filter(one => !isNested(one)).map(one => ({ ...one, needs: needsOf(one) }))

  got.done = (minute?.done ?? []).map(one => `${short(list.names?.[one.number] ?? one.title, 60)} (${shownId(one.number)})`).slice(0, DONE)
  got.reported = (minute?.open ?? []).filter(one => !all.has(String(one.number))).slice(0, REPORTED).map((one): Report => ({
    number: one.number, title: short(list.names?.[one.number] ?? one.title, 60), stops: one.hurts === 'stops',
  }))
  return got
}

/** However the panel was closed, all of it stops: the next look finds it gone. */
async function isStillOpen($: EngineInterface): Promise<boolean> {
  if ((await $.ui.panes()).some(pane => pane.id === ORCHESTRATOR)) return true
  for (const timer of timers) timer.cancel()
  timers = []
  return false
}

async function refresh($: EngineInterface) {
  if (isLooking) return
  isLooking = true
  try {
    if (!(await isStillOpen($))) return
    place ??= await placeOf($)
    const now = await look($)
    await update($, board, old => (JSON.stringify(old) === JSON.stringify(now) ? old : now))
  } catch (why) {
    // A panel that cannot show something says so; it is never left blank.
    const note = `The panel could not be filled: ${short(String(why), 200)}`
    await update($, board, old => (old.notes.includes(note) ? old : { ...old, notes: [note] }))
  } finally {
    isLooking = false
  }
  // somebody changed the list, such as when work landed: the tracker has news too, and nobody waits a minute for it
  if (minute !== undefined && listNow !== listAsked) void askTracker($).catch(() => undefined)
}

async function askTracker($: EngineInterface) {
  if (isAsking) return
  isAsking = true
  try {
    if (!(await isStillOpen($))) return
    place ??= await placeOf($)
    const found = await ask($, place, SCRIPT, ['minute'])
    // What was read before stays while the tracker cannot be reached, with the reason beside it.
    if (found?.ok) {
      minute = found
      useKeys(found.key)
    }
    // Drift asks no tracker, so it is as new as ever.
    else minute = { ...(minute ?? { open: [], done: [], drift: [] }), ...(Array.isArray(found?.drift) && { drift: found.drift, drift_says: found.drift_says }), ok: false, notes: strings(found?.notes).length ? found.notes : ["Garura's list could not be read."] }
    listAsked = await read($, place.list)
  } finally {
    isAsking = false
  }
  await refresh($)
}

/** Fills the panel and keeps it current. The sessions do not wait for the tracker. */
function keepCurrent($: EngineInterface) {
  if (timers.length > 0) return
  timers = [
    $.clock.every(EVERY_MS, () => void refresh($).catch(() => undefined)),
    $.clock.every(TRACKER_EVERY_MS, () => void askTracker($).catch(() => undefined)),
  ]
  void refresh($).catch(() => undefined)
  void askTracker($).catch(() => undefined)
}
export async function showOrchestrator($: EngineInterface) {
  await $.ui.open({ id: ORCHESTRATOR, title: "The project's work", focus: true })
  keepCurrent($)
}

/** What this session must still know when its conversation was shortened: how the work is run, and where its notes are. */
export async function remind($: EngineInterface) {
  // nothing is told to Claude once the person closed the panel; typing the command again brings the page back with it
  if (!(await $.ui.panes()).some(pane => pane.id === ORCHESTRATOR)) return
  place ??= await placeOf($)
  const page = await read($, `${place.project}/.claude/skills/view-orchestrator/reference/way-of-working.md`)
  if (page === '') return
  const text = `This session runs the project's work (/view-orchestrator). Its conversation was shortened, so here again is how. What is particular to this project is in its notes: read ${place.list.replace(/\.json$/, '.md')} before you act.\n\n${page}`
  await $.session.append({ message: { type: 'user', content: [{ type: 'text', text }] } })
}

const allOf = (pieces: Piece[]): Piece[] => pieces.flatMap(one => [one, ...allOf(one.children)])
const everyPiece = (now: Board): Piece[] => allOf([...now.now, ...now.groups.flatMap(group => group.pieces), ...now.unjudged, ...now.later])

export function drawOrchestrator(on: Parameters<Register>[0]) {
  walk(on, ORCHESTRATOR, lines)

  on('ui.key', { component: 'Pane', requestId: ORCHESTRATOR, key: ['left', 'backspace', 'escape'] }, async ($, e, next) => {
    const from = await see($, open)
    if (from === '') return next(e)
    await update($, open, () => '')
    // back on the line the person came from
    void $.ui.focus({ requestId: ORCHESTRATOR, key: from }).catch(() => undefined)
    return {}
  })

  on('ui.render', { component: 'Pane', requestId: ORCHESTRATOR }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const now = await see($, board)
    const key = await see($, open)
    const chosen = everyPiece(now).find(one => 'w:' + one.key === key)
    // Drawn means on screen. After this code reloads its timers are gone: start again, outside the drawing.
    if (timers.length === 0) $.clock.after(0, () => keepCurrent($))

    const letters = (one: Piece) =>
      one.parts && [([' I', 'intent'] as const), (['C', 'capability'] as const), (['F', 'feature'] as const)].map(([letter, part]) => (
        <Text bold color={one.parts![part] ? 'success' : 'error'}>{' ' + letter}</Text>
      ))

    if (chosen) {
      lines.drawn = []
      return pageOf(chosen)
    }

    const title = (text: string, count: number, color?: string) => (
      <Text bold color={color} dimColor={color === undefined}>{text} ({count})</Text>
    )
    const line = (one: Piece, before: string, isDim: boolean) => (
      <Button key={'w:' + one.key} plain autoFocus={'w:' + one.key === lines.drawn[0] ? true : undefined} onPress={() => update($, open, () => 'w:' + one.key)}>
        <Text dimColor={isDim}>{before}</Text>
        <Text bold={one.session !== undefined} color={LOOK[one.stands].color} dimColor={isDim}>{(LOOK[one.stands].mark + ' ' + one.name).trimStart()}</Text>
        {letters(one)}
      </Button>
    )
    /** A line of work nobody has started, and what it is built on. */
    const listedLine = (one: Piece, before: string) => (
      <Box flexDirection="column">
        {line(one, before, true)}
        {one.needs && <Box paddingLeft={4}><Text dimColor>{one.needs}</Text></Box>}
      </Box>
    )
    const tree = (pieces: Piece[], isTop: boolean): any =>
      pieces.map((one, at) => (
        <Box flexDirection="column" paddingLeft={isTop && one.intent === undefined ? 0 : 2}>
          {line(one, at === pieces.length - 1 ? '└ ' : '├ ', false)}
          {one.detail !== '' && (
            <Box paddingLeft={4}>
              <Text dimColor={one.stands !== 'waiting' || one.sameAs !== undefined}>{one.sameAs ? `in one session with ${one.sameAs}` : short(one.detail, 150)}</Text>
            </Box>
          )}
          {(one.reviews ?? []).map(who => <Box paddingLeft={4}><Text color={WORKING}>Review: {who}</Text></Box>)}
          {tree(one.children, false)}
        </Box>
      ))

    const intents: { title?: string; pieces: Piece[] }[] = []
    for (const one of now.now) {
      const same = intents.find(other => other.title === one.intent)
      if (same) same.pieces.push(one)
      else intents.push({ title: one.intent, pieces: [one] })
    }
    const inNext = [...new Set(now.groups.map(group => group.intent))]
    lines.drawn = [...intents.flatMap(intent => allOf(intent.pieces)), ...inNext.flatMap(intent => now.groups.filter(group => group.intent === intent)).flatMap(group => group.pieces), ...now.unjudged, ...now.later].map(one => 'w:' + one.key)
    const waiting = allOf(now.now).filter(one => one.stands === 'waiting' && one.sameAs === undefined).length

    return (
      <Box flexDirection="column" gap={1}>
        {now.notes.map(note => <Text color="warning">{note}</Text>)}
        <Box flexDirection="column" gap={1}>
          <Box>
            {title('Now', now.now.length, 'text')}
            {waiting > 0 && <Text bold color={WAITING}>{'  ' + waiting} waiting on you</Text>}
          </Box>
          {now.now.length === 0 && <Text dimColor>No other session is at work.</Text>}
          {intents.map(intent => (
            <Box flexDirection="column">
              {intent.title !== undefined && <Text bold color={INTENT}>{intent.title || 'No business intent'}</Text>}
              {tree(intent.pieces, true)}
            </Box>
          ))}
        </Box>
        <Box flexDirection="column" gap={1}>
          <Box>
            {title('Next, in order', now.groups.length + now.unjudged.length)}
            {now.groups.length > 0 && <Text dimColor>{now.isOwnOrder ? "  this project's own order" : "  Garura's own order"}</Text>}
          </Box>
          {inNext.length + now.unjudged.length === 0 && <Text dimColor>Say in the chat which issue comes next.</Text>}
          {inNext.map((intent, at) => (
            <Box flexDirection="column">
              <Text bold color={FADE[Math.min(at, FADE.length - 1)]}>{at + 1}. {intent}</Text>
              {now.groups.filter(group => group.intent === intent).map((group, nth, all) => (
                <Box flexDirection="column" paddingLeft={3}>
                  <Text>
                    {nth === all.length - 1 ? '└ ' : '├ '}
                    {group.isNamed ? '' : `${group.capability || 'No capability named'}  `}
                    <Text dimColor>{group.why}</Text>
                  </Text>
                  {group.pieces.map((one, at) => (
                    <Box paddingLeft={4}>{listedLine(one, at === group.pieces.length - 1 ? '└ ' : '├ ')}</Box>
                  ))}
                </Box>
              ))}
            </Box>
          ))}
          {now.unjudged.length > 0 && (
            <Box flexDirection="column">
              <Text dimColor>Not judged yet</Text>
              {now.unjudged.map(one => <Box paddingLeft={2}>{listedLine(one, '')}</Box>)}
            </Box>
          )}
        </Box>
        {(now.drift.length > 0 || now.driftSays) && (
          <Box flexDirection="column">
            {title('Drift: finished, not learned from yet, needs /learn-work', now.drift.length, 'error')}
            {now.driftSays && <Text>{now.driftSays}</Text>}
            {now.drift.map(text => <Text>≠ {text}</Text>)}
          </Box>
        )}
        <Box flexDirection="column">
          {title('Done lately', now.done.length, 'success')}
          {now.done.map(text => <Text color="success">✓ {text}</Text>)}
        </Box>
        <Box flexDirection="column">
          {title('Reported lately', now.reported.length)}
          {now.reported.map(one => (
            <Text bold={one.stops} color={one.stops ? 'error' : undefined} dimColor={!one.stops}>• {one.title} ({shownId(one.number)})</Text>
          ))}
        </Box>
        <Box flexDirection="column">
          {title('Later', now.later.length)}
          {now.later.map(one => listedLine(one, '• '))}
        </Box>
        {now.idle.length > 0 && (
          <Box flexDirection="column">
            {title('Open but idle', now.idle.length)}
            {now.idle.map(name => <Text dimColor>• {name}</Text>)}
          </Box>
        )}
      </Box>
    )

    function pageOf(one: Piece) {
      const words = { waiting: 'Waits on you', working: 'An agent works on it',
        stopped: 'Its session stopped before it landed', held: 'Waits for other work to land', queued: 'Queued, no session yet', listed: 'Not started' }[one.stands]
      const there = one.parts && ([['the intent', one.parts.intent], ['the capability', one.parts.capability], ['the feature', one.parts.feature]] as const)
      const has = there?.filter(([, isThere]) => isThere).map(([word]) => word) ?? []
      const lacks = there?.filter(([, isThere]) => !isThere).map(([word]) => word) ?? []
      return (
        <Box flexDirection="column" gap={1}>
          <Button key="back" plain autoFocus onPress={async () => {
            await update($, open, () => '')
            void $.ui.focus({ requestId: ORCHESTRATOR, key: 'w:' + one.key }).catch(() => undefined)
          }}>‹ Back</Button>
          <Box flexDirection="column">
            <Text bold color={LOOK[one.stands].color}>{one.name}</Text>
            <Text dimColor>{words}{one.session ? `, in the session "${one.session}"` : ''}</Text>
            {one.phase && <Text dimColor>{one.phase}</Text>}
          </Box>
          {one.detail !== '' && <Text>{one.detail}</Text>}
          {one.needs && one.needs !== one.detail && <Text>{one.needs}</Text>}
          {(one.reviews ?? []).map(who => <Text color={WORKING}>Review: {who}</Text>)}
          {one.parts && (
            <Box flexDirection="column">
              <Text>Serves: <Text color={INTENT}>{one.intent || 'no business intent'}</Text></Text>
              {(one.otherIntents ?? []).map(title => <Text>Serves too: <Text color={INTENT}>{title}</Text></Text>)}
              {has.length > 0 && <Text color="success">In the model: {has.join(', ')}</Text>}
              {lacks.length > 0 && <Text color="error">Not in the model: {lacks.join(', ')}{one.missing?.length ? ` (${one.missing.join(', ')})` : ''}</Text>}
              {!!one.says?.length && <Text color="warning">Its own line names something else: {one.says.join(', ')}</Text>}
            </Box>
          )}
          {one.children.length > 0 && (
            <Box flexDirection="column">
              <Text>What waits for it</Text>
              {allOf(one.children).map(child => <Text color={LOOK[child.stands].color}>{LOOK[child.stands].mark} {child.name}</Text>)}
            </Box>
          )}
        </Box>
      )
    }
  })
}
