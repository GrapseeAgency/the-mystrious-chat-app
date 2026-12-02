import { deletionReceipts } from '@/lib/anuxeve/dm-deletion'
import { socialJson } from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
export async function GET(req:Request){
  try{return await deletionReceipts(req)}
  catch{return socialJson({error:'Retirement receipts temporarily unavailable.'},503)}
}
