import {db} from '@/lib/db'
import {bearerToken,hashSessionToken,parseLegacyTokenHashes,tokenAccepted} from '@/lib/session-token'
import {requireActionActor} from '@/lib/wallet-authorization'
import {protectedAccount} from '@/lib/anuxeve/auth-guard'
import {authJson,authError} from '@/lib/anuxeve/auth-service'
export const dynamic='force-dynamic'

async function handle(req:Request,revoke:boolean){
 try{
  const actor=await requireActionActor(req,'account security')
  if(actor instanceof Response)return authJson({error:'Sign in again.'},actor.status)
  const owner=actor.userId,token=bearerToken(req)
  if(!token)return authJson({error:'Sign in again.'},401)
  return await db.$transaction(async tx=>{
   if(!await protectedAccount(tx,owner))return authJson({error:'Protected account required.'},404)
   const user=await tx.user.findUnique({where:{id:owner},select:{sessionTokenHash:true,legacyTokenHashes:true}})
   // Re-check under the same transaction as revocation. An old credential
   // that lost a concurrent revocation must never regain authority.
   if(!user||!tokenAccepted(user,token))return authJson({error:'Sign in again.'},401)
   const hash=hashSessionToken(token)
   const others=new Set([user.sessionTokenHash,...parseLegacyTokenHashes(user.legacyTokenHashes)].filter(v=>v&&v!==hash))
   if(revoke){
    await tx.user.update({where:{id:owner},data:{sessionTokenHash:hash,legacyTokenHashes:null}})
   }
   return authJson({ownerId:owner,currentSession:true,otherSessions:revoke?0:others.size,revoked:revoke?others.size:0})
  },{isolationLevel:'Serializable'})
 }catch(error){return authError(error)}
}
export async function GET(req:Request){return handle(req,false)}
export async function POST(req:Request){
 let body:unknown
 try{body=await req.json()}catch{return authJson({error:'Invalid request.'},400)}
 if(!body||typeof body!=='object'||Array.isArray(body)||(body as Record<string,unknown>).action!=='revoke-others')
  return authJson({error:'Choose revoke-others.'},400)
 return handle(req,true)
}
