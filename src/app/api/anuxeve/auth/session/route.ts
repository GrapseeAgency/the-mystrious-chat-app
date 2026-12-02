import { db } from '@/lib/db'
import { mapFullUser } from '@/lib/serializers'
import { requireActionActor } from '@/lib/wallet-authorization'
import { protectedAccount } from '@/lib/anuxeve/auth-guard'
import { authConfig,authJson,authError } from '@/lib/anuxeve/auth-service'
export const dynamic='force-dynamic'
export async function GET(req:Request){
  try{
    await authConfig()
    const actor=await requireActionActor(req,'protected account')
    if(actor instanceof Response)return authJson({error:'Sign in again.'},actor.status)
    if(!await protectedAccount(db,actor.userId))return authJson({error:'Sign in with a protected account.'},403)
    const user=await db.user.findUnique({where:{id:actor.userId}})
    if(!user)return authJson({error:'Account unavailable.'},404)
    return authJson({user:mapFullUser(user)})
  }catch(error){return authError(error)}
}
