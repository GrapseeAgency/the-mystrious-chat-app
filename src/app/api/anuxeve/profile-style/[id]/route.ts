import { getProfileStyle,updateProfileStyle } from '@/lib/anuxeve/profile-style'
import { socialJson } from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
type Ctx={params:Promise<{id:string}>}
export async function GET(req:Request,{params}:Ctx){
  try{return await getProfileStyle(req,(await params).id)}
  catch{return socialJson({error:'Profile style temporarily unavailable.'},503)}
}
export async function POST(req:Request,{params}:Ctx){
  try{return await updateProfileStyle(req,(await params).id)}
  catch{return socialJson({error:'Profile style not confirmed. Refresh and retry.'},503)}
}
