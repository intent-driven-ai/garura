/** Whether the product model holds the intent, the capability and the feature a piece of work is about. */
export type Parts = { intent: boolean; capability: boolean; feature: boolean }

/** How a piece of work stands: its colour and its mark follow from this. */
export type Stands = 'waiting' | 'working' | 'finishing' | 'stopped' | 'held' | 'queued' | 'listed'

/** One piece of work. `children` is the work that waits for it. */
export type Piece = {
  key: string
  name: string
  stands: Stands
  detail: string
  session?: string
  /** The first issue of the session it shares: what that session says is drawn there, once. */
  sameAs?: string
  intent?: string
  otherIntents?: string[]
  capability?: string
  parts?: Parts
  missing?: string[]
  says?: string[]
  children: Piece[]
}

/** Work that is done together, under the capability it changes. */
export type Group = { intent: string; capability: string; why: string; pieces: Piece[] }

export type Report = { number: number; title: string; stops: boolean }

export type Board = {
  now: Piece[]
  idle: string[]
  groups: Group[]
  unjudged: Piece[]
  later: Piece[]
  done: string[]
  reported: Report[]
  drift: string[]
  notes: string[]
  hasModel: boolean
}

export type Role = 'none' | 'orchestrator' | 'executor'

declare module 'claude-code' {
  interface PluginState {
    'garura-panels': { board: Shaped<Board>; open: Shaped<string>; role: Shaped<Role> }
  }
}
