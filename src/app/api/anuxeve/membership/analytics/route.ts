import { db } from '@/lib/db'
import { Prisma } from '../../../../../../prisma/generated-client'
import { membershipOwner,activeMembership } from '@/lib/anuxeve/membership'
import { socialJson } from '@/lib/anuxeve/connections'
import { storyCirclesReady,storyReceiptDisclosed,storyViewerInAuthorAudience } from '@/lib/story-access'

export const dynamic='force-dynamic'
export async function GET(req:Request){
 const owner=await membershipOwner(req)
 if(owner instanceof Response)return owner
 const raw=new URL(req.url).searchParams.get('days')??'7'
 if(raw!=='7'&&raw!=='30')return socialJson({error:'Choose 7 or 30 days.'},400)
 const days=Number(raw)
 return db.$transaction(async tx=>{
  const now=Date.now(),since=new Date(now-days*86400000),at=new Date(now)
  const membership=await activeMembership(tx,owner,now)
  if(membership.tier!=='elite'&&membership.tier!=='legacy')return socialJson({error:'Elite or Legacy membership required.'},403)
  const live={createdAt:{gte:since},deletedAt:null,OR:[{expiresAt:null},{expiresAt:{gt:at}}]}
  const sent=await tx.message.count({where:{...live,senderId:owner,conversation:{participants:{some:{userId:owner}}}}})
  const received=await tx.message.count({where:{...live,senderId:{not:owner},conversation:{participants:{some:{userId:owner}}},sender:{blocksIssued:{none:{blockedId:owner}},blocksReceived:{none:{blockerId:owner}}}}})
  // A confirmed read is counted at most once per message. JSON privacy is
  // evaluated with a guarded CASE so malformed persisted data fails closed.
  const permits=(p:Prisma.Sql)=>Prisma.sql`CASE WHEN ${p} IS NULL THEN 1 WHEN json_valid(${p})=0 THEN 0 WHEN json_type(${p})<>'object' THEN 0 WHEN json_type(${p},'$.readReceipts') IS NULL THEN 1 ELSE json_type(${p},'$.readReceipts')='true' END`
  const reads=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(DISTINCT m.id) AS n FROM Message m
   JOIN MessageReadObservation o ON o.messageId=m.id JOIN ConversationParticipant p ON p.id=o.participantId AND p.conversationId=m.conversationId
   JOIN User u ON u.id=p.userId JOIN User self ON self.id=m.senderId
   WHERE m.senderId=${owner} AND p.userId<>${owner} AND m.deletedAt IS NULL AND m.createdAt>=${BigInt(since.getTime())}
   AND (m.expiresAt IS NULL OR m.expiresAt>${BigInt(now)}) AND o.source IN ('visible','all')
   AND EXISTS(SELECT 1 FROM ConversationParticipant mine WHERE mine.conversationId=m.conversationId AND mine.userId=${owner})
   AND (${permits(Prisma.sql`u.preferences`)}) AND (${permits(Prisma.sql`self.preferences`)})
   AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${owner} AND b.blockedId=p.userId) OR (b.blockerId=p.userId AND b.blockedId=${owner}))`
  const circles=await storyCirclesReady(tx)
  const activeStories=await tx.statusStory.count({where:{userId:owner,expiresAt:{gt:at},createdAt:{gte:since}}})
  const views=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM StoryView v JOIN StatusStory s ON s.id=v.storyId WHERE s.userId=${owner} AND s.expiresAt>${BigInt(now)} AND s.createdAt>=${BigInt(since.getTime())}
  AND v.userId<>${owner} AND ${storyReceiptDisclosed(Prisma.sql`v.userId`)} AND ${storyViewerInAuthorAudience(Prisma.sql`s.userId`,Prisma.sql`v.userId`,circles)}`
  const tables=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveConnection'`
  if(Number(tables[0]?.n)!==1)return socialJson({error:'Connections migration required.'},503)
  const peers=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveConnection c JOIN User u ON u.id=CASE WHEN c.lowId=${owner} THEN c.highId ELSE c.lowId END
   WHERE (c.lowId=${owner} OR c.highId=${owner}) AND c.state='accepted' AND u.serviceKey IS NULL
   AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${owner} AND b.blockedId=u.id) OR (b.blockerId=u.id AND b.blockedId=${owner}))`
  return socialJson({ownerId:owner,days,tier:membership.tier,asOf:new Date(now).toISOString(),metrics:{sent,received,confirmedReads:Number(reads[0]?.n??0),activeStories,visibleStoryReceipts:Number(views[0]?.n??0),connections:Number(peers[0]?.n??0)}})
 },{isolationLevel:'Serializable'})
}
