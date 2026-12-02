export type ConnectionState = 'none' | 'pending' | 'accepted'
export type ConnectionAction = 'spark' | 'accept' | 'decline' | 'cancel' | 'remove'
export type ConnectionRow = { state: ConnectionState; requesterId: string | null; revision: number }
export type ConnectionView = 'none' | 'incoming' | 'outgoing' | 'connected'

export class ConnectionConflict extends Error {}

export function canonicalPair(actor: string, peer: string): [string,string] {
  if (!actor || !peer || actor === peer) throw new ConnectionConflict('Choose a different account.')
  return actor < peer ? [actor,peer] : [peer,actor]
}

export function viewConnection(row: ConnectionRow, actor: string): ConnectionView {
  if (row.state === 'accepted') return 'connected'
  if (row.state === 'none') return 'none'
  return row.requesterId === actor ? 'outgoing' : 'incoming'
}

export function isConnectionAction(value: unknown): value is ConnectionAction {
  return typeof value === 'string' && ['spark','accept','decline','cancel','remove'].includes(value)
}

/** A request never auto-accepts from a reverse spark. Every transition requires
 * the exact revision shown to the actor: an old accept cannot revive a canceled
 * request, or act on a newer request from the same person. */
export function transitionConnection(row: ConnectionRow, actor: string, action: ConnectionAction, revision: number): ConnectionRow {
  if (!Number.isSafeInteger(revision) || revision < 0 || row.revision !== revision)
    throw new ConnectionConflict('Connection changed. Refresh and try again.')
  const view = viewConnection(row,actor)
  const next = action === 'spark' && view === 'none' ? {state:'pending' as const,requesterId:actor}
    : action === 'accept' && view === 'incoming' ? {state:'accepted' as const,requesterId:row.requesterId}
    : (action === 'decline' && view === 'incoming') || (action === 'cancel' && view === 'outgoing') || (action === 'remove' && view === 'connected')
      ? {state:'none' as const,requesterId:null} : null
  if (!next) throw new ConnectionConflict('That action is not available for this connection.')
  return {...next,revision:row.revision+1}
}

/** Only current activity is used. The tree discloses no private content, precise
 * timestamps, conversation names, or peer identities. Counts remain owner-only. */
export function growthStage(messages: number, stories: number, friends: number) {
  return Math.min(5, Math.floor(Math.log2(1 + Math.min(100,messages) + Math.min(10,stories)*3 + Math.min(20,friends)*2)))
}
