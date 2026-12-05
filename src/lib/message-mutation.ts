import type { PrismaClient, Prisma } from '../../prisma/generated-client'
import { reactionId } from './icon-ids.ts'
import { dropsEmojiStyle } from './message-emoji-style.ts'
import { matchIdsFromPayloads, abandonMatchesForCarriers } from './game-carrier-lifecycle.ts'

export class MessageMutationError extends Error {
  constructor(public readonly status: number, message: string) { super(message) }
}

type Action = { kind: 'edit'; content: string } | { kind: 'delete' } |
  { kind: 'react'; emoji: string; present?: boolean } | { kind: 'view' } | { kind: 'pin'; present?: boolean }
const fields = { id: true, conversationId: true, senderId: true, deletedAt: true,
  expiresAt: true, parentId: true, viewOnce: true, viewedAt: true, pinnedAt: true } as const

/** Membership, parent lifetime, mutation and returned snapshot have one verdict.
 * Identity/session verification remains the caller's existing transport contract.
 * Never retry a toggle automatically: a lost response is not a new user action.
 */
export async function mutateMessage<T>(db: PrismaClient, id: string, owner: string, action: Action,
  read: (tx: Prisma.TransactionClient, id: string) => Promise<T>, clock: () => Date = () => new Date(),
): Promise<{ message: T; conversationId: string; changed: boolean }> {
  try {
    return await db.$transaction(async tx => {
      const message = await tx.message.findUnique({ where: { id }, select: fields })
      if (!message) throw new MessageMutationError(404, 'Message not found.')
      const participant = await tx.conversationParticipant.findUnique({
        where: { userId_conversationId: { userId: owner, conversationId: message.conversationId } }, select: { id: true },
      })
      if (!participant) throw new MessageMutationError(403, 'You are not a participant of this conversation.')
      if ((action.kind === 'edit' || action.kind === 'delete') && message.senderId !== owner) {
        throw new MessageMutationError(403, 'Only the sender can change this message.')
      }
      // Authenticate the actor before the repeat-delete acknowledgement, too.
      const removingPin = action.kind === 'pin' && action.present === false
      if (message.deletedAt && !removingPin) {
        if (action.kind !== 'delete') throw new MessageMutationError(410, 'This message was deleted.')
        return { message: await read(tx, id), conversationId: message.conversationId, changed: false }
      }
      const parent = message.parentId ? await tx.message.findUnique({ where: { id: message.parentId }, select: fields }) : null
      const now = clock()
      if (!removingPin && ((message.expiresAt && message.expiresAt <= now) ||
          (message.parentId && (!parent || parent.conversationId !== message.conversationId || parent.parentId !== null ||
            parent.deletedAt !== null || (parent.expiresAt !== null && parent.expiresAt <= now))))) {
        throw new MessageMutationError(410, 'This message or its thread is no longer available.')
      }
      let changed = true
      switch (action.kind) {
        case 'pin': {
          const present = action.present ?? !message.pinnedAt
          if (present && message.viewOnce) throw new MessageMutationError(400, 'View-once messages cannot be pinned.')
          changed = present !== Boolean(message.pinnedAt)
          if (changed) await tx.message.update({ where: { id }, data: present
            ? { pinnedAt: now, pinnedBy: owner } : { pinnedAt: null, pinnedBy: null }, select: { id: true } })
          break
        }
        case 'edit': {
          const previous = await tx.message.findUniqueOrThrow({ where: { id }, select: { editedAt: true, payload: true } })
          await tx.message.update({ where: { id }, data: { content: action.content,
            ...(dropsEmojiStyle(previous.payload, action.content) ? { payload: null } : {}),
            editedAt: new Date(Math.max(now.getTime(), (previous.editedAt?.getTime() ?? -1) + 1)) }, select: { id: true } })
          break
        }
        case 'delete':
          await tx.message.update({ where: { id }, data: { deletedAt: now, pinnedAt: null, pinnedBy: null }, select: { id: true } })
          // Section 10 item 9: copied task-title revocation. A card born from
          // this message keeps its title (auditability) but is stamped the
          // moment its source becomes unavailable, and the board revision
          // advances so every retained viewer re-reads the derivation state.
          try {
            const revoked = await tx.kanbanCard.updateMany({
              where: { sourceMessageId: id, sourceRevokedAt: null },
              data: { sourceRevokedAt: now },
            })
            if (revoked.count > 0) {
              await tx.$executeRaw`INSERT INTO RoomListRevision (conversationId, kind, rev) VALUES (${message.conversationId}, 'kanban', 1)
                ON CONFLICT (conversationId, kind) DO UPDATE SET rev = rev + 1`
            }
          } catch (error) {
            // Legacy contract fixtures build only the tables they exercise;
            // production schemas always carry the section-10 tables.
            if ((error as { code?: string })?.code !== 'P2021') throw error
          }
          // Section 11 item 10: a deleted MATCH carrier abandons its
          // still-active match. Tournaments are season containers and keep
          // running by policy. The carrier read is a guarded side query so
          // legacy fixtures without the kind/payload columns keep working.
          try {
            const carrier = await tx.message.findUnique({ where: { id }, select: { kind: true, payload: true } })
            if (carrier?.kind === 'game') {
              await abandonMatchesForCarriers(tx, matchIdsFromPayloads([carrier.payload]))
            }
          } catch (error) {
            // P2021 (table) / P2022 (column): legacy fixtures predate the
            // section-11 columns; production schemas always carry them.
            if (!['P2021', 'P2022'].includes((error as { code?: string })?.code ?? '')) throw error
          }
          break
        case 'react': {
          const rows = await tx.reaction.findMany({ where: { messageId: id, userId: owner }, select: { id: true, emoji: true } })
          const matching = rows.filter(row => reactionId(row.emoji) === action.emoji)
          const canonical = matching.find(row => row.emoji === action.emoji)
          // Same semantics as the displayed group, including legacy aliases.
          // Adding converges to one canonical row; removal clears this actor's
          // complete logical group without touching other actors/reaction types.
          const present = action.present ?? matching.length === 0
          const obsolete = matching.filter(row => !present || row.id !== canonical?.id)
          changed = obsolete.length > 0 || (present && !canonical)
          if (obsolete.length) await tx.reaction.deleteMany({ where: { id: { in: obsolete.map(row => row.id) } } })
          if (present && !canonical) await tx.reaction.create({ data: { messageId: id, userId: owner, emoji: action.emoji } })
          break
        }
        case 'view': {
          if (!message.viewOnce) throw new MessageMutationError(400, 'This message is not view-once.')
          if (message.senderId === owner) throw new MessageMutationError(400, 'The sender always sees their own photo.')
          // Conditional write preserves the FIRST consumer, even across devices.
          const result = await tx.message.updateMany({ where: { id, viewedAt: null }, data: { viewedAt: now, viewedBy: owner } })
          changed = result.count === 1
          break
        }
      }
      return { message: await read(tx, id), conversationId: message.conversationId, changed }
    }, { isolationLevel: 'Serializable' })
  } catch (error) {
    const code = (error as { code?: string })?.code
    if (['P1008', 'P2028', 'P2034', 'P2002'].includes(code ?? '')) {
      throw new MessageMutationError(409, 'The message changed or is busy. Refresh before trying again.')
    }
    throw error
  }
}
