import { db } from '@/lib/db'
import type { Prisma } from '../../../prisma/generated-client'
type Tx=Prisma.TransactionClient
const filename=/^[A-Za-z0-9-]+\.(jpg|jpeg|png|webp|webm|mp3|ogg|wav|m4a|aac|pdf|txt|csv|zip)$/
export async function retiredMediaTable(tx:Tx=db):Promise<boolean>{
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveRetiredMedia'`
 return Number(rows[0]?.n)===1
}
export async function isRetiredMedia(name:string,tx:Tx=db):Promise<boolean>{
 if(!await retiredMediaTable(tx))return false
 const rows=await tx.$queryRaw<Array<{name:string}>>`SELECT name FROM AnuxeveRetiredMedia WHERE name=${name}`
 return rows.length>0
}
async function sharedOutside(tx:Tx,room:string,name:string):Promise<boolean>{
 // Match raw filenames and historical path forms. Refuse ambiguous matches;
 // never revoke a file still used by an independent surviving resource.
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`
 SELECT (
 EXISTS(SELECT 1 FROM Message WHERE conversationId<>${room} AND
   (substr(imagePath,-length(${name}))=${name} OR substr(audioPath,-length(${name}))=${name} OR substr(filePath,-length(${name}))=${name}))
 OR EXISTS(SELECT 1 FROM User WHERE substr(avatar,-length(${name}))=${name} OR substr(coverImage,-length(${name}))=${name})
 OR EXISTS(SELECT 1 FROM Conversation WHERE id<>${room} AND substr(photo,-length(${name}))=${name})
 OR EXISTS(SELECT 1 FROM StatusStory WHERE substr(imagePath,-length(${name}))=${name})
 OR EXISTS(SELECT 1 FROM LinkPreview WHERE substr(imageUrl,-length(${name}))=${name})
 ) AS n`
 return Number(rows[0]?.n)!==0
}
export async function retirementMediaPlan(tx:Tx,room:string):Promise<{names:string[];reason:string|null}>{
 const rows=await tx.$queryRaw<Array<{name:string}>>`
 SELECT imagePath AS name FROM Message WHERE conversationId=${room} AND imagePath IS NOT NULL
 UNION SELECT audioPath FROM Message WHERE conversationId=${room} AND audioPath IS NOT NULL
 UNION SELECT filePath FROM Message WHERE conversationId=${room} AND filePath IS NOT NULL
 UNION SELECT photo FROM Conversation WHERE id=${room} AND photo IS NOT NULL LIMIT 501`
 if(rows.length===0)return {names:[],reason:null}
 if(!await retiredMediaTable(tx))return {names:[],reason:'Attachment retirement migration is required.'}
 if(rows.length>500)return {names:[],reason:'This chat exceeds the preview attachment retirement limit.'}
 const names:string[]=[]
 for(const {name} of rows){
  if(!filename.test(name))return {names:[],reason:'This chat contains an unsupported legacy attachment reference.'}
  if(await sharedOutside(tx,room,name))return {names:[],reason:'An attachment is also used outside this chat. Shared attachment deletion is not supported in this preview.'}
  names.push(name)
 }
 return {names,reason:null}
}
export async function retireMedia(tx:Tx,room:string,names:string[],at:number){
 for(const name of names){
  await tx.$executeRaw`INSERT INTO AnuxeveRetiredMedia(name,conversationId,retiredAtMs) VALUES(${name},${room},${BigInt(at)}) ON CONFLICT(name) DO NOTHING`
 }
 // Bytes are retained for a separately audited garbage collector. Access is
 // revoked at both disk and database serving paths by the permanent marker.
}
