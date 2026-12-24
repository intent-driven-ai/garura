import { atom, read as see, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { IssueWork, Phase, Sheet, Spot, Task } from '../types'
import type { Lines, Place } from './shared'
import { COMING, HELD, WAITING, WORKING, ask, goTo, placeOf, short, walk } from './shared'

export const EXECUTOR = 'garura-executor'
// A look asks whether anything is newer than the last one, about 10 ms. The tasks are worked out again only when something is.
const EVERY_MS = 2_000
const TRACKER_EVERY_MS = 60_000
/** With no issue there are no notes to compare with, so the session's own list is read every fifth look. */
const LOOSE_EVERY = 5
const SCRIPT = 'garura-panels/scripts/read_tasks.py'
const PHASES = ['product', 'spec', 'design', 'code', 'validate', 'run']
const HOW = 'Work starts with an issue. Give its number: /view-executor #14'
const EMPTY: Sheet = { isReady: false, isBusy: false, issues: [], loose: [], notes: [] }
const TOP: Spot = { issue: '', phase: '', task: '', was: '' }

const sheet = atom({ plugin: 'garura-panels', key: 'sheet' } as const, EMPTY, { shape: 'sheet-1' })
const spot = atom({ plugin: 'garura-panels', key: 'spot' } as const, TOP, { shape: 'spot-1' })
/** The issues the person typed after the command. They stay this session's until others are typed. */
const given = atom({ plugin: 'garura-panels', key: 'given' } as const, [] as string[], { shape: 'given-1' })
/** The issues Claude was given the note for: once for each. */
const told = atom({ plugin: 'garura-panels', key: 'told' } as const, [] as string[], { shape: 'told-1' })

/** One look for each state. A colour means the same in both panels. */
const LOOK: Record<Phase['state'], { mark: string; color?: string; words: string }> = {
  doing: { mark: '▶', color: WORKING, words: 'In progress' },
  yours: { mark: '■', color: WAITING, words: 'Blocked by you' },
  held: { mark: '■', color: HELD, words: 'Blocked by other work' },
  later: { mark: '□', color: COMING, words: 'Will be blocked' },
  again: { mark: '↻', color: WAITING, words: 'Check again' },
  planned: { mark: '·', color: COMING, words: 'Planned' },
  done: { mark: '✓', color: 'success', words: 'Done' },
  out: { mark: '–', words: 'Left out' },
  none: { mark: '–', words: 'not needed' },
  skipped: { mark: '–', words: 'skipped' },
}
/** The states of a phase's tasks, in the order a person needs them. */
const ORDER = ['doing', 'yours', 'held', 'again', 'later', 'planned', 'done', 'out'] as const

let place: Place | undefined
let timers: { cancel: () => void }[] = []
let isLooking = false
let isAsking = false
/** Something happened in the session since the last look, or the person asked for one. */
let isDue = true
/** Claude changed files or wrote tasks down since the panel opened. */
let hasWorked = false
let looks = 0
let agentsThen = ''
/** What the tracker said of an issue it could not give. An issue that is not there keeps no notes, so it stands only here. */
let problems: Record<string, string> = {}
const lines: Lines = { drawn: [], at: '' }

const since = (from: number | undefined): string => {
  if (!from) return ''
  const minutes = Math.floor((Date.now() / 1000 - from) / 60)
  return minutes < 1 ? 'just now' : minutes < 60 ? `${minutes} min` : minutes < 1440 ? `${Math.floor(minutes / 60)} h` : `${Math.floor(minutes / 1440)} days`
}
const count = (phase: Phase): string => {
  if (phase.state === 'none' || phase.state === 'skipped') return LOOK[phase.state].words
  if (phase.total === 0 || (phase.done === 0 && phase.yours === 0 && phase.state === 'planned')) return ''
  if (phase.state === 'done') return ''
  return [`${phase.done} of ${phase.total} done`, phase.yours > 0 && `${phase.yours} need${phase.yours === 1 ? 's' : ''} you`, phase.state === 'again' && 'check again'].filter(Boolean).join(', ')
}

async function isStillOpen($: EngineInterface): Promise<boolean> {
  if ((await $.ui.panes()).some(pane => pane.id === EXECUTOR)) return true
  for (const timer of timers) timer.cancel()
  timers = []
  return false
}

/** Whether a file of the work is newer than the last look. The names inside the hidden eval are not even listed. */
async function isNewer($: EngineInterface, root: string, issues: string[]): Promise<boolean> {
  const first = issues[0]
  if (first === undefined) return ++looks % LOOSE_EVERY === 0
  const notes = `${place!.project}/.garura/project/issues/${first}/checkpoint/executor.json`
  const git = (await $.process.run(['git', '-C', root, 'rev-parse', '--absolute-git-dir']).catch(() => undefined))?.stdout.trim()
  const watched = [...issues.map(issue => `${root}/.garura/project/issues/${issue}`), `${root}/.garura/product`, `${place!.profile}/tasks/${await $.session.id()}`, git && `${git}/logs/HEAD`]
  const found = await $.process
    .run(['find', ...watched.filter((one): one is string => Boolean(one)), '-path', '*/evidence/eval', '-prune', '-o', '-type', 'f', '-not', '-name', 'executor.json*', '-newer', notes, '-print', '-quit'])
    .catch(() => undefined)
  if (found?.stdout.trim()) return true
  // An issue nobody confirmed has no notes to compare with. A folder that is not there yet is no reason to look.
  return Boolean(found?.stderr.includes('executor.json')) && ++looks % LOOSE_EVERY === 0
}

async function look($: EngineInterface) {
  if (isLooking) return
  isLooking = true
  try {
    if (!(await isStillOpen($))) return
    place ??= await placeOf($)
    const [root, info, agents, before] = await Promise.all([$.session.root(), $.session.info(), $.agent.list().catch(() => []), see($, sheet)])
    const running = [...new Set(agents.filter(one => one.status === 'running').map(one => one.type))].sort()
    const status = info.state?.status ?? 'idle'
    const signature = [root, status, ...running].join()
    if (!isDue && signature === agentsThen && !(await isNewer($, root, before.issues.map(one => one.number)))) return
    isDue = false
    agentsThen = signature
    const typed = await see($, given)
    const found = await ask($, place, SCRIPT, [
      'read', '--root', root, '--session', await $.session.id(), '--named', await nameOf($),
      ...(typed.length > 0 ? ['--issue', ...typed] : []), ...(running.length > 0 ? ['--agents', ...running] : []),
      ...(status === 'busy' ? ['--busy'] : []), ...(status === 'waiting' ? ['--asks'] : []),
    ])
    const now: Sheet = found?.ok
      ? { isReady: true, isBusy: status !== 'idle', issues: found.issues.map((one: IssueWork) => ({ ...one, problem: one.problem ?? problems[one.number] ?? null })), loose: found.loose, notes: found.notes }
      : { ...before, isReady: true, notes: [found?.plain ?? "The work could not be read: Garura's script gave no answer."] }
    await update($, sheet, old => (JSON.stringify(old) === JSON.stringify(now) ? old : now))
    if (found?.ok) {
      if (now.issues.some(one => !before.issues.some(old => old.number === one.number))) void askTracker($).catch(() => undefined)
      await tell($, now.issues)
    }
  } catch (why) {
    // A panel that cannot show something says so; it is never left blank.
    const note = `The panel could not be filled: ${short(String(why), 200)}`
    await update($, sheet, old => (old.notes.includes(note) ? old : { ...old, isReady: true, notes: [note] }))
  } finally {
    isLooking = false
  }
}

/** The session's name, as Claude Code lists it. */
async function nameOf($: EngineInterface): Promise<string> {
  const ran = await $.process.run(['claude', 'agents', '--json']).catch(() => undefined)
  if (ran?.exitCode !== 0) return ''
  const mine = await $.session.id()
  try {
    return String(JSON.parse(ran.stdout).find((one: any) => one.sessionId === mine)?.name ?? '')
  } catch {
    return ''
  }
}

async function askTracker($: EngineInterface) {
  if (isAsking) return
  isAsking = true
  try {
    if (!(await isStillOpen($))) return
    place ??= await placeOf($)
    const issues = (await see($, sheet)).issues.map(one => one.number)
    if (issues.length === 0) return
    const said = await ask($, place, SCRIPT, ['ask', '--root', await $.session.root(), '--issue', ...issues])
    problems = Object.fromEntries((said?.issues ?? []).filter((one: any) => one.problem).map((one: any) => [one.number, String(one.problem)]))
    isDue = true
  } finally {
    isAsking = false
  }
  await look($)
}

/** When no command does the work, Claude names its phase and keeps its tasks. It is told once for an issue. */
async function tell($: EngineInterface, issues: IssueWork[]) {
  const before = await see($, told)
  const one = issues.find(issue => issue.running === '' && !before.includes(issue.number) && issue.named_by !== 'person')
  if (one === undefined || !(hasWorked || (!one.is_clear && (await $.session.turns()) > 0))) return
  await update($, told, old => [...old, one.number])
  const text = `The task panel is open for ${one.id}, and no Garura command is doing this work. When a command fits it, use that command. Else name its phase, ` +
    `Product, Spec, Design, Code, Validate or Run: python3 "${place!.project}/.claude/skills/${SCRIPT}" phase --issue ${one.number} --name <the phase>. ` +
    'Keep its tasks in your task list, a few words each, and mark each one as you start and finish it. Write no tasks while a Garura command runs.'
  await $.session.append({ message: { type: 'user', content: [{ type: 'text', text }] } })
}

/** Fills the panel and keeps it current. What the tracker says comes after what the files say. */
function keepCurrent($: EngineInterface) {
  if (timers.length > 0) return
  timers = [
    $.clock.every(EVERY_MS, () => void look($).catch(() => undefined)),
    $.clock.every(TRACKER_EVERY_MS, () => void askTracker($).catch(() => undefined)),
  ]
  isDue = true
  void look($).then(() => askTracker($)).catch(() => undefined)
}

/** What was typed after the command: issues, or the phase the work is in. Gives a sentence when it is neither. */
export async function showExecutor($: EngineInterface, args: string): Promise<string | undefined> {
  const typed = [...args.matchAll(/#?(\d+)\b|\b([A-Z][A-Z0-9]+-\d+)\b/g)].map(one => (one[2] ?? one[1])!)
  const word = args.replace(/#?\d+\b|\b[A-Z][A-Z0-9]+-\d+\b/g, '').trim().toLowerCase()
  if (typed.length > 0) {
    await update($, given, () => typed)
    await update($, spot, () => TOP)
  }
  if (word !== '') {
    const said = await namePhase($, word, typed[0])
    if (said !== undefined) return said
  }
  await $.ui.open({ id: EXECUTOR, title: 'This work', focus: true })
  isDue = true
  keepCurrent($)
  return undefined
}

/** The person's word on the phase. It stays until a command they type later does the work of another one. */
async function namePhase($: EngineInterface, name: string, issue?: string): Promise<string | undefined> {
  place ??= await placeOf($)
  if (!PHASES.includes(name)) return `"${name}" is no phase. The phases are Product, Spec, Design, Code, Validate and Run.`
  const mine = issue ?? ((await see($, spot)).issue || (await see($, sheet)).issues[0]?.number)
  const found = await ask($, place, SCRIPT, [
    'phase', '--root', await $.session.root(), '--session', await $.session.id(), '--named', await nameOf($), '--name', name, '--by', 'person', ...(mine ? ['--issue', mine] : []),
  ])
  isDue = true
  void look($).catch(() => undefined)
  return found?.ok ? undefined : (found?.plain ?? "The phase could not be kept: Garura's script gave no answer.")
}

/** One level up, on the line the person came from. False on the first level. */
async function goBack($: EngineInterface): Promise<boolean> {
  const from = await see($, spot)
  const several = (await see($, sheet)).issues.length > 1
  if (from.task !== '') {
    await update($, spot, old => ({ ...old, task: '' }))
    goTo($, EXECUTOR, lines, 't:' + from.task)
  } else if (from.phase !== '') {
    await update($, spot, old => ({ ...old, phase: '' }))
    goTo($, EXECUTOR, lines, 'p:' + from.phase)
  } else if (from.issue !== '' && several) {
    await update($, spot, () => TOP)
    goTo($, EXECUTOR, lines, 'i:' + from.issue)
  } else return false
  return true
}

export function drawExecutor(on: Parameters<Register>[0]) {
  walk(on, EXECUTOR, lines)

  on('ui.key', { component: 'Pane', requestId: EXECUTOR, key: ['left', 'backspace', 'escape'] }, async ($, e, next) =>
    (await goBack($)) ? {} : next(e),
  ).catch(($, e, next) => next(e))

  // Files and tasks Claude writes itself are work no command does, unless a command runs: the script knows that.
  on('tool.call', { tool: ['Edit', 'Write', 'NotebookEdit', 'TaskCreate'] }, async ($, e, next) => {
    const done = await next(e)
    if (timers.length > 0 && e.agentId === undefined) hasWorked = true
    return done
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'Pane', requestId: EXECUTOR }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const now = await see($, sheet)
    const at = await see($, spot)
    // Drawn means on screen. After this code reloads its timers are gone: start again, outside the drawing.
    if (timers.length === 0) $.clock.after(0, () => keepCurrent($))

    const notes = now.notes.map(note => <Text color="warning">{note}</Text>)
    const issue = now.issues.length === 1 ? now.issues[0] : now.issues.find(one => one.number === at.issue)
    const phase = issue?.phases.find(one => one.id === at.phase)
    const task = phase?.tasks.find(one => one.id === at.task)
    const drawn: string[] = []
    lines.drawn = drawn
    const row = (key: string, onPress: () => void, children: any) => {
      drawn.push(key)
      return (
        <Button key={key} plain autoFocus={drawn.length === 1 ? true : undefined} onPress={onPress}>
          {children}
        </Button>
      )
    }
    const mark = (state: Phase['state'], text: string, isStrong = false) => (
      <Text bold={isStrong} color={LOOK[state].color} dimColor={LOOK[state].color === undefined}>{`${LOOK[state].mark} ${text}`}</Text>
    )

    if (!now.isReady) return <Text dimColor>Setting up…</Text>
    if (now.issues.length === 0) return noIssue()
    if (issue === undefined) return several()
    if (task !== undefined) return pageOf(issue, phase!, task)
    if (phase !== undefined) return tasksOf(issue, phase)
    return summary(issue)

    function noIssue() {
      return (
        <Box flexDirection="column" gap={1}>
          {notes}
          <Box flexDirection="column">
            <Text bold color="warning">No issue yet</Text>
            <Text color="warning">{HOW}</Text>
          </Box>
          {now.loose.length > 0 && (
            <Box flexDirection="column">
              <Text dimColor>This session's work</Text>
              {now.loose.map(one => mark(one.state, one.name))}
            </Box>
          )}
        </Box>
      )
    }

    function several() {
      return (
        <Box flexDirection="column" gap={1}>
          {notes}
          <Text bold>{now.issues.length} issues in this session</Text>
          {now.issues.map(one => {
            const here = one.phases.find(phase => phase.id === one.now)!
            return (
              <Box flexDirection="column">
                {row('i:' + one.number, () => update($, spot, () => ({ ...TOP, issue: one.number })), mark(here.state, titleOf(one), true))}
                <Box paddingLeft={2}>
                  <Text dimColor>{[here.name, count(here)].filter(Boolean).join(', ')}</Text>
                </Box>
              </Box>
            )
          })}
        </Box>
      )
    }

    function titleOf(one: IssueWork) {
      return one.title === '' ? one.id : `${short(one.title, 80)} (${one.id})`
    }

    function summary(one: IssueWork) {
      const live = one.phases.flatMap(phase => phase.tasks).filter(task => one.tasks_now.includes(task.id))
      const asks = one.phases.flatMap(phase => phase.tasks.filter(task => task.state === 'yours').map(task => [phase, task] as const))
      const by = { claude: 'named by Claude', person: 'named by you', work: '', kind: '' }[one.named_by]
      return (
        <Box flexDirection="column" gap={1}>
          {notes}
          {now.issues.length > 1 && back()}
          {one.problem && <Text color="warning">{one.problem}</Text>}
          <Text bold>{titleOf(one)}</Text>
          <Box flexDirection="column">
            {one.phases.map(phase =>
              row('p:' + phase.id, () => void enter(one, phase), [
                mark(phase.state, phase.name.padEnd(10), phase.id === one.now),
                <Text dimColor>{[count(phase), phase.id === one.now && by].filter(Boolean).join(' · ')}</Text>,
              ]),
            )}
          </Box>
          {asks.length > 0 && (
            <Box flexDirection="column">
              <Text bold color={WAITING}>Needs you</Text>
              {asks.map(([phase, task]) => (
                <Box flexDirection="column">
                  {row('n:' + task.id, () => update($, spot, () => ({ issue: one.number, phase: phase.id, task: task.id, was: one.now })), mark('yours', task.name))}
                  {task.question && (
                    <Box paddingLeft={2}>
                      <Text>{short(task.question, 200)}</Text>
                    </Box>
                  )}
                </Box>
              ))}
            </Box>
          )}
          <Box flexDirection="column">
            {live.length === 0 && asks.length === 0 && <Text dimColor>{now.isBusy ? 'Claude is working.' : 'Nothing is running.'}</Text>}
            {live.map(task => (
              <Box flexDirection="column">
                {mark('doing', task.name)}
                <Box paddingLeft={2}>
                  <Text dimColor>{[task.who, since(task.since)].filter(Boolean).join(', ')}</Text>
                </Box>
              </Box>
            ))}
            {one.next && row('next', () => void offer(one.next!.command), [<Text>Next: </Text>, <Text bold color={COMING}>{one.next.command}</Text>])}
            {one.next && (
              <Box paddingLeft={2}>
                <Text dimColor>{one.next.why}</Text>
              </Box>
            )}
          </Box>
        </Box>
      )
    }

    /** Opens a phase on its first task. */
    async function enter(one: IssueWork, phase: Phase) {
      await update($, spot, () => ({ issue: one.number, phase: phase.id, task: '', was: one.now }))
      const first = ORDER.flatMap(state => phase.tasks.filter(task => task.state === state))[0]
      if (first) goTo($, EXECUTOR, lines, 't:' + first.id)
    }

    /** The command goes in the prompt for the person to read and send. What they were typing is never touched. */
    async function offer(command: string) {
      const draft = await $.prompt.read()
      if (draft.text.trim() !== '') return void $.ui.toast('Your prompt holds text, so it stays as it is.')
      await $.prompt.fill({ text: command })
    }

    function back() {
      return row('back', () => void goBack($), <Text>‹ Back</Text>)
    }

    function moved(one: IssueWork, phase: Phase) {
      const there = one.phases.find(other => other.id === one.now)
      return there && one.now !== at.was && one.now !== phase.id ? <Text color={WORKING}>The work has moved to {there.name}.</Text> : null
    }

    function tasksOf(one: IssueWork, phase: Phase) {
      const parts = [...new Set(phase.tasks.map(task => task.part).filter(Boolean))]
      const partState = (part: string): Phase['state'] => {
        const states = phase.tasks.filter(task => task.part === part && task.state !== 'out').map(task => task.state)
        return ORDER.find(state => ['doing', 'yours', 'held', 'again'].includes(state) && states.includes(state)) ?? (states.length > 0 && states.every(state => state === 'done') ? 'done' : 'planned')
      }
      const left = phase.total - phase.done
      return (
        <Box flexDirection="column" gap={1}>
          {notes}
          {back()}
          {moved(one, phase)}
          <Box flexDirection="column">
            <Box>
              <Text bold color={LOOK[phase.state].color}>{phase.name.toUpperCase()}</Text>
              <Text dimColor>{'  ' + phase.says}</Text>
            </Box>
            <Text dimColor>
              {phase.state === 'none' ? 'A bug that is fixed as it stands needs none.' : phase.state === 'skipped' ? 'A later phase is done, and this one left no record.'
                : [`${phase.done} of ${phase.total} done`, left > 0 && `${left} left`, phase.yours > 0 && `${phase.yours} need${phase.yours === 1 ? 's' : ''} you`].filter(Boolean).join(', ')}
            </Text>
            {parts.length > 1 && <Box gap={2}>{parts.map(part => mark(partState(part), part))}</Box>}
            {phase.note !== '' && <Text>{phase.note}</Text>}
          </Box>
          {ORDER.map(state => {
            const mine = phase.tasks.filter(task => task.state === state)
            return mine.length === 0 ? null : (
              <Box flexDirection="column">
                <Text bold color={LOOK[state].color} dimColor={LOOK[state].color === undefined}>{`${LOOK[state].words} (${mine.length})`}</Text>
                {mine.map(task => (
                  <Box flexDirection="column">
                    {row('t:' + task.id, () => update($, spot, old => ({ ...old, task: task.id })), [
                      mark(state, task.name),
                      task.size && <Text dimColor>{'  ' + task.size}</Text>,
                      task.who === 'you' && state !== 'done' && <Text color={WAITING}>{'  you'}</Text>,
                    ])}
                    {under(task)}
                  </Box>
                ))}
              </Box>
            )
          })}
          {phase.id !== one.now && row('here', () => void namePhase($, phase.id, one.number), <Text dimColor>The work is in this phase</Text>)}
        </Box>
      )
    }

    /** What stands under a task's line: where a build task is, who works and for how long, or the question that waits. */
    function under(task: Task) {
      if (task.parts) return <Box paddingLeft={2}>{stepsOf(task)}</Box>
      const words = task.state === 'doing' ? [task.who, since(task.since)].filter(Boolean).join(', ') : task.state === 'yours' ? short(task.question ?? '', 160)
        : task.state === 'held' || task.state === 'again' ? task.detail : ''
      return words ? <Box paddingLeft={2}><Text dimColor={task.state !== 'yours'}>{words}</Text></Box> : null
    }

    function stepsOf(task: Task) {
      const first = task.parts!.findIndex(([, isThere]) => !isThere)
      return <Box gap={2}>{task.parts!.map(([name, isThere], n) => mark(isThere ? 'done' : n === first && task.state === 'doing' ? 'doing' : 'planned', name))}</Box>
    }

    function pageOf(one: IssueWork, phase: Phase, task: Task) {
      const fact = (name: string, words: string | undefined | false | null) => words ? <Box><Text dimColor>{name.padEnd(12)}</Text><Text>{words}</Text></Box> : null
      const time = task.state === 'done' ? since(task.ended) : task.state === 'doing' || task.state === 'yours' ? since(task.since) : ''
      return (
        <Box flexDirection="column" gap={1}>
          {back()}
          {moved(one, phase)}
          <Box flexDirection="column">
            <Text bold>{task.name}</Text>
            <Box>
              {mark(task.state, LOOK[task.state].words)}
              {time !== '' && <Text dimColor>{time === 'just now' ? ', just now' : task.state === 'done' ? `, ${time} ago` : `, for ${time}`}</Text>}
            </Box>
          </Box>
          {task.parts && stepsOf(task)}
          {(task.asks ?? []).length > 0
            ? task.asks!.map(([question, answer]) => (
                <Box flexDirection="column">
                  <Text color={WAITING}>{question}</Text>
                  {answer !== '' && <Text>Proposed: {answer}</Text>}
                </Box>
              ))
            : task.question && <Text color={WAITING}>{task.question}</Text>}
          {(task.asks ?? []).length > 0 && <Text dimColor>Answer in the chat.</Text>}
          <Box flexDirection="column">
            {fact('Delivers', task.delivers)}
            {fact('Size', task.size)}
            {fact('Who', task.who)}
            {fact('Waits for', (task.waits ?? []).join(', '))}
            {fact('Command', task.command && '/' + task.command)}
            {fact('Done when', task.proof)}
            {fact('Note', task.detail)}
          </Box>
          {task.id === 'ship' && task.state !== 'done' && row('shipped', () => void shipped(one.number), <Text bold color={COMING}>It is shipped</Text>)}
        </Box>
      )
    }

    async function shipped(number: string) {
      await ask($, place!, SCRIPT, ['shipped', '--root', await $.session.root(), '--issue', number])
      isDue = true
      await look($)
    }
  })
}
