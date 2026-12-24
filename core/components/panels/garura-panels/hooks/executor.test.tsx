import { expect, mock, test } from 'claude-code/testing'

// X<n> are the scenarios of ../ice.md. What a state rests on is tested with the script, in scripts/test_read_tasks.py.
const AT = '/home/me/clinic'
const PANE = {
  plugin: 'garura-panels', component: 'Pane', requestId: 'garura-executor', surface: 'terminal',
  props: { title: '', isFocused: true, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 60 }, view: {} },
} as const

const task = (id: string, name: string, state: string, more = {}) => ({ id, name, phase: '', part: '', command: '', state, who: 'the product manager', ...more })
const phase = (id: string, state: string, tasks: any[] = [], more = {}) => ({
  id, name: id[0]!.toUpperCase() + id.slice(1), says: `about ${id}`, state, tasks, note: '',
  done: tasks.filter(one => one.state === 'done').length, total: tasks.length, yours: tasks.filter(one => one.state === 'yours').length, ...more,
})
const work = (number: string, more: any = {}) => ({
  number, id: '#' + number, title: 'Patients cancel visits online', kind: 'feature', now: 'spec', named_by: 'work', running: '', tasks_now: [], is_clear: true, problem: null,
  next: { command: `/design-ux #${number}`, why: 'the spec is approved and nothing is designed' },
  phases: [
    phase('product', 'done', [task('issue', 'Open the issue', 'done')]),
    phase('spec', 'yours', [
      task('needs', 'Write the needs', 'done'),
      task('yes', 'Your yes to the model', 'yours', { who: 'you', question: 'May a patient cancel on the day itself?', asks: [['May a patient cancel on the day itself?', 'No, until the evening before.']] }),
      task('features', 'Your yes to the features', 'later', { who: 'you' }),
    ]),
    phase('design', 'planned'), phase('code', 'planned'), phase('validate', 'planned'), phase('run', 'planned'),
  ], ...more,
})
type World = { said?: any; asked?: any; status?: string; agents?: any[]; turns?: number; isClosed?: boolean; isNewer?: boolean; draft?: string; name?: string }

const engine = (on: any, world: World) => {
  const seen = { opened: [] as string[], ran: [] as string[][], told: [] as string[], filled: [] as string[] }
  const clock = mock.clock(on)
  on('ui.open', (_: any, e: any) => (seen.opened.push(e.id), { value: { isPlaced: true } }))
  on('ui.focus', () => ({ value: {} }))
  on('ui.scroll', () => ({ value: {} }))
  on('ui.toast', () => ({ value: undefined }))
  on('ui.panes', () => ({ value: world.isClosed ? [] : [{ id: 'garura-executor', title: '', isPlaced: true }] }))
  on('env.get', (_: any, e: any) => ({ value: e.name === 'HOME' ? '/home/me' : undefined }))
  on('session.id', () => ({ value: 'me' }))
  on('session.root', () => ({ value: AT }))
  on('session.turns', () => ({ value: world.turns ?? 0 }))
  on('session.info', () => ({ value: { transcriptPath: '', state: { status: world.status ?? 'idle' } } }))
  on('session.start', (_: any, e: any) => ({ cwd: e.cwd }))
  on('session.append', (_: any, e: any, next: any) => (seen.told.push(e.message.content[0].text), next(e)))
  on('agent.list', () => ({ value: world.agents ?? [] }))
  on('command.register', () => ({ value: undefined }))
  on('command.run', () => ({ text: 'Claude read the command' }))
  on('tool.call', () => ({ result: {} }))
  on('fs.read', () => ({ value: '' }))
  on('fs.list', () => ({ value: [] }))
  on('prompt.read', () => ({ value: { text: world.draft ?? '', cursor: 0 } }))
  on('prompt.fill', (_: any, e: any) => (seen.filled.push(e.text), { isFilled: true }))
  on('process.run', (_: any, e: any) => {
    seen.ran.push([...e.argv])
    const what = e.argv[0]
    const stdout = what === 'git' ? AT + '/.git\n' : what === 'claude' ? JSON.stringify([{ sessionId: 'me', name: world.name ?? '' }])
      : what === 'find' ? (world.isNewer ? 'plan.md\n' : '') : e.argv[4] === 'ask' && world.asked ? JSON.stringify(world.asked) : JSON.stringify(world.said ?? { ok: true, issues: [work('14')], loose: [], notes: [] })
    return { value: { exitCode: 0, stderr: '', stdout } }
  })
  const asked = (verb: string) => seen.ran.filter(one => one[0] === 'python3' && one[4] === verb)
  return { seen, clock, asked }
}
const typed = ($: any, args = '') => $.command.run({ command: 'view-executor', args } as any)
const settle = async (clock: any) => {
  for (let at = 0; at < 10; at++) await clock.settle()
}
const opened = async ($: any, on: any, world: World, args = '') => {
  const it = engine(on, world)
  await typed($, args)
  await settle(it.clock)
  const ui = await $.ui.mount(PANE as any)
  const texts = async () => ((await ui.findAll({ type: 'Text' })) as any[]).map(one => one.text as string)
  const has = async (words: RegExp) => (await texts()).some(text => words.test(text))
  const all = async (...words: RegExp[]) => {
    const there = await texts()
    expect(words.filter(one => !there.some(text => one.test(text))).map(String)).toEqual([])
  }
  const press = async (key: string) => (await ui.press({ key }), await settle(it.clock))
  return { ...it, ui, texts, has, all, press }
}

test('X1 before it is typed nothing is read, opened or said', async ($, on) => {
  const { seen, clock } = engine(on, { turns: 4 })
  await $.session.start({ cwd: AT, surface: 'terminal', isInteractive: true } as any)
  await $.tool.call({ tool: 'Edit', input: {} } as any).catch(() => undefined)
  await clock.advance(180_000)
  expect([seen.opened, seen.ran, seen.told]).toEqual([[], [], []])
})

test('X27 a closed panel reads no more, and catches up when it is opened again', async ($, on) => {
  const world: World = {}
  const { seen, clock, asked } = engine(on, world)
  await typed($)
  await settle(clock)
  world.isClosed = true
  await clock.advance(4_100)
  const before = seen.ran.length
  await clock.advance(180_000)
  expect(seen.ran.length).toBe(before)
  world.isClosed = false
  const reads = asked('read').length
  await typed($)
  await settle(clock)
  expect(asked('read').length > reads).toBe(true)
})

test('X4 a newer file or a change in the session is read within two seconds, and nothing is read without one', async ($, on) => {
  const world: World = {}
  const it = await opened($, on, world)
  const reads = () => it.asked('read').length
  let before = reads()
  await it.clock.advance(20_000)
  expect(reads()).toBe(before)
  world.isNewer = true
  await it.clock.advance(2_100)
  await settle(it.clock)
  expect(reads()).toBe(before + 1)
  world.isNewer = false
  world.status = 'busy'
  world.agents = [{ id: 'a', type: 'tech-lead', status: 'running', description: '' }, { id: 'b', type: 'code-reviewer', status: 'completed', description: '' }]
  before = reads()
  await it.clock.advance(2_100)
  await settle(it.clock)
  expect(reads()).toBe(before + 1)
  const last = it.asked('read').at(-1)!.join(' ')
  expect([/--agents tech-lead --busy$/.test(last), /code-reviewer/.test(last)]).toEqual([true, false])
  await it.ui.unmount()
})

test('X17 the names inside the hidden eval are not even listed', async ($, on) => {
  const it = await opened($, on, {})
  await it.clock.advance(2_100)
  const find = it.seen.ran.find(one => one[0] === 'find')!.join(' ')
  // whatever stands under evidence/eval is cut off before anything is compared or printed
  expect(/ -path \*\/evidence\/eval -prune -o -type f .*-print -quit$/.test(find)).toBe(true)
  await it.ui.unmount()
})

test('X23 an issue the tracker does not have is said, with the setting', async ($, on) => {
  const problem = '#14 was not found in GitHub, where this project\'s setting says its issues are.'
  const it = await opened($, on, { asked: { ok: true, issues: [{ number: '14', problem }] } })
  expect((await it.texts()).includes(problem)).toBe(true)
  await it.ui.unmount()
})

test('X3 with no issue it says so and how to give one, and shows the work of the session', async ($, on) => {
  const it = await opened($, on, { said: { ok: true, issues: [], loose: [task('hand/1', 'Try the idea', 'doing')], notes: [] } })
  await it.all(/^No issue yet$/, /Give its number: \/view-executor #14$/, /^▶ Try the idea$/)
  await it.ui.unmount()
})

test('the summary says where the issue is, what waits for the person and what comes next', async ($, on) => {
  const it = await opened($, on, {})
  await it.all(/^Patients cancel visits online \(#14\)$/, /^✓ Product/, /^■ Spec/, /^1 of 3 done, 1 needs you$/, /^Needs you$/, /^May a patient cancel on the day itself\?$/, /^\/design-ux #14$/)
  await it.ui.unmount()
})

test('each state has the colour it has in the other panel', async ($, on) => {
  const states = [['doing', '#C4B5FD'], ['yours', '#FACC15'], ['held', '#FF8A65'], ['later', '#BAE6FD'], ['planned', '#BAE6FD'], ['again', '#FACC15'], ['done', 'success']] as const
  const tasks = states.map(([state], n) => task('t' + n, 'Task ' + state, state))
  const it = await opened($, on, { said: { ok: true, issues: [work('14', { phases: ['product', 'spec', 'design', 'code', 'validate', 'run'].map(id => phase(id, 'planned', id === 'spec' ? tasks : [])) })], loose: [], notes: [] } })
  await it.press('p:spec')
  for (const [state, colour] of states)
    expect([state, ((await it.ui.find({ type: 'Text', text: new RegExp(`. Task ${state}$`) })) as any)?.props?.color]).toEqual([state, colour])
  await it.ui.unmount()
})

// Left, Backspace and Esc run what the line "‹ Back" runs. A test cannot press them in a pane; a real session did.
test('X24 Enter opens a phase and then a task, and back goes one level each time', async ($, on) => {
  const it = await opened($, on, {})
  await it.press('p:spec')
  await it.all(/^SPEC$/, /^1 of 3 done, 2 left, 1 needs you$/, /^Blocked by you \(1\)$/, /^□ Your yes to the features$/, /^Done \(1\)$/)
  await it.press('t:yes')
  await it.all(/^Your yes to the model$/, /^Proposed: No, until the evening before\.$/, /^Answer in the chat\.$/)
  await it.press('back')
  await it.all(/^SPEC$/)
  await it.press('back')
  await it.all(/^✓ Product/)
  expect(await it.has(/Back$/)).toBe(false)
  await it.ui.unmount()
})

test('X25 the panel stays where the person is when the work moves on, and says so', async ($, on) => {
  const world: World = {}
  const it = await opened($, on, world)
  await it.press('p:spec')
  expect(await it.has(/has moved/)).toBe(false)
  world.said = { ok: true, issues: [work('14', { now: 'design' })], loose: [], notes: [] }
  world.isNewer = true
  await it.clock.advance(2_100)
  await settle(it.clock)
  await it.all(/^SPEC$/, /^The work has moved to Design\.$/)
  await it.ui.unmount()
})

test('X26 the next command goes in an empty prompt, unsent, and leaves one that holds text alone', async ($, on) => {
  const world: World = {}
  const it = await opened($, on, world)
  await it.press('next')
  expect(it.seen.filled).toEqual(['/design-ux #14'])
  world.draft = 'I was typing'
  await it.press('next')
  expect(it.seen.filled.length).toBe(1)
  await it.ui.unmount()
})

test('X22 several issues are listed with their phase and count, and Enter opens one', async ($, on) => {
  const it = await opened($, on, { said: { ok: true, issues: [work('17', { title: 'A default clinic' }), work('19', { title: 'Send a reminder', now: 'design' })], loose: [], notes: [] } })
  await it.all(/^2 issues in this session$/, /^■ A default clinic \(#17\)$/, /^Spec, 1 of 3 done, 1 needs you$/, /^· Send a reminder \(#19\)$/, /^Design$/)
  await it.press('i:19')
  await it.all(/^Send a reminder \(#19\)$/, /^✓ Product/)
  await it.press('back')
  await it.all(/^2 issues in this session$/)
  await it.ui.unmount()
})

test('X21 a phase typed after the command, or its line inside a phase, is kept as the word of the person', async ($, on) => {
  const it = await opened($, on, {}, '#14 design')
  const said = () => it.asked('phase').at(-1)!.join(' ')
  expect(/--name design --by person --issue 14$/.test(said())).toBe(true)
  await it.press('p:code')
  await it.press('here')
  expect(/--name code --by person --issue 14$/.test(said())).toBe(true)
  const wrong = await typed($, 'testing')
  expect(/^"testing" is no phase\. The phases are Product, Spec/.test(wrong.text)).toBe(true)
  await it.ui.unmount()
})

test('X28 a session has one of the two panels, never both', async ($, on) => {
  const { seen } = engine(on, {})
  await typed($)
  const other = await $.command.run({ command: 'view-orchestrator', args: '' } as any)
  expect(/^This session does a piece of work/.test(other.text ?? '')).toBe(true)
  expect(seen.opened).toEqual(['garura-executor'])
})

test('X28 nor the other way round', async ($, on) => {
  const { seen } = engine(on, {})
  await $.command.run({ command: 'view-orchestrator', args: '' } as any)
  const other = await typed($)
  expect(/^This session runs the project/.test(other.text ?? '')).toBe(true)
  expect(seen.opened).toEqual(['garura-orchestrator'])
})

test('X29 Claude is told once to name the phase, when no command does the work', async ($, on) => {
  const by_hand = work('14', { is_clear: false, named_by: 'kind' })
  const world: World = { turns: 3, said: { ok: true, issues: [by_hand], loose: [], notes: [] } }
  const it = await opened($, on, world)
  expect(it.seen.told.length).toBe(1)
  expect(/open for #14, and no Garura command is doing this work.*phase --issue 14 --name <the phase>/.test(it.seen.told[0]!)).toBe(true)
  world.isNewer = true
  await it.clock.advance(6_100)
  await settle(it.clock)
  expect(it.seen.told.length).toBe(1)
  await it.ui.unmount()
})

test('X29 and never while a command does the work, or before anything was done', async ($, on) => {
  const world: World = { turns: 3, said: { ok: true, issues: [work('14', { is_clear: false, running: '/specify-product' })], loose: [], notes: [] } }
  const it = await opened($, on, world)
  world.isNewer = true
  world.turns = 0
  world.said = { ok: true, issues: [work('14', { is_clear: false, named_by: 'kind' })], loose: [], notes: [] }
  await it.clock.advance(2_100)
  await settle(it.clock)
  expect(it.seen.told).toEqual([])
  await it.ui.unmount()
})

test('a script that gives no answer is said, and what was read stays', async ($, on) => {
  const world: World = {}
  const it = await opened($, on, world)
  world.said = { ok: false, plain: 'The manifest cannot be read.' }
  world.isNewer = true
  await it.clock.advance(2_100)
  await settle(it.clock)
  await it.all(/^The manifest cannot be read\.$/, /^✓ Product/)
  await it.ui.unmount()
})
