import { socialOwner, socialJson, connectionList } from '@/lib/anuxeve/connections'
export const dynamic = 'force-dynamic'
export async function GET(req: Request) {
  const owner = await socialOwner(req)
  if (typeof owner !== 'string') return owner
  const params=new URL(req.url).searchParams
  const after = params.get('after') ?? ''
  const filter=params.get('filter')??'all'
  if (after.length > 128 || !['all','incoming'].includes(filter)) return socialJson({error:'Invalid connection page.'},400)
  return connectionList(owner,after,filter==='incoming')
}
