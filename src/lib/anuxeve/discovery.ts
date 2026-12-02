import { db } from '@/lib/db'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from './auth-guard'
import {privateProfileSql} from './private-profile'
import { Prisma } from '../../../prisma/generated-client'

type Visibility='off'|'region'|'global'
type Preference={visibility:Visibility;region:string|null;revision:number}
type PreferenceRow=Omit<Preference,'revision'>&{revision:bigint|number}
const defaultPref:Preference={visibility:'off',region:null,revision:0}
export function discoveryJson(body:unknown,status=200){
  return Response.json(body,{status,headers:{'Cache-Control':'private,no-store',Vary:'Authorization'}})
}
export async function discoveryOwner(req:Request):Promise<string|Response>{
  if(process.env.ANUXEVE_DISCOVERY_PREVIEW!=='1'||process.env.ANUXEVE_AUTH_PREVIEW!=='1')return discoveryJson({error:'Discovery is unavailable.'},404)
  const actor=await requireActionActor(req,'discovery')
  if(actor instanceof Response)return discoveryJson({error:'Sign in again.'},actor.status)
  if(!await protectedAccount(db,actor.userId))return discoveryJson({error:'A verified email account is required.'},403)
  const schema=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveDiscovery'`
  if(Number(schema[0]?.n)!==1)return discoveryJson({error:'Discovery migration is required.'},503)
  return actor.userId
}
function regionKey(value:unknown):string|null{
  if(typeof value!=='string')return null
  const s=value.normalize('NFKC').trim().replace(/\s+/g,' ').toLowerCase()
  // A self-declared broad area name, not a free-form address or coordinate.
  return s.length>=2&&s.length<=64&&/^[\p{L}\p{M}][\p{L}\p{M} .,'-]*$/u.test(s)?s:null
}
async function read(client:Prisma.TransactionClient,owner:string):Promise<Preference>{
  const rows=await client.$queryRaw<PreferenceRow[]>`SELECT visibility,region,revision FROM AnuxeveDiscovery WHERE userId=${owner}`
  const row=rows[0]
  return row?{visibility:row.visibility,region:row.region,revision:Number(row.revision)}:defaultPref
}
export async function readDiscovery(owner:string){
  return discoveryJson({ownerId:owner,preference:await read(db,owner)})
}
export async function saveDiscovery(owner:string,body:Record<string,unknown>){
  const mode=body.visibility
  if(mode!=='off'&&mode!=='region'&&mode!=='global')return discoveryJson({error:'Choose a visibility setting.'},400)
  const region=mode==='region'?regionKey(body.region):null
  if(mode==='region'&&!region)return discoveryJson({error:'Enter a broad region name, such as a province or state.'},400)
  const revision=body.revision
  if(typeof revision!=='number'||!Number.isSafeInteger(revision)||revision<0||revision>=Number.MAX_SAFE_INTEGER)return discoveryJson({error:'Refresh your discovery settings.'},400)
  return db.$transaction(async tx=>{
    const current=await read(tx,owner)
    if(current.revision!==revision)return discoveryJson({error:'Discovery settings changed. Refresh and try again.'},409)
    const result=await tx.$executeRaw`INSERT INTO AnuxeveDiscovery(userId,visibility,region,revision,updatedAtMs)
      VALUES(${owner},${mode},${region},${revision+1},${BigInt(Date.now())})
      ON CONFLICT(userId) DO UPDATE SET visibility=excluded.visibility,region=excluded.region,revision=excluded.revision,updatedAtMs=excluded.updatedAtMs
      WHERE AnuxeveDiscovery.revision=${revision}`
    if(result!==1)return discoveryJson({error:'Discovery settings changed. Refresh and try again.'},409)
    return discoveryJson({ownerId:owner,preference:{visibility:mode,region,revision:revision+1}})
  },{isolationLevel:'Serializable'})
}
export async function discover(owner:string,url:URL){
  const scope=url.searchParams.get('scope')??'global'
  const after=url.searchParams.get('after')??''
  const search=(url.searchParams.get('q')??'').trim().toLowerCase().replace(/^@/,'')
  if(!['global','region'].includes(scope)||after.length>128||search.length>32)return discoveryJson({error:'Invalid discovery request.'},400)
  return db.$transaction(async tx=>{
    const self=await read(tx,owner)
    // Mutual opt-in. Hidden users cannot browse or enumerate regional members.
    if(self.visibility==='off'||(scope==='region'&&self.visibility!=='region'))
      return discoveryJson({error:'Enable the matching discovery setting first.'},403)
    const filter=scope==='region'?Prisma.sql`d.visibility='region' AND d.region=${self.region}`:Prisma.sql`d.visibility='global'`
    const rows=await tx.$queryRaw<Array<{id:string;name:string;username:string|null;color:string;avatar:string|null;about:string}>>`
      SELECT u.id,u.name,u.username,u.color,u.avatar,u.about FROM AnuxeveDiscovery d
      JOIN AnuxeveCredential c ON c.userId=d.userId JOIN User u ON u.id=d.userId
      WHERE ${filter} AND u.id!=${owner} AND u.serviceKey IS NULL AND u.id>${after}
      AND NOT (${privateProfileSql(Prisma.sql`u.preferences`)})
      AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${owner} AND b.blockedId=u.id) OR (b.blockerId=u.id AND b.blockedId=${owner}))
      AND (${search}='' OR instr(lower(u.name),${search})>0 OR instr(lower(coalesce(u.username,'')),${search})>0)
      ORDER BY u.id ASC LIMIT 31`
    // Never return a peer's region, DOB, email, precise location or last seen.
    return discoveryJson({ownerId:owner,scope,people:rows.slice(0,30),nextCursor:rows.length>30?rows[29].id:null})
  },{isolationLevel:'Serializable'})
}
