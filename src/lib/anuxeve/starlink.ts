import { db } from '@/lib/db'
import { Prisma } from '../../../prisma/generated-client'
import { storyAudience, storyJson, storyCirclesReady } from '@/lib/story-access'
import { requireActionOwner } from '@/lib/wallet-authorization'

const MAX_NODES=24
const MAX_DEGREE=3
type Tx=Prisma.TransactionClient
type Anchor={id:string;userId:string}
type NodeRow={id:string;caption:string;imagePath:string|null;createdAt:number|bigint}
type Edge={lowId:string;highId:string}
export async function starlinkOwner(req:Request):Promise<string|Response>{
  if(process.env.ANUXEVE_SOCIAL_PREVIEW!=='1')return storyJson({error:'Starlink preview is disabled.'},{status:404})
  const owner=new URL(req.url).searchParams.get('requesterId')??''
  if(!owner||owner.length>128)return storyJson({error:'Account required.'},{status:400})
  const denied=await requireActionOwner(req,owner,'Starlink')
  if(denied)return storyJson({error:'Account session required.'},{status:denied.status})
  const rows=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE
    (type='table' AND name='AnuxeveStarlink') OR (type='trigger' AND name IN ('anuxeve_starlink_owner_insert','anuxeve_starlink_immutable'))`
  if(Number(rows[0]?.n)!==3)return storyJson({error:'Starlink migration is required.'},{status:503})
  return owner
}
function validId(id:unknown):id is string{return typeof id==='string'&&/^[A-Za-z0-9_-]{1,64}$/.test(id)}
async function anchor(tx:Tx,viewer:string,id:string,now:number):Promise<Anchor|undefined>{
  const circles=await storyCirclesReady(tx)
  const rows=await tx.$queryRaw<Anchor[]>`SELECT s.id,s.userId FROM StatusStory s
    WHERE s.id=${id} AND s.expiresAt>${now} AND ${storyAudience(viewer,Prisma.sql`s.userId`,circles)} LIMIT 1`
  return rows[0]
}
async function graph(tx:Tx,viewer:string,a:Anchor,now:number){
  // This anchor's entire same-author feed has the same existing story audience.
  // Never include a node from a different author, an expired story or a media URL.
  const found=await tx.$queryRaw<NodeRow[]>`SELECT id,caption,imagePath,createdAt FROM StatusStory
    WHERE userId=${a.userId} AND expiresAt>${now}
    ORDER BY CASE WHEN id=${a.id} THEN 0 ELSE 1 END,createdAt DESC,id DESC LIMIT ${MAX_NODES+1}`
  const rows=found.slice(0,MAX_NODES).sort((l,r)=>Number(l.createdAt)-Number(r.createdAt)||l.id.localeCompare(r.id))
  const ids=Prisma.join(rows.map(x=>Prisma.sql`${x.id}`))
  const edges=rows.length>1?await tx.$queryRaw<Edge[]>`SELECT lowId,highId FROM AnuxeveStarlink
    WHERE ownerId=${a.userId} AND lowId IN (${ids}) AND highId IN (${ids}) ORDER BY lowId,highId`:[]
  return storyJson({viewerId:viewer,authorId:a.userId,storyId:a.id,canEdit:viewer===a.userId,
    nodes:rows.map(x=>({id:x.id,label:x.caption.trim().slice(0,80)||(x.imagePath?'Photo story':'Story'),createdAt:new Date(Number(x.createdAt)).toISOString()})),
    edges,hasMore:found.length>MAX_NODES})
}
export async function readStarlink(viewer:string,id:string){
  if(!validId(id))return storyJson({error:'Story not found.'},{status:404})
  return db.$transaction(async tx=>{
    const now=Date.now(),a=await anchor(tx,viewer,id,now)
    return a?await graph(tx,viewer,a,now):storyJson({error:'Story not found.'},{status:404})
  },{isolationLevel:'Serializable'})
}
export async function changeStarlink(viewer:string,id:string,body:Record<string,unknown>){
  const target=body.targetId,linked=body.linked,expected=body.expectedLinked
  if(!validId(id)||!validId(target)||id===target||typeof linked!=='boolean'||typeof expected!=='boolean')
    return storyJson({error:'Choose another story and a link action.'},{status:400})
  return db.$transaction(async tx=>{
    const now=Date.now(),a=await anchor(tx,viewer,id,now)
    if(!a)return storyJson({error:'Story not found.'},{status:404})
    if(a.userId!==viewer)return storyJson({error:'Only the author may edit links.'},{status:403})
    const peer=await anchor(tx,viewer,target,now)
    if(!peer||peer.userId!==viewer)return storyJson({error:'Choose another active story of your own.'},{status:404})
    const [low,high]=[id,target].sort()
    const current=(await tx.$queryRaw<Edge[]>`SELECT lowId,highId FROM AnuxeveStarlink WHERE lowId=${low} AND highId=${high} AND ownerId=${viewer}`).length===1
    if(current===linked)return graph(tx,viewer,a,now)
    if(current!==expected)return storyJson({error:'This link changed. Refresh and try again.'},{status:409})
    if(linked){
      // Bound degree over live endpoints, not historical edges, to preserve legibility.
      const degree=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveStarlink e
        JOIN StatusStory s ON s.id=e.lowId JOIN StatusStory t ON t.id=e.highId
        WHERE e.ownerId=${viewer} AND s.expiresAt>${now} AND t.expiresAt>${now}
        AND (e.lowId IN (${id},${target}) OR e.highId IN (${id},${target}))`
      // Check both endpoint degrees independently (the aggregate is only a fast path).
      if(Number(degree[0]?.n)>=MAX_DEGREE){
        for(const endpoint of [id,target]){
          const count=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveStarlink e
            JOIN StatusStory s ON s.id=e.lowId JOIN StatusStory t ON t.id=e.highId
            WHERE e.ownerId=${viewer} AND s.expiresAt>${now} AND t.expiresAt>${now}
            AND (e.lowId=${endpoint} OR e.highId=${endpoint})`
          if(Number(count[0]?.n)>=MAX_DEGREE)return storyJson({error:'A story can have up to three active links. Remove one first.'},{status:409})
        }
      }
      await tx.$executeRaw`INSERT INTO AnuxeveStarlink(lowId,highId,ownerId,createdAtMs) VALUES(${low},${high},${viewer},${BigInt(now)})`
    }else await tx.$executeRaw`DELETE FROM AnuxeveStarlink WHERE lowId=${low} AND highId=${high} AND ownerId=${viewer}`
    return graph(tx,viewer,a,now)
  },{isolationLevel:'Serializable'})
}
