// Pulse Chat - shared server-side helpers (used by REST routes)
// Prisma row → DTO serializers matching src/lib/types.ts,
// input normalization, safe JSON parsing, socket relay.
// Server-only - never import from client components.
import path from 'node:path'
import { randomInt } from 'node:crypto'
import { normalizedReactionGroups } from '@/lib/reaction-contract'
import { redactDeletedMessage, quoteSnippet } from '@/lib/message-disclosure'
import type { Prisma } from '../../prisma/generated-client'
import { db } from '@/lib/db'
import { unreadSnapshot, inboxMessagesWhere, visibleInboxPreview } from '@/lib/message-visibility'
import { privacyPreferenceEnabled,privateAccountEnabled } from './privacy-preferences.ts'
import type {
  AppUser,
  AutomationSummary,
  ChatMessage,
  ConversationDetail,
  ConversationSummary,
  MessageAuthor,
  MessageReactionGroup,
} from '@/lib/types'

// Validation constants 
export const USER_NAME_MAX = 32
export const USERNAME_MIN = 3
export const USERNAME_MAX = 20
export const ABOUT_MAX = 140
export const MESSAGE_MAX = 2000
export const GROUP_NAME_MAX = 48
export const MESSAGES_DEFAULT_LIMIT = 200
export const MESSAGES_MAX_LIMIT = 500

/**
 * Validate + normalize a @handle: 3–20 chars, lowercase letters, digits,
 * underscores. Returns null when the candidate is unusable.
 */
export function normalizeUsername(value: unknown): string | null {
  const raw = strField(value).toLowerCase()
  if (raw.length < USERNAME_MIN || raw.length > USERNAME_MAX) return null
  if (!/^[a-z0-9_]+$/.test(raw)) return null
  return raw
}

/** UTC-day key ("2026-02-03") for daily gating (check-in streaks). */
export function dayKey(d: Date): string {
  return d.toISOString().slice(0, 10)
}

/**
 * R31-a - a chat streak is LIVE while its lastDay is today or yesterday
 * (UTC). Anything older is a dead streak: serializers report `myStreak: null`
 * so the UI never shows a flame for a broken chain.
 */
export function isLiveStreakDay(lastDay: string): boolean {
  if (lastDay === dayKey(new Date())) return true
  return lastDay === dayKey(new Date(Date.now() - 86_400_000))
}

/**
 * R33-b - streak-at-risk: a chain whose lastDay is YESTERDAY (UTC) is still
 * live today, but it dies at tonight's UTC midnight unless the viewer sends
 * a message today. Only chains of 2+ days are worth nudging about.
 * Returns the wire shape for the additive `deadStreak` field (null = safe).
 */
export function atRiskStreak(lastDay: string, count: number): { count: number; lastDay: string } | null {
  if (count < 2) return null
  return lastDay === dayKey(new Date(Date.now() - 86_400_000)) ? { count, lastDay } : null
}

/**
 * R37 - honest end-state: a chain of 2+ days whose lastDay is OLDER than
 * yesterday (UTC) - the day passed without a message, so the streak died.
 * Mirrors atRiskStreak exactly: same UTC day-bucketing (dayKey), same 2+ day
 * threshold, derived from the SAME streak row (no extra query). Anything
 * still live (today/yesterday) is NOT lost - myStreak/deadStreak cover it.
 * Returns the wire shape for the additive `lostStreak` field (null = none).
 */
export function lostStreak(
  lastDay: string,
  count: number,
  best: number,
): { count: number; best: number; lastDay: string } | null {
  if (count < 2) return null
  if (isLiveStreakDay(lastDay)) return null
  return { count, best, lastDay }
}

/** Suggest the nearest free variant of a taken handle (append 2..99). */
export async function suggestUsername(base: string): Promise<string> {
  for (let n = 2; n < 100; n += 1) {
    const candidate = `${base}${n}`
    const clash = await db.user.findUnique({ where: { username: candidate }, select: { id: true } })
    if (!clash) return candidate
  }
  return `${base}${Date.now().toString(36)}`
}

/** Reaction ids allowed on the wire (registry lives in '@/lib/icon-ids'). */
export { REACTION_IDS as REACTION_EMOJIS } from '@/lib/icon-ids'

export const AVATAR_COLORS = [
  'emerald',
  'rose',
  'amber',
  'violet',
  'teal',
  'orange',
  'pink',
  'cyan',
] as const

// Input helpers 

/** Trimmed string field or '' when absent / wrong type. */
export function strField(value: unknown): string {
  return typeof value === 'string' ? value.trim() : ''
}

/**
 * Robust JSON body parser - returns {} on any failure.
 * Callers validate individual fields and return 400 on bad input.
 */
export async function safeJson(req: Request): Promise<Record<string, unknown>> {
  try {
    const parsed: unknown = await req.json()
    if (parsed !== null && typeof parsed === 'object' && !Array.isArray(parsed)) {
      return parsed as Record<string, unknown>
    }
    return {}
  } catch {
    return {}
  }
}

/** Whitelisted avatar color; falls back to 'emerald'. */
export function normalizeColor(value: unknown): string {
  const candidate = strField(value)
  return (AVATAR_COLORS as readonly string[]).includes(candidate) ? candidate : 'emerald'
}

/** Parse an ISO date string; null when invalid. */
export function parseIsoDate(value: unknown): Date | null {
  if (typeof value !== 'string') return null
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? null : date
}

// Serializers 

interface UserRow {
  id: string
  name: string
  username?: string | null
  about: string
  color: string
  avatar: string | null
  coverImage?: string | null
  statusEmoji: string | null
  statusText: string | null
  createdAt: Date
  lastSeenAt: Date
  /** R46 - JSON prefs column (see prefs-defaults); drives privacy enforcement. */
  preferences?: string | null
}

function mapAuthor(user: UserRow): MessageAuthor {
  return { id: user.id, name: user.name, username: user.username ?? null, color: user.color, avatar: user.avatar ?? null }
}

function publicAvailability(raw: string | null | undefined): 'available'|'away'|'dnd'|null {
  if (raw === null) return 'available'
  if (typeof raw !== 'string') return null
  try {
    const mode = JSON.parse(raw)?.presenceMode
    return mode === undefined ? 'available' : mode === 'available'||mode === 'away'||mode === 'dnd' ? mode : null
  } catch { return null }
}
export function mapUser(user: UserRow): AppUser {
  const full=mapFullUser(user)
  if(!privateAccountEnabled(user.preferences))return full
  return {...full,about:'',coverImage:null,statusEmoji:null,statusText:null,lastSeenAt:null,availability:null}
}
export function mapFullUser(user: UserRow): AppUser {
  // R46 - privacy enforcement: a user with lastSeenVisible=false has their
  // last-seen stamp scrubbed at the SERIALIZATION layer (the payload never
  // leaves the server). Own profile is scrubbed too - the owner chose to hide.
  const hideStamp = !privacyPreferenceEnabled(user.preferences, 'lastSeenVisible')
  return {
    id: user.id,
    name: user.name,
    username: user.username ?? null,
    about: user.about,
    color: user.color,
    avatar: user.avatar ?? null,
    coverImage: user.coverImage ?? null,
    statusEmoji: user.statusEmoji ?? null,
    statusText: user.statusText ?? null,
    createdAt: user.createdAt.toISOString(),
    lastSeenAt: hideStamp ? null : user.lastSeenAt.toISOString(),
    availability: hideStamp ? null : publicAvailability(user.preferences),
  }
}

interface ReactionRow {
  emoji: string
  userId: string
}

export function groupReactions(reactions: ReactionRow[]): MessageReactionGroup[] {
  return normalizedReactionGroups(reactions)
}

/** Deep include reused by every message fetch (history, last-message, single). */
export const MESSAGE_FULL_INCLUDE = {
  readObservations: { where: { source: { in: ['visible', 'all'] } }, select: {
    source: true,
    participant: { select: { id: true, userId: true, conversationId: true, user: { select: { preferences: true } } } },
  } },
  sender: true,
  reactions: { select: { emoji: true, userId: true } },
  replyTo: { select: {
    id: true, content: true, deletedAt: true, expiresAt: true, viewOnce: true,
    anon: true, anonAlias: true, viaAutomation: true, payload: true,
    conversationId: true, parentId: true,
    parent: { select: { conversationId: true, parentId: true, deletedAt: true, expiresAt: true } },
    sender: { select: { name: true } },
  } },
  poll: {
    include: {
      options: {
        orderBy: { position: 'asc' as const },
        include: { votes: { select: { userId: true, optionId: true } } },
      },
    },
  },
  translations: { select: { lang: true, text: true } },
  linkPreview: true,
} satisfies Prisma.MessageInclude

export type MessageRowWithRelations = Prisma.MessageGetPayload<{ include: typeof MESSAGE_FULL_INCLUDE }>

export function mapMessage(message: MessageRowWithRelations, viewerId?: string): ChatMessage {
  const parent = message.replyTo
  const replyTo = parent ? quoteSnippet(parent, message.conversationId) : null

  // Poll tally (viewer-aware my vote)
  let poll: ChatMessage['poll'] = null
  if (message.poll) {
    let totalVotes = 0
    let myOptionId: string | null = null
    const options = message.poll.options.map((option) => {
      totalVotes += option.votes.length
      if (viewerId && option.votes.some((v) => v.userId === viewerId)) myOptionId = option.id
      return {
        id: option.id,
        text: option.text,
        position: option.position,
        voteCount: option.votes.length,
        votedBy: option.votes.map((v) => v.userId),
      }
    })
    poll = {
      id: message.poll.id,
      question: message.poll.question,
      closed: message.poll.closedAt !== null,
      options,
      totalVotes,
      myOptionId,
    }
  }

  return redactDeletedMessage({
    readByMembershipIds: (message.readObservations ?? []).filter(r =>
      (r.source === 'visible' || r.source === 'all') && r.participant.conversationId === message.conversationId &&
      (r.participant.userId === viewerId || privacyPreferenceEnabled(r.participant.user.preferences, 'readReceipts'))
    ).map(r => r.participant.id),
    id: message.id,
    conversationId: message.conversationId,
    senderId: message.senderId,
    content: message.content,
    kind: message.kind ?? 'text',
    payload: message.payload ?? null,
    deletedAt: message.deletedAt ? message.deletedAt.toISOString() : null,
    createdAt: message.createdAt.toISOString(),
    sender: mapAuthor(message.sender),
    reactions: groupReactions(message.reactions),
    replyTo,
    imagePath: message.imagePath ?? null,
    audioPath: message.audioPath ?? null,
    durationMs: message.durationMs ?? null,
    // R40 additive - document attachments (guarded nulls, mirrors imagePath).
    filePath: message.filePath ?? null,
    fileName: message.fileName ?? null,
    fileSize: message.fileSize ?? null,
    // R43 additive - cached voice-note transcription (real ASR, guarded nulls).
    transcript: message.transcript ?? null,
    transcribedAt: message.transcribedAt ? message.transcribedAt.toISOString() : null,
    editedAt: message.editedAt ? message.editedAt.toISOString() : null,
    pinnedAt: message.pinnedAt ? message.pinnedAt.toISOString() : null,
    pinnedBy: message.pinnedBy ?? null,
    parentId: message.parentId ?? null,
    topicId: message.topicId ?? null,
    anon: message.anon ?? false,
    anonAlias: message.anonAlias ?? null,
    viewOnce: message.viewOnce,
    viewedAt: message.viewedAt ? message.viewedAt.toISOString() : null,
    viewedBy: message.viewedBy ?? null,
    expiresAt: message.expiresAt ? message.expiresAt.toISOString() : null,
    linkUrl: message.linkUrl ?? null,
    linkPreview:
      message.linkPreview !== null
        ? {
            url: message.linkPreview.url,
            title: message.linkPreview.title,
            description: message.linkPreview.description,
            imageUrl: message.linkPreview.imageUrl,
            siteName: message.linkPreview.siteName,
          }
        : null,
    poll,
    translations: message.translations.map((t) => ({ lang: t.lang, text: t.text })),
    // R39 additive - honest machine-sent marker on automation-authored bubbles.
    viaAutomation: message.viaAutomation ?? false,
  })
}

/** Group role of a participant row - normalizes unexpected values to "member". */
export function mapRole(role: string): 'admin' | 'member' {
  return role === 'admin' ? 'admin' : 'member'
}

/** R39 - Automation row (+creator) → AutomationSummary wire shape. */
export function mapAutomation(automation: {
  id: string
  conversationId: string
  trigger: string
  reply: string
  enabled: boolean
  hits: number
  lastFiredAt: Date | null
  createdAt: Date
  createdBy?: { id: string; name: string; color: string; avatar: string | null } | null
}): AutomationSummary {
  return {
    id: automation.id,
    conversationId: automation.conversationId,
    trigger: automation.trigger,
    reply: automation.reply,
    enabled: automation.enabled,
    hits: automation.hits,
    lastFiredAt: automation.lastFiredAt ? automation.lastFiredAt.toISOString() : null,
    createdAt: automation.createdAt.toISOString(),
    createdBy: automation.createdBy
      ? {
          id: automation.createdBy.id,
          name: automation.createdBy.name,
          color: automation.createdBy.color,
          avatar: automation.createdBy.avatar ?? null,
        }
      : null,
  }
}

/** Participant row (+user) → AppUser with read watermark + group role. */
export function mapMember(participant: { id?: string; lastReadAt: Date; user: UserRow; role: string }): AppUser & { lastReadAt: string; role: 'admin' | 'member'; readMembershipId?: string } {
  return { ...mapUser(participant.user), readMembershipId: participant.id, lastReadAt: participant.lastReadAt.toISOString(), role: mapRole(participant.role) }
}

const byName = (a: { name: string }, b: { name: string }) => a.name.localeCompare(b.name)

/** Sentinel watermark for members who hide read receipts (R46) - predates
 *  every real message, so viewers' ticks always render "delivered", never
 *  "read". The hidden member's OWN watermark (unread counts) is untouched. */
const EPOCH_ISO = '1970-01-01T00:00:00.000Z'

interface ParticipantRowForMap {
  readIntentState?: { revision: string } | null
  id?: string
  lastReadAt: Date
  role: string
  user: UserRow
}

/** Members for a viewer's payload (R46 - read-receipts privacy enforced):
 *  a member whose stored prefs disable read receipts reports an epoch
 *  watermark to everyone but themselves, so their reads stay private while
 *  their own unread math keeps working. */
export function membersForViewer(
  participants: ParticipantRowForMap[],
  viewerId?: string,
) {
  return participants
    .map((p) => {
      const m = mapMember(p)
      if (m.id === viewerId) return { ...m, readIntent: p.readIntentState && p.id ? `${p.readIntentState.revision}.${p.id}` : null }
      if (m.id !== viewerId && !privacyPreferenceEnabled(p.user.preferences, 'readReceipts')) {
        return { ...m, lastReadAt: EPOCH_ISO }
      }
      return m
    })
    .sort(byName)
}

/** Reusable deep include for "conversation + members + newest message". */
const INBOX_MESSAGE_INCLUDE = {
  ...MESSAGE_FULL_INCLUDE,
  parent: { select: { conversationId: true, parentId: true, deletedAt: true, expiresAt: true } },
} satisfies Prisma.MessageInclude

export const CONVERSATION_FULL_INCLUDE = {
  participants: { include: { user: true, readIntentState: true } },
  messages: {
    orderBy: [{ createdAt: 'desc' as const }, { id: 'desc' as const }],
    take: 1,
    include: INBOX_MESSAGE_INCLUDE,
  },
} satisfies Prisma.ConversationInclude

export type ConversationRowWithRelations = Prisma.ConversationGetPayload<{
  include: typeof CONVERSATION_FULL_INCLUDE
}>

type MemberWithWatermark = AppUser & { lastReadAt: string }

/**
 * Build a ConversationSummary for ONE viewer.
 * `conv` and every derived field must be read through the same transaction.
 * A fresh aggregate beside an older manual marker/membership is not a snapshot.
 */
export async function buildConversationSummary(
  conv: ConversationRowWithRelations,
  viewerId: string,
  client: Prisma.TransactionClient,
  at: Date = new Date(),
): Promise<ConversationSummary> {
  const myReadAt =
    conv.participants.find((p) => p.userId === viewerId)?.lastReadAt ?? new Date(0)
  const preview = visibleInboxPreview(conv.messages[0], conv.id, at)
  const [unread, streakRow, lastRow] = await Promise.all([
    unreadSnapshot(client, conv.id, viewerId, myReadAt, at),
    client.conversationStreak.findUnique({
      where: { conversationId_userId: { conversationId: conv.id, userId: viewerId } },
      select: { lastDay: true, count: true, best: true },
    }),
    // Root deletion/expiry can hide the newest reply without changing its own
    // expiresAt. Select the next visible row, not merely the next unexpired one.
    !preview && conv.messages.length > 0
      ? client.message.findFirst({ where: inboxMessagesWhere(conv.id, at),
          orderBy: [{ createdAt: 'desc' }, { id: 'desc' }], include: INBOX_MESSAGE_INCLUDE })
          .then(row => visibleInboxPreview(row, conv.id, new Date()))
      : Promise.resolve(preview),
  ])
  const mine = conv.participants.find((p) => p.userId === viewerId)
  return {
    id: conv.id,
    isGroup: conv.isGroup,
    name: conv.name,
    createdAt: conv.createdAt.toISOString(),
    updatedAt: conv.updatedAt.toISOString(),
    members: membersForViewer(conv.participants, viewerId),
    lastMessage: lastRow ? mapMessage(lastRow, viewerId) : null,
    ...unread,
    myStreak:
      streakRow && isLiveStreakDay(streakRow.lastDay) ? { count: streakRow.count } : null,
    // R33-b additive - derived from the SAME streak row (no extra query):
    // live-but-dies-tonight chains surface the 'ends tonight' nudge.
    deadStreak: streakRow ? atRiskStreak(streakRow.lastDay, streakRow.count) : null,
    // R37 additive - same row again: chains whose lastDay already passed are
    // honestly reported as lost (2+ day chains only, never beside live/at-risk).
    lostStreak: streakRow ? lostStreak(streakRow.lastDay, streakRow.count, streakRow.best) : null,
    photo: conv.photo ?? null,
    pinnedAt: mine?.pinnedAt ? mine.pinnedAt.toISOString() : null,
    mutedUntil: mine?.mutedUntil ? mine.mutedUntil.toISOString() : null,
    archivedAt: mine?.archivedAt ? mine.archivedAt.toISOString() : null,
    ttlSeconds: conv.ttlSeconds,
    broadcastMode: conv.broadcastMode,
    isSelf: conv.isSelf,
    // R44 additive - mark-as-unread: the viewer's row-badge flag (chats tab
    // shows the dot even when unreadCount is 0; cleared by the read route).
    myManualUnread: mine?.manualUnread ?? false,
    // R45 additive - server-synced draft (cross-device "Draft: …" preview;
    // local draft wins when present, server fills in from other devices).
    myDraft: mine?.draft ?? null,
  }
}

/**
 * Meta + members-with-watermark for a chat room header. Also carries the
 * viewer's LIVE chat streak for this conversation (null = none / broken).
 */
export async function buildConversationDetail(
  conv: ConversationRowWithRelations,
  viewerId?: string,
  client: Prisma.TransactionClient = db,
): Promise<ConversationDetail> {
  const streakRow = viewerId
    ? await client.conversationStreak.findUnique({
        where: { conversationId_userId: { conversationId: conv.id, userId: viewerId } },
        select: { lastDay: true, count: true, best: true },
      })
    : null
  // R47 - DM-only dead-end flag: a UserBlock in EITHER direction between the
  // viewer and the other participant. Drives the composer notice; the messages
  // POST gate stays the server-authoritative enforcement either way.
  let dmBlocked = false
  if (!conv.isGroup && !conv.isSelf && viewerId) {
    const otherId = conv.participants.find((p) => p.userId !== viewerId)?.userId
    if (otherId) {
      dmBlocked =
        (await client.userBlock.count({
          where: {
            OR: [
              { blockerId: viewerId, blockedId: otherId },
              { blockerId: otherId, blockedId: viewerId },
            ],
          },
        })) > 0
    }
  }
  const mine = viewerId ? conv.participants.find((p) => p.userId === viewerId) : undefined
  return {
    id: conv.id,
    isGroup: conv.isGroup,
    name: conv.name,
    createdAt: conv.createdAt.toISOString(),
    updatedAt: conv.updatedAt.toISOString(),
    // Section 8 items 1/3 additive: the room's metadata/membership revision.
    // (Omitted, never null, when a legacy read path has not selected it.)
    ...(conv.metadataRev === undefined ? {} : { metadataRev: conv.metadataRev }),
    members: membersForViewer(conv.participants, viewerId),
    myMutedUntil: mine?.mutedUntil ? mine.mutedUntil.toISOString() : null,
    myStreak:
      streakRow && isLiveStreakDay(streakRow.lastDay)
        ? { count: streakRow.count, best: streakRow.best }
        : null,
    // R33-b additive - at-risk nudge + channel/group photo, same row/record.
    deadStreak: streakRow ? atRiskStreak(streakRow.lastDay, streakRow.count) : null,
    // R37 additive - honest end-state for dead chains (same streak row).
    lostStreak: streakRow ? lostStreak(streakRow.lastDay, streakRow.count, streakRow.best) : null,
    photo: conv.photo ?? null,
    inviteCode: conv.isGroup ? (conv.inviteCode ?? null) : null,
    ttlSeconds: conv.ttlSeconds,
    broadcastMode: conv.broadcastMode,
    // R38 additive - Signal screen security: frost the message area while the
    // Pulse window is unfocused. Detail-level only (the room reads it here).
    screenPrivacy: conv.screenPrivacy,
    // R42 additive - the viewer's personal screen-security flag (per-VIEWER
    // veil; chat-room frosts when EITHER flag is on).
    myScreenPrivacy: mine?.screenPrivacy ?? false,
    // R44 additive - Telegram-style slow mode (0 = off; members wait Ns
    // between sends) + the viewer's mark-as-unread flag.
    slowModeSeconds: conv.slowModeSeconds,
    myManualUnread: mine?.manualUnread ?? false,
    // R45 additive - the viewer's server-synced composer draft (restored in
    // the composer when no local draft exists for this device/tab).
    myDraft: mine?.draft ?? null,
    // R47 additive - DM blocked-pair dead-end flag (either direction).
    dmBlocked,
    isSelf: conv.isSelf,
    description: conv.description,
  }
}

/** All member userIds of a conversation. */
export async function memberIdsOf(conversationId: string): Promise<string[]> {
  const rows = await db.conversationParticipant.findMany({
    where: { conversationId },
    select: { userId: true },
  })
  return rows.map((r) => r.userId)
}

/**
 * Uploads directory for image messages (files served via /api/uploads/[name]).
 * Lives outside /public so the API controls access + caching.
 */
export const UPLOADS_DIR = path.join(process.cwd(), 'uploads')

/** Whitelist of allowed upload extensions → mime for serving. */
export const UPLOAD_MIME: Record<string, string> = {
  jpg: 'image/jpeg',
  jpeg: 'image/jpeg',
  png: 'image/png',
  webp: 'image/webp',
  webm: 'audio/webm',
  mp3: 'audio/mpeg',
  ogg: 'audio/ogg',
  wav: 'audio/wav',
  m4a: 'audio/mp4',
  aac: 'audio/aac',
  // R40 - document attachments.
  pdf: 'application/pdf',
  txt: 'text/plain',
  csv: 'text/csv',
  zip: 'application/zip',
}

/** Extensions accepted for voice notes. */
export const AUDIO_EXT_REGEX = /^[A-Za-z0-9-]+\.(webm|mp3|ogg|wav|m4a|aac)$/

/**
 * R40 - document attachments (WhatsApp/Slack paradigm). Allowed doc extensions
 * and the mime map used both for upload validation and for serving bytes.
 * Mirrors AUDIO_EXT_REGEX exactly (safe stored filename: uuid + ext).
 */
export const DOC_EXT_REGEX = /^[A-Za-z0-9-]+\.(pdf|txt|csv|zip)$/

/** Hard byte cap for document uploads (10 MB - images/audio keep their own caps). */
export const DOC_MAX_BYTES = 10_485_760

// Invite codes 

/** Unambiguous alphabet for invite codes (no 0/O/1/I confusion). */
const INVITE_ALPHABET = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
export const INVITE_CODE_LENGTH = 8

/** Invite codes authorize membership; select characters with the platform CSPRNG. */
export function generateInviteCode(): string {
  let code = ''
  for (let i = 0; i < INVITE_CODE_LENGTH; i += 1) {
    code += INVITE_ALPHABET[randomInt(INVITE_ALPHABET.length)]
  }
  return code
}

/** Normalize an invite code from user input (uppercase, strip separators). */
export function normalizeInviteCode(value: unknown): string {
  return strField(value).toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 16)
}

// Socket relay (best-effort - never fails the API call) 

// PULSE_RELAY_BASE retargets split-host deployments; default literal is the drift-guarded single-host default.
const SOCKET_URL = process.env.PULSE_RELAY_BASE?.replace(/\/+$/, '') || 'http://localhost:3003'

export type PulseSocketEvent =
  | 'message:new'
  | 'message:deleted'
  | 'message:read'
  | 'message:react'
  | 'message:edited'
  | 'message:pinned'
  | 'message:viewed'
  | 'poll:voted'
  | 'link:preview'
  | 'translation:added'
  | 'conversation:updated'
  | 'saved:changed'
  | 'private-feeds:changed'

/**
 * Relay a realtime event to the socket.io mini service so it can fan out
 * to each recipient's room (`user:{id}`). Silent no-op on failure.
 */
export async function notifySocket(
  event: PulseSocketEvent,
  recipientIds: string[],
  payload: unknown,
  requireAcknowledgement = false,
): Promise<void> {
  if (recipientIds.length === 0) return
  const secret = process.env.CRON_SECRET
  if (!secret) {
    if (requireAcknowledgement) throw new Error("Socket relay is not configured")
    return
  }
  try {
    const response = await fetch(`${SOCKET_URL}/notify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-pulse-key': secret },
      body: JSON.stringify({ event, recipients: recipientIds, payload }),
      signal: AbortSignal.timeout(2500),
    })
    if (requireAcknowledgement) {
      if (!response.ok) throw new Error('Socket relay refused delivery')
      const receipt = await response.json() as { ok?: unknown; delivered?: unknown }
      if (receipt.ok !== true || typeof receipt.delivered !== 'number' || !Number.isInteger(receipt.delivered) || receipt.delivered < 0)
        throw new Error('Socket relay acknowledgement is invalid')
    }
  } catch (error) {
    if (requireAcknowledgement) throw error
    // Socket mini-service may be down; realtime delivery is best-effort.
  }
}
