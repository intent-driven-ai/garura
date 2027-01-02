/** Whether the product model holds the intent, the capability and the feature a piece of work is about. */
export type Parts = { intent: boolean; capability: boolean; feature: boolean }

/** How a piece of work stands: its colour and its mark follow from this. */
export type Stands = 'waiting' | 'working' | 'stopped' | 'held' | 'queued' | 'listed'

/** One piece of work. `children` is the work that waits for it. */
export type Piece = {
  key: string
  name: string
  stands: Stands
  detail: string
  session?: string
  /** The first issue of the session it shares: what that session says is drawn there, once. */
  sameAs?: string
  /** The phase the work is in and its count, as the executor panel of its session found them last. */
  phase?: string
  /** The reviewers at work on it now, each with how long: "code reviewer, 4 min". */
  reviews?: string[]
  /** The work whose code it is built on, and why it waits: "Needs #7 on main: it is built on its code". */
  needs?: string
  intent?: string
  otherIntents?: string[]
  capability?: string
  parts?: Parts
  missing?: string[]
  says?: string[]
  children: Piece[]
}

/** Work that is done together: under the capability it changes, or because the person named it a group in their own words. */
export type Group = { intent: string; isNamed: boolean; capability: string; why: string; pieces: Piece[] }

export type Report = { number: number | string; title: string; stops: boolean }

export type Board = {
  now: Piece[]
  idle: string[]
  groups: Group[]
  unjudged: Piece[]
  later: Piece[]
  done: string[]
  reported: Report[]
  drift: string[]
  /** What stands under Drift in place of the issues, such as a start date that is no day. */
  driftSays: string
  notes: string[]
  hasModel: boolean
  /** Next stands in the order the project's own page asks for, and not in Garura's. */
  isOwnOrder: boolean
}

/** How a task stands, as scripts/read_tasks.py says it. */
export type TaskState = 'doing' | 'yours' | 'later' | 'held' | 'planned' | 'done' | 'again' | 'out'

export type Task = {
  id: string
  name: string
  phase: string
  part: string
  command: string
  state: TaskState
  who: string
  since?: number
  ended?: number
  detail?: string
  question?: string
  /** Each question of the page that waits, with the answer it proposes. */
  asks?: [string, string][]
  waits?: string[]
  delivers?: string
  size?: string
  kind?: string
  proof?: string
  /** Of a build task: its tests, its code and its commit, and whether each is there. */
  parts?: [string, boolean][]
}

export type Phase = {
  id: string
  name: string
  says: string
  state: TaskState | 'none' | 'skipped'
  tasks: Task[]
  done: number
  total: number
  yours: number
  note: string
}

export type IssueWork = {
  /** Where the script keeps its notes of this issue, when its code is in a repository of its own. */
  notes_at?: string
  number: string
  id: string
  title: string
  kind: 'feature' | 'bug'
  now: string
  named_by: 'work' | 'kind' | 'person' | 'claude'
  phases: Phase[]
  running: string
  tasks_now: string[]
  next: { command: string; why: string } | null
  is_clear: boolean
  problem?: string | null
}

export type Sheet = { isReady: boolean; isBusy: boolean; issues: IssueWork[]; loose: Task[]; notes: string[] }

/** Where the person stands in the panel: an issue, a phase of it, a task of that. `was` is the phase the work was in when they
 *  opened this one, so that the panel can say that it moved on. */
export type Spot = { issue: string; phase: string; task: string; was: string }

export type Role = 'none' | 'orchestrator' | 'executor'

declare module 'claude-code' {
  interface PluginState {
    'garura-panels': { board: Shaped<Board>; open: Shaped<string>; role: Shaped<Role>
      sheet: Shaped<Sheet>; spot: Shaped<Spot>; given: Shaped<string[]>; told: Shaped<string[]>
    }
  }
}
