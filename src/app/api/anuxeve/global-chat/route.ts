import { globalRead,globalAction } from '@/lib/anuxeve/global-chat'
import { socialJson } from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
export async function GET(req:Request){
 try{return await globalRead(req)}catch{return socialJson({error:'Global Chat temporarily unavailable.'},503)}
}
export async function POST(req:Request){
 try{return await globalAction(req)}catch{return socialJson({error:'Action not confirmed. Refresh and retry.'},503)}
}
