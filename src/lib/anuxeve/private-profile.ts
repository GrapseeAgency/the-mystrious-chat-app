import {db} from '@/lib/db'
import {Prisma} from '../../../prisma/generated-client'
import {requireActionActor} from '@/lib/wallet-authorization'
import {privateAccountEnabled} from '@/lib/privacy-preferences'
type Tx=Prisma.TransactionClient
export function privateProfileSql(prefs:Prisma.Sql){
 return Prisma.sql`(CASE WHEN ${prefs} IS NULL THEN 0 WHEN json_valid(${prefs})=0 THEN 1
 WHEN json_type(${prefs})<>'object' THEN 1 WHEN json_type(${prefs},'$.privateAccount') IS NULL THEN 0
 WHEN json_type(${prefs},'$.privateAccount')='false' THEN 0 ELSE 1 END)=1`
}
export async function profileViewer(req:Request):Promise<string|null>{
 const result=await requireActionActor(req,'profile disclosure')
 return result instanceof Response?null:result.userId
}
export async function connectionSchema(tx:Tx=db){
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveConnection'`
 return Number(rows[0]?.n)===1
}
export function acceptedProfileConnection(viewer:string,subject:Prisma.Sql){
 return Prisma.sql`EXISTS(SELECT 1 FROM AnuxeveConnection c WHERE c.state='accepted' AND
 ((c.lowId=${viewer} AND c.highId=${subject}) OR (c.highId=${viewer} AND c.lowId=${subject}))
 AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${viewer} AND b.blockedId=${subject}) OR (b.blockerId=${subject} AND b.blockedId=${viewer})))`
}
export async function canReadPrivateProfile(viewer:string|null,subject:string,preferences:string|null|undefined,tx:Tx=db){
 if(viewer===subject||!privateAccountEnabled(preferences))return true
 if(!viewer||!await connectionSchema(tx))return false
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT (${acceptedProfileConnection(viewer,Prisma.sql`${subject}`)}) AS n`
 return Number(rows[0]?.n)===1
}
export async function directoryVisibility(viewer:string|null,tx:Tx=db){
 const publicProfile=Prisma.sql`NOT (${privateProfileSql(Prisma.sql`u.preferences`)})`
 if(!viewer)return publicProfile
 const accepted=await connectionSchema(tx)?acceptedProfileConnection(viewer,Prisma.sql`u.id`):Prisma.sql`0=1`
 return Prisma.sql`(${publicProfile} OR u.id=${viewer} OR ${accepted}) AND NOT EXISTS(
 SELECT 1 FROM UserBlock b WHERE (b.blockerId=${viewer} AND b.blockedId=u.id) OR (b.blockerId=u.id AND b.blockedId=${viewer}))`
}
export async function privateCoverProtected(file:string,tx:Tx=db){
 const path='/api/uploads/'+file
 const current=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM User u WHERE (u.coverImage=${file} OR u.coverImage=${path}) AND ${privateProfileSql(Prisma.sql`u.preferences`)}`
 if(Number(current[0]?.n)>0)return true
 const tables=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxevePrivateCover'`
 if(Number(tables[0]?.n)!==1)return false
 const retired=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxevePrivateCover WHERE name=${file}`
 return Number(retired[0]?.n)>0
}
