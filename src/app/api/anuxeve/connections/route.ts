import { socialOwner, socialJson, connectionList } from '@/lib/anuxeve/connections'
export const dynamic = 'force-dynamic'
export async function GET(req: Request) {
  const owner = await socialOwner(req)
  if (typeof owner !== 'string') return owner
  const after = new URL(req.url).searchParams.get('after') ?? ''
  if (after.length > 128) return socialJson({error:'Invalid cursor.'},400)
  return connectionList(owner,after)
}
