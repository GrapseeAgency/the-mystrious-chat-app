import { db } from '@/lib/db'
import type { Prisma } from '../../../prisma/generated-client'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from './auth-guard'
import { socialJson } from './connections'
import { notifySocket,safeJson } from '@/lib/serializers'

type Tx=Prisma.TransactionClient
type Retired={conversationId:string;lowId:string;highId:string;actorId:string;deletedAtMs:bigint|number}
type Eligibility={eligible:boolean;reason:string|null}
const invalid=(error:string,status:number)=>socialJson({error},status)
const deletionEnabled=()=>process.env.ANUXEVE_AUTH_PREVIEW==='1'&&process.env.ANUXEVE_DM_DELETE_PREVIEW==='1'
async function actor(req:Request,write=false):Promise<string|Response>{
  if(write&&!deletionEnabled())return invalid('Bilateral deletion preview is disabled.',404)
  // Turning off new deletions must not hide already committed revocations.
  if(!deletionEnabled()){
    const tables=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveDeletedDM'`
    if(Number(tables[0]?.n)!==1)return invalid('Bilateral deletion preview is disabled.',404)
  }
  const owner=await requireActionActor(req,'bilateral deletion')
  if(owner instanceof Response)return invalid('Account session required.',owner.status)
  if(!await protectedAccount(db,owner.userId))return invalid('A protected account is required.',403)
  const schema=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE
    (type='table' AND name='AnuxeveDeletedDM') OR (type='trigger' AND name='anuxeve_deleted_dm_no_reuse')`
  return Number(schema[0]?.n)===2?owner.userId:invalid('Deletion migration is required.',503)
}
async function retired(tx:Tx,id:string):Promise<Retired|undefined>{
  return (await tx.$queryRaw<Retired[]>`SELECT conversationId,lowId,highId,actorId,deletedAtMs FROM AnuxeveDeletedDM WHERE conversationId=${id}`)[0]
}
function retirementView(row:Retired,owner:string){
  if(owner!==row.lowId&&owner!==row.highId)return invalid('Conversation not found.',404)
  return socialJson({viewerId:owner,conversationId:row.conversationId,state:'deleted',deletedAt:new Date(Number(row.deletedAtMs)).toISOString()})
}
async function room(tx:Tx,id:string,owner:string){
  return tx.conversation.findFirst({where:{id,participants:{some:{userId:owner}}},
    select:{id:true,isGroup:true,isSelf:true,appKey:true,updatedAt:true,metadataRev:true,
      participants:{select:{userId:true,user:{select:{serviceKey:true}}}}}})
}
type Room=NonNullable<Awaited<ReturnType<typeof room>>>
async function eligibility(tx:Tx,row:Room):Promise<Eligibility>{
  if(row.isGroup||row.isSelf||row.appKey||row.participants.length!==2||row.participants.some(p=>p.user.serviceKey))
    return {eligible:false,reason:'Only ordinary two-person chats are supported.'}
  for(const p of row.participants){
    if(!await protectedAccount(tx,p.userId))return {eligible:false,reason:'Both participants must have protected accounts.'}
  }
  // Never cascade-delete a monetary carrier or its settlement audit history.
  if(await tx.redPacket.count({where:{message:{conversationId:row.id}}}))
    return {eligible:false,reason:'Chats with financial history cannot be deleted in this preview.'}
  // The legacy headerless media bridge is not a revocable asset capability.
  // Do not promise bilateral media revocation until that bridge is retired.
  if(await tx.message.count({where:{conversationId:row.id,OR:[{imagePath:{not:null}},{audioPath:{not:null}},{filePath:{not:null}}]}}))
    return {eligible:false,reason:'Chats containing attachments require the private-media upgrade.'}
  return {eligible:true,reason:null}
}
export async function deletionStatus(req:Request,id:string){
  const owner=await actor(req)
  if(typeof owner!=='string')return owner
  return db.$transaction(async tx=>{
    const prior=await retired(tx,id)
    if(prior)return retirementView(prior,owner)
    if(!deletionEnabled())return invalid('Bilateral deletion preview is disabled.',404)
    const current=await room(tx,id,owner)
    if(!current)return invalid('Conversation not found.',404)
    return socialJson({viewerId:owner,conversationId:id,state:'active',updatedAt:current.updatedAt.toISOString(),
      metadataRev:current.metadataRev,...await eligibility(tx,current)})
  },{isolationLevel:'Serializable'})
}
export async function deleteDM(req:Request,id:string){
  const owner=await actor(req,true)
  if(typeof owner!=='string')return owner
  const body=await safeJson(req)
  if(body.confirm!=='delete-for-both'||typeof body.updatedAt!=='string'||!Number.isFinite(Date.parse(body.updatedAt))||
    typeof body.metadataRev!=='number'||!Number.isSafeInteger(body.metadataRev)||body.metadataRev<0)
    return invalid('Explicit confirmation and a current conversation snapshot are required.',400)
  const outcome=await db.$transaction(async tx=>{
    const prior=await retired(tx,id)
    if(prior)return {response:retirementView(prior,owner),recipients:[] as string[]}
    const current=await room(tx,id,owner)
    if(!current)return {response:invalid('Conversation not found.',404),recipients:[] as string[]}
    const allowed=await eligibility(tx,current)
    if(!allowed.eligible)return {response:invalid(allowed.reason??'Deletion unavailable.',409),recipients:[] as string[]}
    if(current.updatedAt.toISOString()!==body.updatedAt||current.metadataRev!==body.metadataRev)
      return {response:invalid('The conversation changed. Review it before confirming deletion again.',409),recipients:[] as string[]}
    const [low,high]=current.participants.map(p=>p.userId).sort()
    const now=Date.now()
    await tx.$executeRaw`INSERT INTO AnuxeveDeletedDM(conversationId,lowId,highId,actorId,deletedAtMs)
      VALUES(${id},${low},${high},${owner},${BigInt(now)})`
    const result=await tx.conversation.deleteMany({where:{id,isGroup:false,isSelf:false,updatedAt:current.updatedAt,metadataRev:current.metadataRev}})
    if(result.count!==1)throw Error('Conversation changed during deletion')
    return {response:retirementView({conversationId:id,lowId:low,highId:high,actorId:owner,deletedAtMs:now},owner),recipients:[low,high]}
  },{isolationLevel:'Serializable'})
  // Notification failure never changes a committed deletion receipt.
  if(outcome.recipients.length){
    await notifySocket('conversation:updated',outcome.recipients,{type:'conversation:updated',conversationId:id,recipientIds:outcome.recipients,removed:true})
    await Promise.all(outcome.recipients.map(userId=>notifySocket('private-feeds:changed',[userId],{userId})))
  }
  return outcome.response
}

/** Account-only, immutable retirement feed. A bounded lexicographic scan can
 * restart from the beginning; a newly inserted ID behind a cursor is picked
 * up on the next sweep. Never use wall-clock time as a lossless watermark. */
export async function deletionReceipts(req:Request){
  const owner=await actor(req)
  if(typeof owner!=='string')return owner
  const after=new URL(req.url).searchParams.get('after')??''
  if(after&&!/^[A-Za-z0-9_-]{1,128}$/.test(after))return invalid('Invalid retirement cursor.',400)
  const rows=await db.$queryRaw<Retired[]>`SELECT conversationId,lowId,highId,actorId,deletedAtMs FROM AnuxeveDeletedDM
    WHERE (lowId=${owner} OR highId=${owner}) AND conversationId>${after}
    ORDER BY conversationId LIMIT 101`
  const page=rows.slice(0,100)
  return socialJson({viewerId:owner,receipts:page.map(row=>({viewerId:owner,conversationId:row.conversationId,state:'deleted',
    deletedAt:new Date(Number(row.deletedAtMs)).toISOString()})),nextCursor:rows.length>100?page[page.length-1].conversationId:null})
}
