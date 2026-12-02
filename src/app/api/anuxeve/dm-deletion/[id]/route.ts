import { deletionStatus,deleteDM } from '@/lib/anuxeve/dm-deletion'
import { socialJson } from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
type Ctx={params:Promise<{id:string}>}
export async function GET(req:Request,{params}:Ctx){
  try{return await deletionStatus(req,(await params).id)}
  catch{return socialJson({error:'Deletion status temporarily unavailable.'},503)}
}
export async function POST(req:Request,{params}:Ctx){
  try{return await deleteDM(req,(await params).id)}
  catch{return socialJson({error:'Deletion was not confirmed. Check the current status before retrying.'},503)}
}
