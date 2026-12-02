import type {Prisma,PrismaClient} from '../../../prisma/generated-client'
import {UploadOperationError,type UploadOperation} from '@/lib/upload-operation'
import {activeMembership,membershipSchemaReady} from './membership'
import {isRetiredMedia} from './retired-media'
type Tx=Prisma.TransactionClient
export const BASIC_DAILY_BYTES=100_000_000
const day=(now:number)=>new Date(now).toISOString().slice(0,10)
async function ready(tx:Tx){
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveUploadLedger'`
 return Number(rows[0]?.n)===1
}
export async function protectedUploadExists(tx:Tx,name:string){
 if(!await ready(tx))return false
 const rows=await tx.$queryRaw<Array<{name:string}>>`SELECT name FROM AnuxeveUploadLedger WHERE name=${name}`
 return rows.length===1
}
export async function uploadQuota(tx:Tx,owner:string,now=Date.now()){
 if(!await ready(tx))throw new UploadOperationError(503,'Upload accounting migration required.','3')
 const tier=process.env.ANUXEVE_MEMBERSHIP_PREVIEW==='1'&&await membershipSchemaReady(tx)?(await activeMembership(tx,owner,now)).tier:'basic'
 const utcDay=day(now)
 const rows=await tx.$queryRaw<Array<{n:bigint|null}>>`SELECT SUM(sizeBytes) AS n FROM AnuxeveUploadLedger WHERE userId=${owner} AND dayUtc=${utcDay}`
 const usedBytes=Number(rows[0]?.n??0),limitBytes=tier==='basic'?BASIC_DAILY_BYTES:null
 return {ownerId:owner,tier,utcDay,usedBytes,limitBytes,remainingBytes:limitBytes===null?null:Math.max(0,limitBytes-usedBytes),resetsAt:new Date(Date.parse(utcDay+'T00:00:00Z')+86400000).toISOString()}
}
export async function commitProtectedUpload(db:PrismaClient,owner:string,op:UploadOperation|null,name:string,size:number,store:(tx:Tx)=>Promise<void>){
 if(!Number.isSafeInteger(size)||size<=0)throw new UploadOperationError(400,'Invalid upload size.')
 return db.$transaction(async tx=>{
  const quota=await uploadQuota(tx,owner)
  if(op){
   const rows=await tx.$queryRaw<Array<{name:string;contentHash:string}>>`SELECT name,contentHash FROM AnuxeveUploadLedger WHERE userId=${owner} AND clientKey=${op.clientKey}`
   const previous=rows[0]
   if(previous){
    if(previous.contentHash!==op.contentHash)throw new UploadOperationError(409,'Upload identity already used for different bytes.')
    if(await isRetiredMedia(previous.name,tx)||!await tx.uploadedFile.findUnique({where:{name:previous.name},select:{name:true}}))throw new UploadOperationError(410,'Upload retired. Select the file again.')
    return previous.name
   }
  }
  if(quota.remainingBytes!==null&&size>quota.remainingBytes)throw new UploadOperationError(429,'Basic daily upload allowance exhausted. Resets at midnight UTC.',String(Math.max(1,Math.ceil((Date.parse(quota.resetsAt)-Date.now())/1000))))
  await store(tx)
  await tx.$executeRaw`INSERT INTO AnuxeveUploadLedger(name,userId,clientKey,contentHash,dayUtc,sizeBytes,createdAtMs) VALUES(${name},${owner},${op?.clientKey??null},${op?.contentHash??null},${quota.utcDay},${size},${BigInt(Date.now())})`
  return name
 },{isolationLevel:'Serializable'})
}
