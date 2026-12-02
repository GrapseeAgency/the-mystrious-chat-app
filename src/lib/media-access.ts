// /lib/media-access - R44 section-5 "Media URL authorization/revocation".
// Previously reachable media URLs had NO authenticated lifetime: once a
// native had fetched /api/uploads/<file> the bytes stayed fetchable forever,
// for anyone, with no membership re-check and no revocation on delete.
// This module closes the code half: a PRESENT credential must prove live
// access (membership in a conversation that still carries the file on a
// non-deleted, non-expired message, OR ownership of the profile/story asset)
// before GET serves anything. Headerless requests keep the documented
// migration window (session-token.ts: a MISSING token is accepted, a
// PRESENT-but-invalid one is rejected 401) so the web and pre-token natives
// do not break; the natives attach their token on every media fetch.
import { db } from '@/lib/db'
import { Prisma } from '../../prisma/generated-client'
import { storyAudience,storyCirclesReady } from './story-access'
import { isRetiredMedia } from '@/lib/anuxeve/retired-media'
import { protectedUploadExists } from '@/lib/anuxeve/upload-quota'
import {canReadPrivateProfile,privateCoverProtected} from '@/lib/anuxeve/private-profile'
import { bearerToken, tokenAccepted, hashSessionToken } from '@/lib/session-token'

export type MediaAccessDecision =
  | { kind: 'open' } // migration window: no credential presented
  | { kind: 'granted' } // credential presented AND proven
  | { kind: 'denied'; status: 401 | 403; reason: string }

/** The credential must resolve to exactly one user (requireActionActor parity). */
async function actorOf(token: string): Promise<{ id: string } | null> {
  const hash = hashSessionToken(token)
  const candidates = await db.user.findMany({ where: { OR: [
    { sessionTokenHash: hash },
    { legacyTokenHashes: { contains: JSON.stringify(hash) } },
  ] }, select: { id: true, sessionTokenHash: true, legacyTokenHashes: true }, take: 2 })
  if (candidates.length !== 1 || !tokenAccepted(candidates[0], token)) return null
  return { id: candidates[0].id }
}

/**
 * GET /api/uploads/<file> authorization. Rules:
 *  - no Authorization header → 'open' (web/pre-token migration window, same
 *    semantics every other optional-verify endpoint uses)
 *  - token does not identify a user → 401
 *  - file still referenced by a live message in a conversation the actor
 *    participates in → 'granted' (tombstoned/expired messages stop counting:
 *    the delete/expiry IS the revocation)
 *  - file is the actor's own avatar/cover, their story image, or a photo of a
 *    conversation they participate in → 'granted' (asset owners keep access)
 *  - anything else → 403
 * Membership, deletedAt and expiresAt are re-checked on EVERY request: a
 * URL that worked yesterday can 403 today (left the room / message deleted /
 * TTL elapsed). That is the "authenticated lifetime" the checklist item asks
 * for; combined with the existing private,no-store headers it bounds the
 * previously-forever fetch window.
 */
export async function mediaAccessDecision(req: Request, file: string, clock: () => Date = () => new Date()): Promise<MediaAccessDecision> {
  // Revocation precedes even the old headerless migration bridge.
  if(await isRetiredMedia(file))return {kind:'denied',status:403,reason:'This attachment has been retired.'}
  const token = bearerToken(req)
  const circles=await storyCirclesReady(db)
  const protectedCover=await privateCoverProtected(file)
  if (!token) {
    if(await protectedUploadExists(db,file))return {kind:'denied',status:401,reason:'Sign in to view this attachment.'}
    if(protectedCover)return {kind:'denied',status:401,reason:'Sign in to view this profile cover.'}
    if(circles && (await db.$queryRaw<Array<{name:string}>>`SELECT name FROM AnuxeveProtectedStoryMedia WHERE name=${file}`).length)
      return {kind:'denied',status:401,reason:'Sign in to view this story.'}
    return { kind: 'open' }
  }
  const actor = await actorOf(token)
  if (!actor) return { kind: 'denied', status: 401, reason: 'This session is no longer valid.' }

  const now = clock()
  // A live message still carrying the file in a room the actor belongs to.
  const liveMessage = await db.message.findFirst({ where: {
    AND: [
      { OR: [{ imagePath: file }, { audioPath: file }, { filePath: file }] },
      { deletedAt: null },
      { conversation: { participants: { some: { userId: actor.id } } } },
    ],
  }, select: { id: true, expiresAt: true } })
  if (liveMessage && !(liveMessage.expiresAt && liveMessage.expiresAt <= now)) return { kind: 'granted' }

  const canonical='/api/uploads/'+file
  // Own profile assets (avatar/cover) stay reachable for the owner.
  const ownAsset = await db.user.findFirst({ where: {
    id: actor.id, OR: [{ avatar: {in:[file,canonical]} }, { coverImage: {in:[file,canonical]} }],
  }, select: { id: true } })
  if (ownAsset) return { kind: 'granted' }

  // R45 section-5 re-audit: avatars/covers of CO-MEMBERS. The Android app
  // attaches its session token to every /api/uploads/ fetch through the
  // app-wide Coil loader, so other members' avatars/covers arrive
  // authenticated — without this grant they all 403'd the moment a token
  // existed, breaking every contact avatar and user-page cover on Android.
  // Audience rule: same social graph as the stories feed — a member's
  // avatar/cover is reachable while the actor shares any conversation with
  // them, and revoked when the last shared room is gone.
  const peerAssets=await db.user.findMany({where:{OR:[{avatar:{in:[file,canonical]}},{coverImage:{in:[file,canonical]}}]},select:{id:true,avatar:true,coverImage:true,preferences:true,participations:{where:{conversation:{participants:{some:{userId:actor.id}}}},take:1,select:{userId:true}}}})
  for(const peer of peerAssets){
    const sameRoom=peer.participations.length>0
    if(sameRoom&&[file,canonical].includes(peer.avatar??'')&&!protectedCover)return {kind:'granted'}
    if([file,canonical].includes(peer.coverImage??'')&&await canReadPrivateProfile(actor.id,peer.id,peer.preferences)&&(sameRoom||protectedCover))return {kind:'granted'}
  }

  // Match the story feed's live audience, including blocks and circle restrictions.
  const liveStory=await db.$queryRaw<Array<{id:string}>>`SELECT s.id FROM StatusStory s WHERE s.imagePath=${file} AND s.expiresAt>${now.getTime()} AND ${storyAudience(actor.id,Prisma.sql`s.userId`,circles)} LIMIT 1`
  if(liveStory.length)return {kind:'granted'}

  // Group/channel photos of rooms the actor is in.
  const roomPhoto = await db.conversation.findFirst({ where: {
    photo: file, participants: { some: { userId: actor.id } },
  }, select: { id: true } })
  if (roomPhoto) return { kind: 'granted' }

  return { kind: 'denied', status: 403, reason: 'This media is no longer shared with you.' }
}
