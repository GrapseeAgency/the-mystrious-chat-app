import { discoveryOwner,discoveryJson,readDiscovery,saveDiscovery,discover } from '@/lib/anuxeve/discovery'
import { safeJson } from '@/lib/serializers'
export const dynamic='force-dynamic'
export async function GET(req:Request){
  try{
    const owner=await discoveryOwner(req)
    if(owner instanceof Response)return owner
    const url=new URL(req.url)
    return url.searchParams.has('scope')?await discover(owner,url):await readDiscovery(owner)
  }catch{return discoveryJson({error:'Discovery is temporarily unavailable.'},503)}
}
export async function POST(req:Request){
  try{
    const owner=await discoveryOwner(req)
    if(owner instanceof Response)return owner
    return await saveDiscovery(owner,await safeJson(req))
  }catch{return discoveryJson({error:'Discovery settings could not be saved. Refresh and try again.'},503)}
}
