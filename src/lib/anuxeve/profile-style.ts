import { db } from '@/lib/db'
import { Prisma } from '../../../prisma/generated-client'
import { socialOwner,socialJson } from './connections'
import { safeJson } from '@/lib/serializers'

const moods=['none','calm','joyful','reflective','focused','dreamy'] as const
const auras=['none','amber','jade','moon','rose'] as const
const bios=['plain','serif','mono'] as const
const visibility=['private','connections'] as const
type Style={mood:typeof moods[number];aura:typeof auras[number];bioStyle:typeof bios[number];visibility:typeof visibility[number];revision:number}
type Tx=Prisma.TransactionClient
type Row=Omit<Style,'revision'>&{revision:bigint|number}
const initial:Style={mood:'none',aura:'none',bioStyle:'plain',visibility:'private',revision:0}
function oneOf<T extends string>(values:readonly T[],v:unknown):v is T{return typeof v==='string'&&(values as readonly string[]).includes(v)}
function valid(v:unknown):v is Style{
  if(!v||typeof v!=='object')return false
  const p=v as Record<string,unknown>
  return oneOf(moods,p.mood)&&oneOf(auras,p.aura)&&oneOf(bios,p.bioStyle)&&oneOf(visibility,p.visibility)&&
    typeof p.revision==='number'&&Number.isSafeInteger(p.revision)&&p.revision>=0&&p.revision<Number.MAX_SAFE_INTEGER
}
async function read(tx:Tx,owner:string):Promise<Style>{
  const rows=await tx.$queryRaw<Row[]>`SELECT mood,aura,bioStyle,visibility,revision FROM AnuxeveProfileStyle WHERE userId=${owner}`
  if(!rows[0])return initial
  const value={...rows[0],revision:Number(rows[0].revision)}
  if(!valid(value))throw Error('Invalid profile style')
  return value
}
async function actor(req:Request):Promise<string|Response>{
  const owner=await socialOwner(req)
  if(typeof owner!=='string')return owner
  const schema=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveProfileStyle'`
  return Number(schema[0]?.n)===1?owner:socialJson({error:'Profile style migration is required.'},503)
}
function receipt(viewer:string,subject:string,style:Style,bio:string){
  return socialJson({viewerId:viewer,subjectId:subject,style,bio})
}
export async function getProfileStyle(req:Request,subject:string){
  const viewer=await actor(req)
  if(typeof viewer!=='string')return viewer
  return db.$transaction(async tx=>{
    const user=await tx.user.findUnique({where:{id:subject},select:{about:true,serviceKey:true}})
    if(!user||user.serviceKey)return socialJson({error:'Profile style unavailable.'},404)
    const style=await read(tx,subject)
    if(viewer!==subject){
      if(style.visibility!=='connections')return socialJson({error:'Profile style unavailable.'},404)
      const [low,high]=[viewer,subject].sort()
      const allowed=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveConnection c
        WHERE c.lowId=${low} AND c.highId=${high} AND c.state='accepted'
        AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${viewer} AND b.blockedId=${subject}) OR (b.blockerId=${subject} AND b.blockedId=${viewer}))`
      if(Number(allowed[0]?.n)!==1)return socialJson({error:'Profile style unavailable.'},404)
    }
    return receipt(viewer,subject,style,user.about)
  },{isolationLevel:'Serializable'})
}
export async function updateProfileStyle(req:Request,subject:string){
  const viewer=await actor(req)
  if(typeof viewer!=='string')return viewer
  if(viewer!==subject)return socialJson({error:'Only the owner may edit this profile.'},403)
  const body=await safeJson(req)
  if(!valid(body))return socialJson({error:'Choose valid profile style options.'},400)
  return db.$transaction(async tx=>{
    const user=await tx.user.findUnique({where:{id:subject},select:{about:true,serviceKey:true}})
    if(!user||user.serviceKey)return socialJson({error:'Profile style unavailable.'},404)
    const old=await read(tx,subject)
    if(old.revision!==body.revision)return socialJson({error:'Profile changed. Refresh and try again.'},409)
    const revision=body.revision+1
    const changed=await tx.$executeRaw`INSERT INTO AnuxeveProfileStyle(userId,mood,aura,bioStyle,visibility,revision,updatedAtMs)
      VALUES(${viewer},${body.mood},${body.aura},${body.bioStyle},${body.visibility},${revision},${BigInt(Date.now())})
      ON CONFLICT(userId) DO UPDATE SET mood=excluded.mood,aura=excluded.aura,bioStyle=excluded.bioStyle,visibility=excluded.visibility,revision=excluded.revision,updatedAtMs=excluded.updatedAtMs
      WHERE AnuxeveProfileStyle.revision=${body.revision}`
    if(changed!==1)return socialJson({error:'Profile changed. Refresh and try again.'},409)
    return receipt(viewer,subject,{mood:body.mood,aura:body.aura,bioStyle:body.bioStyle,visibility:body.visibility,revision},user.about)
  },{isolationLevel:'Serializable'})
}
