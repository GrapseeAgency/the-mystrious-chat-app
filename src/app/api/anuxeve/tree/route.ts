import { socialOwner, livingTree } from '@/lib/anuxeve/connections'
export const dynamic = 'force-dynamic'
export async function GET(req:Request) {
  const owner = await socialOwner(req)
  if (typeof owner !== 'string') return owner
  return livingTree(owner)
}
