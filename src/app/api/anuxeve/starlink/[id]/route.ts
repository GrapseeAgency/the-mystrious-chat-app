import { readStarlink, changeStarlink, starlinkOwner } from '@/lib/anuxeve/starlink'
import { storyJson } from '@/lib/story-access'
import { safeJson } from '@/lib/serializers'
export const dynamic='force-dynamic'
type Ctx={params:Promise<{id:string}>}
export async function GET(req:Request,{params}:Ctx){
  try{
    const owner=await starlinkOwner(req)
    if(typeof owner!=='string')return owner
    return await readStarlink(owner,(await params).id)
  }catch{return storyJson({error:'Starlink is temporarily unavailable.'},{status:503})}
}
export async function POST(req:Request,{params}:Ctx){
  try{
    const owner=await starlinkOwner(req)
    if(typeof owner!=='string')return owner
    return await changeStarlink(owner,(await params).id,await safeJson(req))
  }catch{return storyJson({error:'Link was not confirmed. Refresh and try again.'},{status:503})}
}
