import {db} from '@/lib/db'
import {requireActionActor} from '@/lib/wallet-authorization'
import {protectedAccount} from '@/lib/anuxeve/auth-guard'
import {uploadQuota} from '@/lib/anuxeve/upload-quota'
import {socialJson} from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
export async function GET(req:Request){
 const actor=await requireActionActor(req,'upload allowance')
 if(actor instanceof Response)return actor
 if(!await protectedAccount(db,actor.userId))return socialJson({error:'Protected account required.'},404)
 try{return socialJson(await db.$transaction(tx=>uploadQuota(tx,actor.userId),{isolationLevel:'Serializable'}))}
 catch{return socialJson({error:'Upload allowance unavailable.'},503)}
}
