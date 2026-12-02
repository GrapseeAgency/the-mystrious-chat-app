import { membershipOwner,readMembership } from '@/lib/anuxeve/membership'
import { socialJson } from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
export async function GET(req:Request,{params}:{params:Promise<{id:string}>}){
 try{
  const owner=await membershipOwner(req)
  if(typeof owner!=='string')return owner
  return await readMembership(owner,(await params).id)
 }catch{return socialJson({error:'Membership temporarily unavailable.'},503)}
}
