import { db } from '@/lib/db'
import { Prisma } from '../../../prisma/generated-client'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from './auth-guard'
import { socialJson } from './connections'
import {canReadPrivateProfile} from './private-profile'

type Tx=Prisma.TransactionClient
type GrantKind='pro'|'elite'|'legacy'|'identity'|'community'
export type MembershipTier='basic'|'pro'|'elite'|'legacy'
type Grant={kind:GrantKind;issuedAtMs:bigint|number;expiresAtMs:bigint|number|null}
export function membershipView(grants:Grant[]){
 const kinds=new Set(grants.map(g=>g.kind))
 const tier:MembershipTier=kinds.has('legacy')?'legacy':kinds.has('elite')?'elite':kinds.has('pro')?'pro':'basic'
 const verification={premium:tier!=='basic',community:kinds.has('community'),standard:kinds.has('identity')}
 const badge=verification.premium?'premium':verification.community?'community':verification.standard?'standard':'none'
 return {tier,verification,badge}
}
export async function activeMembership(tx:Tx,userId:string,now=Date.now()){
 const grants=await tx.$queryRaw<Grant[]>`SELECT g.kind,g.issuedAtMs,g.expiresAtMs FROM AnuxeveMembershipGrant g
  WHERE g.userId=${userId} AND g.issuedAtMs<=${BigInt(now)} AND (g.expiresAtMs IS NULL OR g.expiresAtMs>${BigInt(now)})
  AND NOT EXISTS(SELECT 1 FROM AnuxeveMembershipRevocation r WHERE r.grantId=g.id AND r.revokedAtMs<=${BigInt(now)})`
 return membershipView(grants)
}
export async function membershipSchemaReady(tx:Tx){
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table'
 AND name IN ('AnuxeveMembershipGrant','AnuxeveMembershipRevocation','AnuxeveCollectible')`
 return Number(rows[0]?.n)===3
}
export async function membershipOwner(req:Request):Promise<string|Response>{
 if(process.env.ANUXEVE_AUTH_PREVIEW!=='1'||process.env.ANUXEVE_MEMBERSHIP_PREVIEW!=='1')return socialJson({error:'Membership preview unavailable.'},404)
 const actor=await requireActionActor(req,'membership')
 if(actor instanceof Response)return actor
 if(!await protectedAccount(db,actor.userId))return socialJson({error:'Protected account required.'},403)
 if(!await membershipSchemaReady(db))return socialJson({error:'Membership migration required.'},503)
 return actor.userId
}
async function peerAllowed(tx:Tx,owner:string,subject:string){
 if(owner===subject)return true
 // Badge facts are shared only within an established, unblocked chat audience.
 const rows=await tx.$queryRaw<Array<{allowed:bigint}>>`SELECT (
 EXISTS(SELECT 1 FROM ConversationParticipant a JOIN ConversationParticipant b ON a.conversationId=b.conversationId WHERE a.userId=${owner} AND b.userId=${subject})
 AND NOT EXISTS(SELECT 1 FROM UserBlock WHERE (blockerId=${owner} AND blockedId=${subject}) OR (blockerId=${subject} AND blockedId=${owner}))
 ) AS allowed`
 return Number(rows[0]?.allowed)===1
}
export async function readMembership(owner:string,subject:string){
 return db.$transaction(async tx=>{
  const user=await tx.user.findUnique({where:{id:subject},select:{createdAt:true,serviceKey:true,preferences:true}})
  if(!user||user.serviceKey||!await protectedAccount(tx,subject)||!await peerAllowed(tx,owner,subject)||!await canReadPrivateProfile(owner,subject,user.preferences,tx))return socialJson({error:'Membership unavailable.'},404)
  const now=Date.now(),view=await activeMembership(tx,subject,now)
  // Do not expose evidence references, review status, account age or raw social counts to visitors.
  if(owner!==subject)return socialJson({viewerId:owner,subjectId:subject,...view,collectibles:[],ownProgress:null})
  const tables=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveConnection'`
  let friends=0
  if(Number(tables[0]?.n)===1){
   const counts=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveConnection c
    JOIN User u ON u.id=CASE WHEN c.lowId=${subject} THEN c.highId ELSE c.lowId END
    WHERE (c.lowId=${subject} OR c.highId=${subject}) AND c.state='accepted' AND u.serviceKey IS NULL
    AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${subject} AND b.blockedId=u.id) OR (b.blockerId=u.id AND b.blockedId=${subject}))`
   friends=Number(counts[0]?.n??0)
  }
  const joined=user.createdAt
  const monthTarget=new Date(joined)
  monthTarget.setUTCDate(1);monthTarget.setUTCMonth(monthTarget.getUTCMonth()+6)
  const finalDay=new Date(Date.UTC(monthTarget.getUTCFullYear(),monthTarget.getUTCMonth()+1,0)).getUTCDate()
  monthTarget.setUTCDate(Math.min(joined.getUTCDate(),finalDay))
  const sixMonths=now>=monthTarget.getTime()
  for(const kind of [friends>=100?'connections-100':null,sixMonths?'loyalty-6-months':null]){
   if(kind)await tx.$executeRaw`INSERT INTO AnuxeveCollectible(userId,kind,earnedAtMs) VALUES(${subject},${kind},${BigInt(now)}) ON CONFLICT(userId,kind) DO NOTHING`
  }
  const collectibles=await tx.$queryRaw<Array<{kind:string;earnedAtMs:bigint}>>`SELECT kind,earnedAtMs FROM AnuxeveCollectible WHERE userId=${subject} ORDER BY kind`
  return socialJson({viewerId:owner,subjectId:subject,...view,
   collectibles:collectibles.map(c=>({kind:c.kind,earnedAt:new Date(Number(c.earnedAtMs)).toISOString()})),
   ownProgress:{connections:Math.min(100,friends),loyaltyTarget:monthTarget.toISOString(),communityAccountAge30Days:now-joined.getTime()>=30*86400000}})
 },{isolationLevel:'Serializable'})
}
