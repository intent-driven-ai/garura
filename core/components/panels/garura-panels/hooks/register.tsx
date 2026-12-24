import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Role } from '../types'
import { drawOrchestrator, showOrchestrator } from './orchestrator'

/** A session has one of the two panels, never both. It keeps that part until it ends, its panel open or closed. */
const role = atom({ plugin: 'garura-panels', key: 'role' } as const, 'none' as Role, { shape: 'role-1' })

export const register: Register = on => {
  // /view-orchestrator is an ordinary command of Garura: the panel opens, and Claude reads the command as it would.
  on('command.run', { command: 'view-orchestrator' }, async ($, e, next) => {
    if ((await read($, role)) === 'executor')
      return { text: 'This session does a piece of work. Type /view-orchestrator in another session.' }
    await update($, role, () => 'orchestrator' as Role)
    await showOrchestrator($)
    return next(e)
  }).catch(($, e, next) => next(e))

  drawOrchestrator(on)
}
