import { db } from '@/lib/db'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from './auth-guard'
import { socialJson } from './connections'
import { safeJson } from '@/lib/serializers'
import { validTreeStyle } from './auth-crypto'
import { readWorld,worldReady,treeEntitlement,signupTree,type World } from './profile-world-data'

async function actor(req:Request){
 if(process.env.ANUXEVE_AUTH_PREVIEW!=='1'||process.env.ANUXEVE_SOCIAL_PREVIEW!=='1')return socialJson({error:'Profile world unavailable.'},404)
 const actor=await requireActionActor(req,'Profile world')
 if(actor instanceof Response)return actor
 if(!await protectedAccount(db,actor.userId))return socialJson({error:'Protected account required.'},403)
 if(!await worldReady(db))return socialJson({error:'Profile world migration required.'},503)
 return actor.userId
}
export async function getWorld(req:Request,subject:string){
 const viewer=await actor(req)
 if(typeof viewer!=='string')return viewer
 return db.$transaction(async tx=>{
  if(!await protectedAccount(tx,subject))return socialJson({error:'Profile world unavailable.'},404)
  const world=await readWorld(tx,subject)
  if(viewer!==subject){
   if(world.music==='none'||world.musicVisibility!=='connections')return socialJson({error:'Profile music unavailable.'},404)
   const [low,high]=[viewer,subject].sort()
   const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveConnection c WHERE c.lowId=${low} AND c.highId=${high} AND c.state='accepted'
    AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${viewer} AND b.blockedId=${subject}) OR (b.blockerId=${subject} AND b.blockedId=${viewer}))`
   if(Number(rows[0]?.n)!==1)return socialJson({error:'Profile music unavailable.'},404)
   return socialJson({viewerId:viewer,subjectId:subject,music:world.music,settings:null})
  }
  const canCustomizeTree=await treeEntitlement(tx,viewer)
  return socialJson({viewerId:viewer,subjectId:subject,music:world.music,settings:{...world,canCustomizeTree,signupTree:await signupTree(tx,viewer)}})
 },{isolationLevel:'Serializable'})
}
export async function saveWorld(req:Request,subject:string){
 const viewer=await actor(req)
 if(typeof viewer!=='string')return viewer
 if(viewer!==subject)return socialJson({error:'Only the owner can edit this profile.'},403)
 const body=await safeJson(req)
 const music=body.music,visibility=body.musicVisibility,tree=body.treeOverride,rev=body.revision
 if((tree!==null&&!validTreeStyle(tree))||(typeof music!=='string'||!['none','dawn','tide','starlight'].includes(music))||
 (typeof visibility!=='string'||!['private','connections'].includes(visibility))||typeof rev!=='number'||!Number.isSafeInteger(rev)||rev<0||rev>=Number.MAX_SAFE_INTEGER)return socialJson({error:'Invalid profile world options.'},400)
 return db.$transaction(async tx=>{
  const old=await readWorld(tx,viewer),canCustomizeTree=await treeEntitlement(tx,viewer)
  if(old.revision!==rev)return socialJson({error:'Profile world changed. Refresh and retry.'},409)
  if(!canCustomizeTree&&tree!==old.treeOverride&&tree!==null)return socialJson({error:'Changing your signup tree requires Pro, Elite or Legacy.'},403)
  const world:World={treeOverride:tree,music:music as World['music'],musicVisibility:visibility as World['musicVisibility'],revision:rev+1}
  const changed=await tx.$executeRaw`INSERT INTO AnuxeveProfileWorld(userId,treeOverride,music,musicVisibility,revision)
  VALUES(${viewer},${world.treeOverride},${world.music},${world.musicVisibility},${world.revision})
  ON CONFLICT(userId) DO UPDATE SET treeOverride=excluded.treeOverride,music=excluded.music,musicVisibility=excluded.musicVisibility,revision=excluded.revision
  WHERE AnuxeveProfileWorld.revision=${rev}`
  if(changed!==1)return socialJson({error:'Profile world changed. Refresh and retry.'},409)
  return socialJson({viewerId:viewer,subjectId:subject,music:world.music,settings:{...world,canCustomizeTree,signupTree:await signupTree(tx,viewer)}})
 },{isolationLevel:'Serializable'})
}
