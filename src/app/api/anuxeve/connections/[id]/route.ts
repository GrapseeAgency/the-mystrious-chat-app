import { socialOwner, socialJson, connectionPair, connectionError } from '@/lib/anuxeve/connections'
import { isConnectionAction } from '@/lib/anuxeve/connection-state'
import { safeJson } from '@/lib/serializers'

export const dynamic = 'force-dynamic'
type Ctx = {params:Promise<{id:string}>}

async function act(req: Request, ctx: Ctx, write: boolean) {
  const owner = await socialOwner(req)
  if (typeof owner !== 'string') return owner
  const {id} = await ctx.params
  if (!id || id.length>128 || id===owner) return socialJson({error:'Choose a different account.'},400)
  try {
    if (!write) return await connectionPair(owner,id)
    const body = await safeJson(req)
    if (!isConnectionAction(body.action) || typeof body.revision !== 'number' || !Number.isSafeInteger(body.revision) || body.revision<0)
      return socialJson({error:'Valid action and current revision required.'},400)
    return await connectionPair(owner,id,body.action,body.revision)
  } catch(error) { return connectionError(error) }
}
export function GET(req:Request,ctx:Ctx){return act(req,ctx,false)}
export function POST(req:Request,ctx:Ctx){return act(req,ctx,true)}
