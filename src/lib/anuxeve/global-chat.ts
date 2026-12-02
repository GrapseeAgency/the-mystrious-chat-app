import { db } from '@/lib/db'
import { Prisma } from '../../../prisma/generated-client'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from './auth-guard'
import { socialJson } from './connections'
import { randomUUID } from 'node:crypto'
import { safeJson } from '@/lib/serializers'

type Tx=Prisma.TransactionClient
type Message={id:string;userId:string;name:string;username:string|null;content:string;createdAtMs:bigint|number}
const fail=(error:string,status:number)=>socialJson({error},status)
const rulesVersion='global-v1'
const reasons=['spam','harassment','unsafe','other']
async function ownerOf(req:Request):Promise<string|Response>{
 if(process.env.ANUXEVE_AUTH_PREVIEW!=='1'||process.env.ANUXEVE_GLOBAL_PREVIEW!=='1')return fail('Global Chat is unavailable.',404)
 const actor=await requireActionActor(req,'Global Chat')
 if(actor instanceof Response)return actor
 if(!await protectedAccount(db,actor.userId))return fail('Protected account required.',403)
 const rows=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name IN
 ('AnuxeveGlobalMember','AnuxeveGlobalMessage','AnuxeveGlobalReport','AnuxeveGlobalHidden','AnuxeveGlobalSuspension')`
 return Number(rows[0]?.n)===5?actor.userId:fail('Global Chat migration required.',503)
}
async function joined(tx:Tx,owner:string){
 return (await tx.$queryRaw<Array<{userId:string}>>`SELECT userId FROM AnuxeveGlobalMember WHERE userId=${owner}`).length===1
}
async function suspended(tx:Tx,owner:string,now:number){
 return (await tx.$queryRaw<Array<{userId:string}>>`SELECT userId FROM AnuxeveGlobalSuspension WHERE userId=${owner} AND untilMs>${BigInt(now)}`).length===1
}
function visible(owner:string){
 return Prisma.sql`NOT EXISTS(SELECT 1 FROM AnuxeveGlobalHidden h WHERE h.messageId=m.id)
 AND NOT EXISTS(SELECT 1 FROM UserBlock b WHERE (b.blockerId=${owner} AND b.blockedId=m.userId) OR (b.blockerId=m.userId AND b.blockedId=${owner}))`
}
function projection(m:Message){return {id:m.id,authorId:m.userId,name:m.name,username:m.username,content:m.content,createdAt:new Date(Number(m.createdAtMs)).toISOString()}}
function cursor(raw:string|null):{at:bigint;id:string}|null{
 if(!raw)return null
 const match=/^(\d{1,15})\.([a-f0-9-]{36})$/.exec(raw)
 if(!match)throw Error('Invalid cursor')
 return {at:BigInt(match[1]),id:match[2]}
}
export async function globalRead(req:Request){
 const owner=await ownerOf(req)
 if(typeof owner!=='string')return owner
 let before
 try{before=cursor(new URL(req.url).searchParams.get('before'))}catch{return fail('Invalid cursor.',400)}
 return db.$transaction(async tx=>{
  const isMember=await joined(tx,owner),isSuspended=await suspended(tx,owner,Date.now())
  if(!isMember)return socialJson({viewerId:owner,joined:false,suspended:isSuspended,rulesVersion,messages:[],nextCursor:null})
  const boundary=before?Prisma.sql`AND (m.createdAtMs<${before.at} OR (m.createdAtMs=${before.at} AND m.id<${before.id}))`:Prisma.empty
  const rows=await tx.$queryRaw<Message[]>`SELECT m.id,m.userId,u.name,u.username,m.content,m.createdAtMs
    FROM AnuxeveGlobalMessage m JOIN User u ON u.id=m.userId
    WHERE ${visible(owner)} ${boundary} ORDER BY m.createdAtMs DESC,m.id DESC LIMIT 41`
  const page=rows.slice(0,40)
  return socialJson({viewerId:owner,joined:true,suspended:isSuspended,rulesVersion,messages:page.map(projection),
    nextCursor:rows.length>40?`${page[39].createdAtMs}.${page[39].id}`:null})
 },{isolationLevel:'Serializable'})
}
export async function globalAction(req:Request){
 const owner=await ownerOf(req)
 if(typeof owner!=='string')return owner
 const body=await safeJson(req)
 return db.$transaction(async tx=>{
  const now=Date.now(),isMember=await joined(tx,owner),isSuspended=await suspended(tx,owner,now)
  if(body.action==='leave'){
   await tx.$executeRaw`DELETE FROM AnuxeveGlobalMember WHERE userId=${owner}`
   return socialJson({viewerId:owner,joined:false,suspended:isSuspended,rulesVersion})
  }
  if(body.action==='join'){
   if(body.rulesVersion!==rulesVersion)return fail('Read and accept the current community rules.',409)
   if(isSuspended)return fail('Your Global Chat access is suspended.',403)
   await tx.$executeRaw`INSERT INTO AnuxeveGlobalMember(userId,joinedAtMs) VALUES(${owner},${BigInt(now)}) ON CONFLICT(userId) DO NOTHING`
   return socialJson({viewerId:owner,joined:true,suspended:false,rulesVersion})
  }
  if(!isMember)return fail('Join Global Chat first.',403)
  if(body.action==='report'){
   if(typeof body.messageId!=='string'||!/^[a-f0-9-]{36}$/.test(body.messageId)||typeof body.reason!=='string'||!reasons.includes(body.reason))return fail('Choose a report reason.',400)
   const found=await tx.$queryRaw<Array<{id:string}>>`SELECT m.id FROM AnuxeveGlobalMessage m WHERE m.id=${body.messageId} AND m.userId!=${owner} AND ${visible(owner)}`
   if(!found.length)return fail('Message unavailable.',404)
   const prior=await tx.$queryRaw<Array<{messageId:string}>>`SELECT messageId FROM AnuxeveGlobalReport WHERE reporterId=${owner} AND messageId=${body.messageId}`
   if(!prior.length){
    const count=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveGlobalReport WHERE reporterId=${owner} AND createdAtMs>${BigInt(now-3600000)}`
    if(Number(count[0]?.n)>=20)return fail('Report limit reached. Try later.',429)
    await tx.$executeRaw`INSERT INTO AnuxeveGlobalReport(messageId,reporterId,reason,createdAtMs) VALUES(${body.messageId},${owner},${body.reason},${BigInt(now)})`
   }
   return socialJson({viewerId:owner,reportedId:body.messageId})
  }
  if(body.action!=='send')return fail('Unsupported action.',400)
  if(isSuspended)return fail('Your Global Chat access is suspended.',403)
  const content=typeof body.content==='string'?body.content.trim():'',clientId=body.clientId
  if(!content||content.length>1000||typeof clientId!=='string'||!/^[a-zA-Z0-9_-]{16,128}$/.test(clientId))return fail('Enter 1–1000 characters.',400)
  const old=await tx.$queryRaw<Message[]>`SELECT m.id,m.userId,u.name,u.username,m.content,m.createdAtMs FROM AnuxeveGlobalMessage m
  JOIN User u ON u.id=m.userId WHERE m.userId=${owner} AND m.clientId=${clientId}`
  if(old[0]){
   if(old[0].content!==content)return fail('This send identity has already been used.',409)
   const hidden=await tx.$queryRaw<Array<{messageId:string}>>`SELECT messageId FROM AnuxeveGlobalHidden WHERE messageId=${old[0].id}`
   if(hidden.length)return fail('This message is no longer available.',410)
   return socialJson({viewerId:owner,message:projection(old[0]),clientId})
  }
  const count=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveGlobalMessage WHERE userId=${owner} AND createdAtMs>${BigInt(now-60000)}`
  if(Number(count[0]?.n)>=8)return fail('Slow down. Try again in a minute.',429)
  const user=await tx.user.findUniqueOrThrow({where:{id:owner},select:{name:true,username:true}})
  const message={id:randomUUID(),userId:owner,...user,content,createdAtMs:now}
  await tx.$executeRaw`INSERT INTO AnuxeveGlobalMessage(id,userId,clientId,content,createdAtMs) VALUES(${message.id},${owner},${clientId},${content},${BigInt(now)})`
  return socialJson({viewerId:owner,message:projection(message),clientId},201)
 },{isolationLevel:'Serializable'})
}
