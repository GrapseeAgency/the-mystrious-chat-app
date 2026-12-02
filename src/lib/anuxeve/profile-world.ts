import { db } from '@/lib/db'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from './auth-guard'
import { socialJson } from './connections'
import { safeJson } from '@/lib/serializers'
import { validTreeStyle } from './auth-crypto'
import { readWorld,worldReady,treeEntitlement,signupTree,readScene,saveScene,validScene,type World } from './profile-world-data'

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
  const world=await readWorld(tx,subject),scene=await readScene(tx,subject),canCustomizeTree=await treeEntitlement(tx,subject)
  const effectiveScene=canCustomizeTree?scene?.theme??'classic':'classic'
  if(viewer!==subject){
   const music=world.musicVisibility==='connections'?world.music:'none'
   const sharedScene=scene?.visibility==='connections'?effectiveScene:'classic'
   if(music==='none'&&sharedScene==='classic')return socialJson({error:'Profile world unavailable.'},404)
   const [low,high]=[viewer,subject].sort()
   const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveConnection c WHERE c.lowId=${low} AND c.highId=${high} AND c.state='accepted'
    AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${viewer} AND b.blockedId=${subject}) OR (b.blockerId=${subject} AND b.blockedId=${viewer}))`
   if(Number(rows[0]?.n)!==1)return socialJson({error:'Profile music unavailable.'},404)
   return socialJson({viewerId:viewer,subjectId:subject,music,scene:sharedScene,settings:null})
  }
  return socialJson({viewerId:viewer,subjectId:subject,music:world.music,scene:effectiveScene,settings:{...world,scene,canCustomizeTree,signupTree:await signupTree(tx,viewer)}})
 },{isolationLevel:'Serializable'})
}
export async function saveWorld(req:Request,subject:string){
 const viewer=await actor(req)
 if(typeof viewer!=='string')return viewer
 if(viewer!==subject)return socialJson({error:'Only the owner can edit this profile.'},403)
 const body=await safeJson(req)
 const music=body.music,visibility=body.musicVisibility,tree=body.treeOverride,rev=body.revision
 const requestedScene=body.scene
 if(requestedScene!==undefined&&requestedScene!==null&&!validScene(requestedScene))return socialJson({error:'Invalid profile scene.'},400)
 if((tree!==null&&!validTreeStyle(tree))||(typeof music!=='string'||!['none','dawn','tide','starlight'].includes(music))||
 (typeof visibility!=='string'||!['private','connections'].includes(visibility))||typeof rev!=='number'||!Number.isSafeInteger(rev)||rev<0||rev>=Number.MAX_SAFE_INTEGER)return socialJson({error:'Invalid profile world options.'},400)
 return db.$transaction(async tx=>{
  const old=await readWorld(tx,viewer),canCustomizeTree=await treeEntitlement(tx,viewer),oldScene=await readScene(tx,viewer)
  if(requestedScene!=null&&!oldScene)return socialJson({error:'Profile scene migration required.'},503)
  const scene=validScene(requestedScene)?requestedScene:oldScene
  if(scene&&scene.theme!=='classic'&&!canCustomizeTree&&scene.theme!==oldScene?.theme)return socialJson({error:'Custom scenes require Pro, Elite or Legacy.'},403)
  if(old.revision!==rev)return socialJson({error:'Profile world changed. Refresh and retry.'},409)
  if(!canCustomizeTree&&tree!==old.treeOverride&&tree!==null)return socialJson({error:'Changing your signup tree requires Pro, Elite or Legacy.'},403)
  const world:World={treeOverride:tree,music:music as World['music'],musicVisibility:visibility as World['musicVisibility'],revision:rev+1}
  const changed=await tx.$executeRaw`INSERT INTO AnuxeveProfileWorld(userId,treeOverride,music,musicVisibility,revision)
  VALUES(${viewer},${world.treeOverride},${world.music},${world.musicVisibility},${world.revision})
  ON CONFLICT(userId) DO UPDATE SET treeOverride=excluded.treeOverride,music=excluded.music,musicVisibility=excluded.musicVisibility,revision=excluded.revision
  WHERE AnuxeveProfileWorld.revision=${rev}`
  if(changed!==1)return socialJson({error:'Profile world changed. Refresh and retry.'},409)
  if(scene&&validScene(requestedScene))await saveScene(tx,viewer,scene)
  return socialJson({viewerId:viewer,subjectId:subject,music:world.music,scene:canCustomizeTree?scene?.theme??'classic':'classic',settings:{...world,scene,canCustomizeTree,signupTree:await signupTree(tx,viewer)}})
 },{isolationLevel:'Serializable'})
}
