import { expect, mock, test } from 'claude-code/testing'

// S<n> are the scenarios of commands/view-orchestrator/reference/ice.md.
const AT = '/home/me/clinic'
const PANE = {
  plugin: 'garura-panels', component: 'Pane', requestId: 'garura-orchestrator', surface: 'terminal',
  props: { title: '', isFocused: true, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 60 }, view: {} },
} as const
const MODEL = `intents:
- id: bi-1
  title: Patients book without calling
- id: bi-2
  title: The front desk is never surprised
- id: bi-3
  title: A clinic knows its week
capabilities:
- id: cap-booking
  title: Book a visit
  intents:
  - bi-1
  - bi-3
- id: cap-old
  stage: dropped
  intents:
  - bi-1
features:
- id: fn-cancel
  capability: cap-booking
  intents:
  - bi-1
- id: fn-remind
  capability: cap-booking
  intents:
  - bi-1
  - bi-2
`
type World = {
  sessions?: any[]; asks?: Record<string, any>; list?: any; minute?: any; models?: Record<string, string>; tracker?: 'slow' | 'none'; isClosed?: boolean; way?: string; work?: Record<string, any>; roles?: Record<string, string>
}
const session = (n: string | number, state: string, more = {}) => ({ id: `j${n}`, pid: 1, sessionId: `s${n}`, cwd: AT, name: typeof n === 'number' ? `#${n}` : n, state, ...more })
const issue = (number: number, title: string, more = {}) => ({ number, title, hurts: null, serves: [], says: [], ...more })
const minute = (more = {}) => ({ ok: true, open: [], done: [], drift: [], notes: [], ...more })

const engine = (on: any, world: World) => {
  const seen = { ran: [] as string[], opened: [] as string[], wrote: 0, skill: 0 }
  const clock = mock.clock(on)
  on('ui.open', (_: any, e: any) => (seen.opened.push(e.id), { value: { isPlaced: true } }))
  on('ui.focus', () => ({ value: {} }))
  on('ui.panes', () => ({ value: world.isClosed ? [] : [{ id: 'garura-orchestrator', title: '', isPlaced: true }] }))
  on('env.get', (_: any, e: any) => ({ value: e.name === 'HOME' ? '/home/me' : undefined }))
  on('session.id', () => ({ value: 'me' }))
  on('session.root', () => ({ value: AT + '/.claude/worktrees/x' }))
  on('session.start', (_: any, e: any) => ({ cwd: e.cwd }))
  on('command.run', () => (seen.skill++, { text: 'Claude read the command' }))
  on('fs.write', () => (seen.wrote++, { value: undefined }))
  on('fs.list', (_: any, e: any) => ({ value: (String(e.path).endsWith('/.claude/projects') ? ['-home-me-clinic', '-home-me-clinic--claude-worktrees-7', '-home-me-clinic-two'] : Object.keys(world.models ?? {})).map(name => ({ name, kind: 'directory' })) }))
  on('fs.stat', () => ({ value: { mtimeMs: 1 } }))
  on('fs.read', (_: any, e: any) => {
    if (e.path === AT + '/.claude/skills/view-orchestrator/reference/way-of-working.md') return { value: world.way ?? '' }
    const agent = e.path.match(/projects\/-home-me-clinic(?:--claude-worktrees-7\/s#7 #9: book a visit|\/s8|\/sAlso #7)\/subagents\/agent-([^/]+)\.meta\.json$/)?.[1]
    if (agent) return { value: world.roles?.[agent] ? JSON.stringify({ agentType: world.roles[agent] }) : '' }
    const work = e.path.match(/issues\/([^/]+)\/checkpoint\/executor\.json$/)?.[1]
    if (work) return { value: world.work?.[work] ? JSON.stringify(world.work[work]) : '' }
    const product = e.path.match(/product\/product\/([^/]+)\/_index/)?.[1]
    const job = e.path.match(/jobs\/([^/]+)\/state/)?.[1]
    return { value: product ? world.models?.[product] ?? '' : job ? JSON.stringify(world.asks?.[job] ?? {}) : e.path.includes('work-tracker') && world.list ? JSON.stringify(world.list) : '' }
  })
  on('process.run', async (_: any, e: any) => {
    const what = e.argv[0] === 'python3' ? 'tracker' : e.argv[0]
    seen.ran.push(what)
    if (what === 'tracker' && world.tracker === 'slow') await new Promise(() => undefined)
    return { value: { exitCode: 0, stderr: '', stdout: what === 'git' ? AT + '/.git\n' : what === 'claude' ? JSON.stringify(world.sessions ?? []) : world.tracker === 'none' ? '' : JSON.stringify(world.minute ?? minute()) } }
  })
  return { seen, clock }
}
const opened = async ($: any, on: any, world: World) => {
  const it = engine(on, world)
  await $.command.run({ command: 'view-orchestrator', args: '' })
  for (let at = 0; at < 8; at++) await it.clock.settle()
  const ui = await $.ui.mount(PANE as any)
  const texts = async () => ((await ui.findAll({ type: 'Text' })) as any[]).map(one => one.text as string)
  const colour = async (words: RegExp) => ((await ui.find({ type: 'Text', text: words })) as any)?.props?.color
  const has = async (words: RegExp) => (await texts()).some(text => words.test(text))
  /** The three letters after a piece of work, green when the model holds the part. */
  const letters = async (words: RegExp) => {
    const all = (await ui.findAll({ type: 'Text' })) as any[]
    const from = all.findIndex(one => words.test(one.text))
    return all.slice(from).filter(one => /^ +[ICF]$/.test(one.text)).slice(0, 3).map(one => one.text.trim() + (one.props?.color === 'success' ? '+' : '-')).join('')
  }
  return { ...it, ui, texts, colour, has, letters }
}

test('S1 in a project where it was never opened, Now, Reported and Done fill themselves', async ($, on) => {
  const it = await opened($, on, {
    sessions: [session(22, 'working')], asks: { j22: { detail: 'running its tests' } },
    minute: minute({ open: [issue(22, 'Reminder sent twice'), issue(26, 'Reminders have stopped', { hurts: 'stops' }), issue(24, 'The day list prints twice')], done: [{ number: 14, title: 'Visits can be cancelled' }] }),
  })
  for (const words of [/^Now \(1\)$/, /● #22 Reminder sent twice$/, /^running its tests$/, /^Next, in order \(0\)$/, /^Reported lately \(2\)$/, /^• The day list prints twice \(#24\)$/, /^✓ Visits can be cancelled \(#14\)$/, /^Later \(0\)$/])
    expect([String(words), await it.has(words)]).toEqual([String(words), true])
  expect(await it.colour(/Reminders have stopped/)).toBe('error')
  expect(await it.colour(/The day list prints twice/)).toBeUndefined()
  expect(it.seen.skill).toBe(1)
  expect(it.seen.wrote).toBe(0)
  await it.ui.unmount()
})

test('S1 the sessions show without waiting for the tracker', async ($, on) => {
  const it = await opened($, on, { sessions: [session(22, 'working')], tracker: 'slow' })
  expect(await it.has(/● #22/)).toBe(true)
  await it.ui.unmount()
})

test('S2 before the command is typed nothing opens and nothing is read, and a closed panel reads no more', async ($, on) => {
  const world: World = {}
  const { seen, clock } = engine(on, world)
  await $.session.start({ cwd: AT, surface: 'terminal', isInteractive: true } as any)
  await clock.advance(180_000)
  expect([seen.opened.length, seen.ran.length]).toEqual([0, 0])
  await $.command.run({ command: 'view-orchestrator', args: '' } as any)
  await clock.advance(6_100)
  expect(seen.ran.filter(one => one === 'claude').length).toBe(4)
  await clock.advance(60_000)
  expect(seen.ran.filter(one => one === 'tracker').length).toBe(2)
  world.isClosed = true
  const before = seen.ran.length
  await clock.advance(180_000)
  expect(seen.ran.length).toBe(before)
})

test('S2 another project and this session itself are never listed', async ($, on) => {
  const it = await opened($, on, { sessions: [session('Other shop', 'working', { cwd: '/home/me/shop' }), session('Alike', 'working', { cwd: AT + '-two' }), session('Mine', 'working', { sessionId: 'me' }), session('In a worktree', 'working', { cwd: AT + '/.claude/worktrees/7' })] })
  expect([await it.has(/Other shop/), await it.has(/Alike/), await it.has(/Mine/), await it.has(/● In a worktree/)]).toEqual([false, false, false, true])
  await it.ui.unmount()
})

test('S11 issues of one intent stand side by side under it, and what waits on the person comes first', async ($, on) => {
  const it = await opened($, on, {
    models: { clinic: MODEL }, sessions: [session(1, 'working'), session(2, 'working'), session(3, 'blocked'), session(4, 'working')], asks: { j3: { needs: 'May a patient cancel on the same day?' } },
    minute: minute({ open: [issue(1, 'Print', { serves: ['bi-2'] }), issue(2, 'Remind', { serves: ['fn-cancel'] }), issue(3, 'Cancel', { serves: ['fn-cancel'] }), issue(4, 'Tidy')] }),
  })
  const texts = await it.texts()
  const at = (words: RegExp) => texts.findIndex(text => words.test(text))
  const order = [/^Patients book without calling$/, /● #3 Cancel$/, /^May a patient cancel/, /● #2 Remind$/, /^The front desk is never surprised$/, /● #1 Print$/, /^No business intent$/, /● #4 Tidy$/].map(at)
  expect(order.every(one => one >= 0)).toBe(true)
  expect([...order].sort((a, b) => a - b)).toEqual(order)
  expect(await it.has(/1 waiting on you/)).toBe(true)
  expect([await it.colour(/^Patients book/), await it.colour(/^● #3/), await it.colour(/^● #2/)]).toEqual(['#22D3EE', '#FACC15', '#C4B5FD'])
  await it.ui.unmount()
})

test('S12 work built on other work says which and why: violet while it builds, coral once it only waits, sky blue without a session', async ($, on) => {
  const world: World = {
    sessions: [session(1, 'working'), session(2, 'working'), session(5, 'blocked')], asks: { j2: { detail: 'running its tests' }, j5: { needs: 'Which colour?' } },
    list: { next: ['Send a reminder (#3)'], under: { 2: 1, 3: 2, 5: 1 }, why: { 2: 'it is built on its code', 5: 'it is built on its code' }, names: { 2: 'Cancel a visit' } },
  }
  const it = await opened($, on, world)
  expect([await it.colour(/^● #2 Cancel a visit$/), await it.colour(/^○ #3 Send a reminder$/), await it.colour(/^● #5$/)]).toEqual(['#C4B5FD', '#BAE6FD', '#FACC15'])
  expect([await it.has(/^Needs #1 on main: it is built on its code$/), await it.has(/^Needs #2 on main$/), await it.has(/^Which colour\?$/)]).toEqual([true, true, true])
  world.sessions = [session(1, 'working'), session(2, 'done')]
  await it.clock.advance(2_100)
  expect(await it.colour(/^■ #2 Cancel a visit$/)).toBe('#FF8A65')
  expect(await it.has(/^Next, in order \(0\)$/)).toBe(true)
  world.sessions = [session(2, 'working')]
  await it.clock.advance(2_100)
  expect(await it.colour(/^● #2 Cancel a visit$/)).toBe('#C4B5FD')
  await it.ui.unmount()
})

test('an issue a session works on stands once, in Now, however many sessions have it', async ($, on) => {
  const it = await opened($, on, {
    sessions: [session(7, 'working'), session('Another look at #7', 'blocked')], asks: { 'jAnother look at #7': { needs: 'Is it right?' } },
    list: { next: ['One (#7)', 'Two (#8)'], later: ['Three (#9)'], under: { 9: 7 }, rank: { 7: { hurts: 'stops', blast: 'small', after: [] }, 9: { hurts: 'wastes', blast: 'large', after: ['7', '8'] } },
      groups: [{ intent: '', capability: '', issues: ['7', '8'], hurts: 'stops', blast: 'small', after: [] }] },
  })
  const texts = await it.texts()
  expect(texts.filter(text => /#7/.test(text) && /●/.test(text))).toHaveLength(1)
  expect(await it.colour(/^● #7/)).toBe('#FACC15')
  expect(texts.filter(text => /○ #9 Three/.test(text))).toHaveLength(1)
  expect([await it.has(/^Now \(1\)$/), await it.has(/^Next, in order \(1\)$/), await it.has(/^Later \(0\)$/), await it.has(/^Needs #7 on main$/)]).toEqual([true, true, true, true])
  await it.ui.unmount()
})

test('S17 a session with a group of issues shows each of them', async ($, on) => {
  const it = await opened($, on, { sessions: [session('#7 #9 Book a visit', 'working')], minute: minute({ open: [issue(7, 'A default clinic'), issue(9, 'Show the address')] }) })
  expect([await it.has(/^● #7 A default clinic$/), await it.has(/^● #9 Show the address$/), await it.has(/^Reported lately \(0\)$/)]).toEqual([true, true, true])
  await it.ui.unmount()
})

test('S11 two issues in one session ask one question, and it counts once', async ($, on) => {
  const it = await opened($, on, { sessions: [session('#7 #9 Book a visit', 'blocked', { id: 'ab12' })], asks: { ab12: { needs: 'Which clinic is the default?' } } })
  expect([await it.has(/^  1 waiting on you$/), await it.has(/^Which clinic is the default\?$/), await it.has(/^in one session with #7$/)]).toEqual([true, true, true])
  await it.ui.unmount()
})

test('S12 work whose session stopped before it landed is not offered again, and is not called done', async ($, on) => {
  const it = await opened($, on, {
    list: { next: ['A default clinic (#7)'], groups: [{ issues: ['7'], hurts: 'stops', blast: 'small', after: [] }] },
    minute: minute({ open: [issue(7, 'A default clinic'), issue(9, 'Show the address')] }),
    sessions: [session('#7: a default clinic', 'done'), session('#9: show the address', 'done', { pid: undefined }), session('#12: an older one', 'done', { pid: undefined })],
  })
  expect([await it.has(/^● #7 a default clinic$/), await it.has(/^● #9 show the address$/), (await it.texts()).filter(one => /its session stopped, and it has not landed/.test(one)).length]).toEqual([true, true, 2])
  expect([await it.has(/^Next, in order \(0\)$/), await it.has(/^Done lately \(0\)$/)]).toEqual([true, true])
  await it.ui.unmount()
})

test('S27 a running review shows under its work, with who reviews and for how long, and goes when it ended', async ($, on) => {
  const at = Date.now() - 4 * 60_000 - 5_000
  const world: World = {
    sessions: [session('#7 #9: book a visit', 'working'), session(8, 'working', { pid: undefined })],
    roles: { a1: 'code-reviewer', a2: 'code-builder', a3: 'security-auditor', a4: 'code-reviewer' },
    asks: {
      'j#7 #9: book a visit': { detail: 'waiting for its reviewers', fan: [
        { id: 'a1', kind: 'agent', label: 'Look at it', startedAt: at }, { id: 'a2', kind: 'agent', startedAt: at },
        { id: 'a3', kind: 'agent', startedAt: at, doneAt: at + 1 }, { id: 'b1', kind: 'shell', startedAt: at }] },
      j8: { fan: [{ id: 'a4', kind: 'agent', startedAt: at }] },
    },
  }
  const it = await opened($, on, world)
  const reviews = async () => (await it.texts()).filter(text => text.startsWith('Review: '))
  expect(await reviews()).toEqual(['Review: code reviewer, 4 min'])
  await it.ui.press({ key: 'w:7' })
  expect(await reviews()).toEqual(['Review: code reviewer, 4 min'])
  await it.ui.press({ key: 'back' })
  world.asks!['j#7 #9: book a visit']!.fan[0].doneAt = at + 2
  await it.clock.advance(2_100)
  expect(await reviews()).toEqual([])
  await it.ui.unmount()
})

test('S27 two sessions on one issue show the reviews of both, each before the next piece of work', async ($, on) => {
  const at = Date.now() - 2 * 60_000 - 5_000
  const it = await opened($, on, {
    sessions: [session('#7 #9: book a visit', 'working'), session('Also #7', 'working')], roles: { a1: 'code-reviewer', a2: 'coverage-reviewer' },
    asks: { 'j#7 #9: book a visit': { fan: [{ id: 'a1', kind: 'agent', startedAt: at }] }, 'jAlso #7': { fan: [{ id: 'a2', kind: 'agent', startedAt: at }] } },
  })
  const texts = (await it.texts()).filter(text => /^● #|^Review: /.test(text))
  expect(texts.map(text => text.replace(/^● (#\d+).*/, '$1'))).toEqual(['#7', 'Review: code reviewer, 2 min', 'Review: coverage reviewer, 2 min', '#9'])
  await it.ui.unmount()
})

test('S12 work in Next that is built on other work nobody has started says so', async ($, on) => {
  const it = await opened($, on, { list: {
    next: ['One (#7)', 'Two (#8)', 'Not judged (#5)'], later: ['Four (#4)'], under: { 8: 7, 5: 7, 4: 7 }, why: { 8: 'it is built on its code' }, groups: [{ intent: '', capability: '', issues: ['7', '8'], hurts: 'stops', blast: 'small', after: [] }] } })
  expect((await it.texts()).filter(text => text.startsWith('Needs '))).toEqual(['Needs #7 on main: it is built on its code', 'Needs #7 on main', 'Needs #7 on main'])
  await it.ui.unmount()
})

test('S6 when the list changes the tracker is asked at once, and not again until it changes', async ($, on) => {
  const world: World = { list: { next: ['A default clinic (#7)'] }, minute: minute({ open: [issue(7, 'A default clinic')] }) }
  const it = await opened($, on, world)
  const asked = () => it.seen.ran.filter((what: string) => what === 'tracker').length
  const before = asked()
  await it.clock.advance(10_000)
  expect(asked()).toBe(before)
  world.list = { next: [] }
  world.minute = minute({ done: [{ number: 7, title: 'A default clinic' }] })
  await it.clock.advance(4_000)
  for (let i = 0; i < 8; i++) await it.clock.settle()
  expect([asked(), await it.has(/A default clinic \(#7\)$/), await it.has(/^Done lately \(1\)$/)]).toEqual([before + 1, true, true])
  await it.ui.unmount()
})

test('S23 the panel says whose order Next stands in', async ($, on) => {
  const list = { next: ['Work (#4)'], groups: [{ issues: ['4'], hurts: 'stops', blast: 'small', after: [] }], order: 'project' }
  const it = await opened($, on, { list })
  expect([await it.has(/this project's own order$/), await it.has(/Garura's own order$/)]).toEqual([true, false])
  await it.ui.unmount()
})

test('S24 a tracker that gives keys shows them as they are', async ($, on) => {
  const it = await opened($, on, {
    sessions: [session('PAY-123 PAY-7: book a visit', 'working')], list: { next: ['Remind (PAY-9)'], groups: [{ issues: ['PAY-9'], hurts: 'stops', blast: 'small', after: ['PAY-7'] }] },
    minute: minute({ key: 'PAY', open: [{ ...issue(0, 'Cancel a visit'), number: 'PAY-8' }], done: [{ number: 'PAY-6', title: 'Paid' }] }),
  })
  for (const words of [/^● PAY-123/, /^● PAY-7/, /^• Cancel a visit \(PAY-8\)$/, /^✓ Paid \(PAY-6\)$/, /after PAY-7/, /PAY-9 Remind$/])
    expect([String(words), await it.has(words)]).toEqual([String(words), true])
  await it.ui.unmount()
})

test('S28 the repository a session works in stands beside its issue, and both of them when an issue has two', async ($, on) => {
  const it = await opened($, on, {
    sessions: [session('#17 web-app: reset link', 'working'), session('#17 api: reset link', 'working'), session('#18 api: the other thing', 'working')],
    list: { names: { 18: 'Keep me signed in' } }, minute: minute({ code: ['api', 'web-app'] }),
  })
  for (const words of [/^● #17 web-app, api: reset link$/, /^● #18 api: Keep me signed in$/]) expect([String(words), await it.has(words)]).toEqual([String(words), true])
  await it.ui.unmount()
})

test('S13 an opened piece of work says the phase its own session found', async ($, on) => {
  const it = await opened($, on, { sessions: [session('#7 #9: book a visit', 'working')], work: { 9: { summary: { phase: 'Code', done: 4, total: 11, yours: 0 } } } })
  await it.ui.press({ key: 'w:9' })
  expect(await it.has(/^Code, 4 of 11 done$/)).toBe(true)
  await it.ui.press({ key: 'back' })
  await it.ui.press({ key: 'w:7' })
  expect(await it.has(/ done$/)).toBe(false)
  await it.ui.unmount()
})

test('S25 a group the person named stands whole under their words, in Next and in Now, and its letters are red until the model holds it', async ($, on) => {
  const title = 'support orchestrated ways of working across multiple repositories'
  const issues = ['6', '7', '8', '9', '10', '11']
  const it = await opened($, on, {
    models: { clinic: MODEL }, sessions: [session('#6 #7: home and code apart', 'working')],
    list: { next: issues.map(n => `Work ${n} (#${n})`), home: Object.fromEntries(issues.map(n => [n, [title, '']])), whole: [title], groups: [{ intent: title, capability: '', issues, hurts: 'stops', blast: 'large', after: [] }] },
    minute: minute({ open: issues.map(n => issue(Number(n), 'Work ' + n)) }),
  })
  const texts = await it.texts()
  expect(texts.filter(one => one.includes(title)).length).toBe(2)
  for (const words of [/^Now \(2\)$/, /^Next, in order \(1\)$/, /^└ stops · large · can start now$/, /#11 Work 11$/])
    expect([String(words), await it.has(words)]).toEqual([String(words), true])
  expect([await it.has(/No capability named/), await it.has(/No business intent/)]).toEqual([false, false])
  expect(await it.letters(/#8 Work 8$/)).toBe('I-C-F-')
  await it.ui.unmount()
})

test('S12 a session that waits for work nobody has started is held up, and not merely stopped', async ($, on) => {
  const it = await opened($, on, { list: { under: { 9: 7 }, next: ['The first (#7)'] }, sessions: [session('#9: the second', 'done')] })
  expect([await it.has(/^■ #9 the second$/), await it.has(/^Needs #7 on main$/), await it.has(/has not landed/)]).toEqual([true, true, false])
  await it.ui.unmount()
})

test('S25 the words of the person and an intent of the model that says the same are one', async ($, on) => {
  const it = await opened($, on, {
    models: { clinic: MODEL }, sessions: [session('#6: the week', 'working'), session('#7: its page', 'working')],
    list: { next: ['A (#8)', 'B (#9)'], home: { 6: ['a clinic knows its  week', ''], 8: ['A CLINIC knows its week', ''], 9: ['bi-3', 'cap-booking'] }, whole: ['A CLINIC knows its week'], serves: { 7: 'bi-3' },
      groups: [{ intent: 'A CLINIC knows its week', capability: '', issues: ['8'], hurts: 'stops', blast: 'small', after: [] }, { intent: 'bi-3', capability: 'cap-booking', issues: ['9'], hurts: 'wastes', blast: 'small', after: [] }] },
    minute: minute(),
  })
  const texts = await it.texts()
  expect(texts.filter(one => /clinic knows its/i.test(one))).toEqual(['A clinic knows its week', '1. A clinic knows its week'])
  await it.ui.unmount()
})

test('an intent is bold cyan, its issue stands one step in, and what it says is grey', async ($, on) => {
  const it = await opened($, on, { models: { clinic: MODEL }, sessions: [session('#2: cancel', 'working')], asks: { 'j#2: cancel': { detail: 'running its tests' } }, minute: minute({ open: [issue(2, 'Cancel', { serves: ['fn-cancel'] })] }) })
  const all = (await it.ui.findAll({ type: 'Text' })) as any[]
  const of = (words: RegExp) => all.find(one => words.test(one.text)).props
  expect([of(/^Patients book/).bold, of(/^Patients book/).color, of(/^running its tests$/).dimColor, of(/^running its tests$/).color]).toEqual([true, '#22D3EE', true, undefined])
  const steps = ((await it.ui.findAll({ type: 'Box' })) as any[]).filter(one => /● #2 cancel/.test(one.text) && !/Patients book/.test(one.text)).map(one => one.props?.paddingLeft ?? 0)
  expect(steps[0]).toBe(2)
  await it.ui.unmount()
})

test('S25 the words count as the intent once the model holds one by that title, and an issue names one the same way', async ($, on) => {
  const it = await opened($, on, {
    models: { clinic: MODEL }, sessions: [session('#6: home and code apart', 'working'), session('#7: alone', 'working')],
    list: { home: { 6: ['a clinic knows its  week', ''] }, whole: ['a clinic knows its  week'], serves: { 7: ['intent: Visits across clinics'] } }, minute: minute(),
  })
  expect([await it.letters(/^● #6/), await it.letters(/^● #7/)]).toEqual(['I+C-F-', 'I-C-F-'])
  expect(await it.has(/^Visits across clinics$/)).toBe(true)
  await it.ui.unmount()
})

test('S3 the list of a folder with almost the same name is not shown, and that is said', async ($, on) => {
  const it = await opened($, on, { list: { project: '/home/me/cli_nic', next: ['Not ours (#7)'] } })
  expect([await it.has(/Not ours/), await it.has(/is of another project, \/home\/me\/cli_nic/)]).toEqual([false, true])
  await it.ui.unmount()
})

test('S4 an issue in Next is grey, as in the panel the person had: its colour comes when its work starts', async ($, on) => {
  const it = await opened($, on, { list: { next: ['Work (#4)'], groups: [{ issues: ['4'], hurts: 'stops', blast: 'small', after: [] }] } })
  const line = (await it.ui.find({ type: 'Text', text: /^#4 Work$/ })) as any
  expect([line.props.color, line.props.dimColor]).toEqual([undefined, true])
  await it.ui.unmount()
})

test('S24 a record or a standard in the name of a session is no issue', async ($, on) => {
  const it = await opened($, on, { sessions: [session('ADR-081: the panels', 'working'), session('UTF-8 in names (#7)', 'working')], minute: minute({ key: null }) })
  expect([await it.has(/^● ADR-081: the panels$/), await it.has(/^● #7 UTF-8 in names$/)]).toEqual([true, true])
  await it.ui.unmount()
})

test('S12 work under an idle session is drawn, and a session that is idle because it waits for other work says so', async ($, on) => {
  // the tracker says nothing yet, so only the list knows that these belong together
  const it = await opened($, on, {
    tracker: 'slow', list: { under: { 9: 7, 11: 9 }, next: ['Third (#11)'] },
    sessions: [session('#7: the first', 'done'), session('#9: the second', 'done')],
  })
  const texts = await it.texts()
  expect(texts.filter(one => /^[●■○] #/.test(one))).toEqual(['● #7 the first', '■ #9 the second', '○ #11 Third'])
  expect([texts.includes('Needs #7 on main'), texts.some(one => /Open but idle/.test(one))]).toEqual([true, false])
  expect(await it.colour(/^■ #9/)).toBe('#FF8A65')
  await it.ui.unmount()
})

test('the parts stand in the order of the panel the person had', async ($, on) => {
  const it = await opened($, on, {
    list: { next: ['Work (#4)'], names: { 9: 'Panels' } },
    minute: minute({ open: [issue(4, 'Work'), issue(9, 'Two panels')], done: [{ number: 9, title: 'Two panels' }], drift: [{ number: 3, title: 'Old' }] }),
  })
  const texts = await it.texts()
  const at = ['Now', 'Next', 'Drift', 'Done lately', 'Reported lately', 'Later'].map(name => texts.findIndex(text => new RegExp(`^${name}\\b.*\\(\\d+\\)$`).test(text)))
  expect([at.every(one => one >= 0), [...at].sort((a, b) => a - b)]).toEqual([true, at])
  expect(texts.includes('✓ Panels (#9)')).toBe(true)
  await it.ui.unmount()
})

test('two that wait for each other stay where they are', async ($, on) => {
  const it = await opened($, on, { sessions: [session(1, 'working'), session(2, 'working')], list: { under: { 1: 2, 2: 1 } } })
  expect([await it.has(/^● #1$/), await it.has(/^● #2$/)]).toEqual([true, true])
  await it.ui.unmount()
})

test('S10 I, C and F are green for what the model holds and red for what it does not', async ($, on) => {
  const it = await opened($, on, {
    models: { clinic: MODEL, shop: '- id: bi-1\n  title: Buy from a phone\n- id: fn-pay\n  intents:\n  - bi-1\n' }, sessions: [1, 2, 3, 4, 5, 6].map(n => session(n, 'working')),
    minute: minute({ open: [issue(1, 'A', { serves: ['fn-cancel', 'fn-remind'] }), issue(2, 'B', { serves: ['cap-booking'] }), issue(3, 'C', { serves: ['fn-cancel', 'fn-gone'] }), issue(4, 'D'), issue(5, 'E', { serves: ['shop:fn-pay'] }), issue(6, 'F', { serves: ['cap-old'] })] }),
  })
  const all = await Promise.all([1, 2, 3, 4, 5, 6].map(n => it.letters(new RegExp(`● #${n} `))))
  expect(all).toEqual(['I+C+F+', 'I+C+F-', 'I+C+F-', 'I-C-F-', 'I+C-F+', 'I-C-F-'])
  expect(await it.has(/^Buy from a phone$/)).toBe(true)
  await it.ui.unmount()
})

test('a project without a product model shows no letters and no gap', async ($, on) => {
  const it = await opened($, on, { sessions: [session(1, 'working')] })
  expect([await it.has(/^ +[ICF]$/), await it.has(/No business intent/)]).toEqual([false, false])
  await it.ui.unmount()
})

test('S4 Next is numbered by intent, in fading cyan, with why each group stands where it stands', async ($, on) => {
  const it = await opened($, on, {
    models: { clinic: MODEL },
    list: {
      next: ['a (#7)', 'b (#8)', 'c (#9)', 'New (#5)'], names: { 7: 'One', 8: 'Two', 9: 'Three' }, serves: { 7: 'fn-cancel' },
      groups: [{ intent: 'bi-1', capability: 'cap-booking', issues: ['7', '8'], hurts: 'stops', blast: 'small', after: ['15'] }, { intent: 'bi-2', capability: 'cap-x', issues: ['9'], hurts: 'annoys', blast: 'large', after: [] }],
    },
  })
  const texts = await it.texts()
  const at = (words: RegExp) => texts.findIndex(text => words.test(text))
  const order = [/^Next, in order \(3\)$/, /^1\. Patients book without calling$/, /^└ Book a visit +stops · small · after #15$/, /^#7 One$/, /^#8 Two$/, /^2\. The front desk/, /^└ cap-x +annoys · large · can start now$/, /^#9 Three$/, /^Not judged yet$/, /^#5 New$/].map(at)
  expect(order.every(one => one >= 0)).toBe(true)
  expect([...order].sort((a, b) => a - b)).toEqual(order)
  expect([await it.colour(/^1\. /), await it.colour(/^2\. /), await it.has(/Garura's own order/)]).toEqual(['#22D3EE', '#35C4DB', true])
  await it.ui.unmount()
})

test('S7 the drift, the latest seven reports and what is left for later', async ($, on) => {
  const it = await opened($, on, {
    list: { later: ['Some day (#30)', 'An idea'] }, sessions: [session('Ended #14', 'done', { pid: undefined }), session('Ended alone', 'done', { pid: undefined }), session('Waits for a word', 'done')],
    minute: minute({ open: [30, 29, 28, 27, 26, 25, 24, 23, 22].map(n => issue(n, 'Issue ' + n)), done: [{ number: 14, title: 'Cancel' }], drift: [{ number: 14, title: 'Cancel' }, { number: 13, title: null }], notes: ['#9 was not found in GitHub.'] }),
  })
  for (const [words, isThere] of [[/^Drift: finished, not learned from yet, needs \/learn-work \(2\)$/, true], [/^≠ Cancel \(#14\)$/, true], [/^≠ Its title was not read \(#13\)$/, true], [/^Reported lately \(7\)$/, true], [/Issue 23/, true], [/Issue 22/, false], [/^• Issue 30/, false],
    [/^Later \(2\)$/, true], [/^Done lately \(1\)$/, true], [/Ended alone/, false], [/^✓ Ended #14$/, false], [/^• Waits for a word$/, true], [/^#9 was not found/, true]] as [RegExp, boolean][])
    expect([String(words), await it.has(words)]).toEqual([String(words), isThere])
  await it.ui.unmount()
})

test('S13 Enter opens a piece of work whole, and back returns', async ($, on) => {
  const long = 'May a patient cancel on the same day? ' + 'The front desk says yes. '.repeat(12) + 'Is that right?'
  const it = await opened($, on, {
    models: { clinic: MODEL }, sessions: [session(3, 'blocked')], asks: { j3: { needs: long } }, list: { next: ['Remind (#4)'], under: { 4: 3 } },
    minute: minute({ open: [issue(3, 'Cancel', { serves: ['fn-remind', 'fn-gone'], says: ['fn-cancel'] })] }),
  })
  expect(await it.has(/Is that right\?$/)).toBe(false)
  await it.ui.press({ key: 'w:3' })
  for (const words of [/Is that right\?$/, /in the session "#3"/, /^Serves: Patients book without calling$/, /^Serves too: The front desk/, /^In the model: the intent, the capability$/, /^Not in the model: the feature \(fn-gone\)$/, /names something else: fn-cancel$/, /○ #4 Remind$/])
    expect([String(words), await it.has(words)]).toEqual([String(words), true])
  expect(await it.has(/A clinic knows its week/)).toBe(false)
  await it.ui.press({ key: 'back' })
  expect(await it.has(/^Now \(1\)$/)).toBe(true)
  await it.ui.unmount()
})

test('S14 what was read stays when the tracker cannot be reached, with the reason', async ($, on) => {
  const world: World = { minute: minute({ open: [issue(24, 'The day list')] }) }
  const it = await opened($, on, world)
  world.minute = { ok: false, open: [], done: [], drift: [{ number: 5, title: 'Remind once' }], notes: ['The tracker could not be read: no network'] }
  await it.clock.advance(60_100)
  expect([await it.has(/The day list/), await it.has(/could not be read: no network/), await it.has(/^≠ Remind once \(#5\)$/)]).toEqual([true, true, true])
  await it.ui.unmount()
})

test('S7 what is wrong with the start date stands under Drift in place of the issues', async ($, on) => {
  const it = await opened($, on, { minute: minute({ open: [issue(24, 'The day list')], drift_says: 'The start date for Drift is soon, and it can be a day.' }) })
  expect([await it.has(/^Drift: finished/), await it.has(/^The start date for Drift is soon/), await it.has(/The day list/)]).toEqual([true, true, true])
  await it.ui.unmount()
})

test('it says so when the sessions or the list cannot be read', async ($, on) => {
  const it = await opened($, on, { sessions: 'no list' as any, tracker: 'none' })
  expect([await it.has(/Could not list the sessions/), await it.has(/Garura's list could not be read/)]).toEqual([true, true])
  await it.ui.unmount()
})

test('S15 after a shortened conversation the session is told again how the work is run, and only then', async ($, on) => {
  const world: World = { way: 'You build nothing.' }
  const { clock } = engine(on, world)
  const told: string[] = []
  on('session.append', (_: any, e: any, next: any) => (told.push(e.message.content[0].text), next(e)))
  const messages = [{ role: 'user', text: 'x', toolUses: [] }]
  on('session.compact', () => ({ messages }) as any)
  await $.session.compact({ trigger: 'manual', messages } as any)
  expect(told).toEqual([])
  await $.command.run({ command: 'view-orchestrator', args: '' } as any)
  await clock.settle()
  await $.session.compact({ trigger: 'manual', messages, agentId: 'a1' } as any)
  expect(told).toEqual([])
  await $.session.compact({ trigger: 'manual', messages } as any)
  expect(told.length).toBe(1)
  world.isClosed = true
  await $.session.compact({ trigger: 'manual', messages } as any)
  expect(told.length).toBe(1)
  world.isClosed = false
  await $.command.run({ command: 'view-orchestrator', args: '' } as any)
  await $.session.compact({ trigger: 'manual', messages } as any)
  expect(told.length).toBe(2)
  expect(/You build nothing\./.test(told[0]!) && /work-tracker\/-home-me-clinic\.md/.test(told[0]!)).toBe(true)
})

test('a panel on screen after its code was loaded again fills itself, without opening again', async ($, on) => {
  const { seen, clock } = engine(on, { sessions: [session(22, 'working')] })
  const ui = await $.ui.mount(PANE as any)
  await clock.advance(10)
  for (let at = 0; at < 8; at++) await clock.settle()
  expect((await ui.find({ type: 'Text', text: /● #22/ }))?.text).toBeDefined()
  expect(seen.opened.length).toBe(0)
  await ui.unmount()
})
