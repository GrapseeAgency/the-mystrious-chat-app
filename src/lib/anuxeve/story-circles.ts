import {db} from '@/lib/db'
import {Prisma} from '../../../prisma/generated-client'
import {requireActionActor} from '@/lib/wallet-authorization'
import {protectedAccount} from './auth-guard'
import {storyCirclesReady,storyJson,storyUnblocked} from '@/lib/story-access'
import {safeJson} from '@/lib/serializers'
type Tx=Prisma.TransactionClient
type Mode='peers'|'close'|'private'
const maxFriends=100
async function actor(req:Request){
 if(process.env.ANUXEVE_AUTH_PREVIEW!=='1'||process.env.ANUXEVE_SOCIAL_PREVIEW!=='1')return storyJson({error:'Story circles unavailable.'},{status:404})
 const actor=await requireActionActor(req,'story circles')
 if(actor instanceof Response)return actor
 if(!await protectedAccount(db,actor.userId))return storyJson({error:'Protected account required.'},{status:403})
 if(!await storyCirclesReady(db))return storyJson({error:'Story circle migration required.'},{status:503})
 return actor.userId
}
function eligible(owner:string){
 return Prisma.sql`c.state='accepted' AND (c.lowId=${owner} OR c.highId=${owner}) AND u.serviceKey IS NULL AND ${storyUnblocked(Prisma.sql`${owner}`,Prisma.sql`u.id`)}`
}
async function snapshot(tx:Tx,owner:string,search:string,after:string){
 const a=(await tx.$queryRaw<Array<{mode:Mode;revision:bigint}>>`SELECT mode,revision FROM AnuxeveStoryAudience WHERE ownerId=${owner}`)[0]
 const selected=await tx.$queryRaw<Array<{id:string;name:string;username:string|null}>>`SELECT u.id,u.name,u.username FROM AnuxeveCloseFriend f JOIN User u ON u.id=f.peerId WHERE f.ownerId=${owner} ORDER BY u.id`
 const candidates=await tx.$queryRaw<Array<{id:string;name:string;username:string|null}>>`SELECT u.id,u.name,u.username FROM AnuxeveConnection c JOIN User u ON u.id=CASE WHEN c.lowId=${owner} THEN c.highId ELSE c.lowId END
 WHERE ${eligible(owner)} AND u.id>${after} AND (instr(lower(u.name),lower(${search}))>0 OR instr(lower(COALESCE(u.username,'')),lower(${search}))>0 OR ${search}='') ORDER BY u.id LIMIT 51`
 return {viewerId:owner,mode:a?.mode??'peers',revision:Number(a?.revision??0),selected,candidates:candidates.slice(0,50),nextCursor:candidates.length>50?candidates[49].id:null,maxFriends}
}
export async function readCircles(req:Request){
 const owner=await actor(req);if(typeof owner!=='string')return owner
 const url=new URL(req.url),search=(url.searchParams.get('search')??'').trim().slice(0,64),after=(url.searchParams.get('after')??'').slice(0,128)
 return db.$transaction(async tx=>storyJson(await snapshot(tx,owner,search,after)),{isolationLevel:'Serializable'})
}
export async function saveCircles(req:Request){
 const owner=await actor(req);if(typeof owner!=='string')return owner
 const body=await safeJson(req),mode=body.mode,revision=body.revision,ids=body.peerIds
 if(typeof mode!=='string'||!['peers','close','private'].includes(mode)||typeof revision!=='number'||!Number.isSafeInteger(revision)||revision<0||revision>=Number.MAX_SAFE_INTEGER||
 !Array.isArray(ids)||ids.length>maxFriends||new Set(ids).size!==ids.length||ids.some(x=>typeof x!=='string'||!x||x.length>128||x===owner))return storyJson({error:'Invalid circle settings.'},{status:400})
 return db.$transaction(async tx=>{
  const current=await snapshot(tx,owner,'','')
  if(current.revision!==revision)return storyJson({error:'Circle changed. Refresh and try again.'},{status:409})
  if(ids.length){
   const allowed=await tx.$queryRaw<Array<{id:string}>>`SELECT u.id FROM AnuxeveConnection c JOIN User u ON u.id=CASE WHEN c.lowId=${owner} THEN c.highId ELSE c.lowId END WHERE ${eligible(owner)} AND u.id IN (${Prisma.join(ids)})`
   if(allowed.length!==ids.length)return storyJson({error:'Only accepted, unblocked connections can join your circle.'},{status:409})
  }
  const changed=await tx.$executeRaw`INSERT INTO AnuxeveStoryAudience(ownerId,mode,revision) VALUES(${owner},${mode},${revision+1}) ON CONFLICT(ownerId) DO UPDATE SET mode=excluded.mode,revision=excluded.revision WHERE AnuxeveStoryAudience.revision=${revision}`
  if(changed!==1)return storyJson({error:'Circle changed. Refresh and try again.'},{status:409})
  await tx.$executeRaw`DELETE FROM AnuxeveCloseFriend WHERE ownerId=${owner}`
  for(const peer of ids)await tx.$executeRaw`INSERT INTO AnuxeveCloseFriend(ownerId,peerId) VALUES(${owner},${peer})`
  return storyJson(await snapshot(tx,owner,'',''))
 },{isolationLevel:'Serializable'})
}
