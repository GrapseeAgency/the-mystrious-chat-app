import {getWorld,saveWorld} from '@/lib/anuxeve/profile-world'
import {socialJson} from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
type Context={params:Promise<{id:string}>}
export async function GET(req:Request,{params}:Context){try{return await getWorld(req,(await params).id)}catch{return socialJson({error:'Profile world unavailable.'},503)}}
export async function POST(req:Request,{params}:Context){try{return await saveWorld(req,(await params).id)}catch{return socialJson({error:'Profile world not confirmed.'},503)}}
