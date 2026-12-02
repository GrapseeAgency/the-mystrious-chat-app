// /api/internal/verify - session-token check for the pulse-socket
// mini service (Wave 8, spec §3.11 A-2). The socket relay has NO
// database access, so it calls THIS endpoint (shared-key guarded,
// same pattern as /api/internal/privacy) when a join carries a
// token. Joins WITHOUT a token stay accepted during the migration
// window (optional-verify so web keeps working); a PRESENT token
// must match the stored hash or the join is refused.
//
// Contract:
//   GET ?userId=<id>&token=<raw>   [x-pulse-key header required]
//     → 200 { valid: boolean }
//
// Response is a boolean only - never reveals which part failed.
import { NextResponse } from 'next/server'
import { db } from '@/lib/db'
import { tokenAccepted } from '@/lib/session-token'
import { protectedAccount } from '@/lib/anuxeve/auth-guard'

export const dynamic = 'force-dynamic'

function authorized(req: Request): boolean {
  // Fail-closed: no default secret. CRON_SECRET must be set in the environment;
  // an unset/empty secret refuses every request (audit finding S5).
  const expected = process.env.CRON_SECRET
  if (!expected) return false
  return req.headers.get('x-pulse-key') === expected
}

export async function GET(req: Request) {
  if (!authorized(req)) {
    return NextResponse.json({ error: 'Unauthorized.' }, { status: 401 })
  }

  const url = new URL(req.url)
  const userId = (url.searchParams.get('userId') || '').trim()
  const token = (url.searchParams.get('token') || '').trim()
  if (!userId || !token) {
    return NextResponse.json({ valid: false })
  }

  const user = await db.user.findUnique({
    where: { id: userId },
    select: { sessionTokenHash: true, legacyTokenHashes: true },
  })
  // R52 - the presented token may match the primary hash OR any
  // grace-listed previous hash (concurrent-device reclaim support).
  // No stored hash at all (pre-token identity) → invalid.
  const valid = process.env.ANUXEVE_AUTH_PREVIEW !== '1' && tokenAccepted(user, token)
  return NextResponse.json({ valid })
}


/** Strict admission uses a body rather than putting credentials in access logs.
 * No tokenless joins in protected mode, even for pre-existing legacy users. */
export async function POST(req:Request){
  if(!authorized(req))return NextResponse.json({error:'Unauthorized.'},{status:401})
  const headers={'Cache-Control':'no-store'}
  const strict=process.env.ANUXEVE_AUTH_PREVIEW==='1'
  let body:unknown
  try{body=await req.json()}catch{return NextResponse.json({valid:false,strict},{status:400,headers})}
  if(!body||typeof body!=='object'||Array.isArray(body))return NextResponse.json({valid:false,strict},{status:400,headers})
  const {userId,token}=body as Record<string,unknown>
  if(typeof userId!=='string'||!userId||userId.length>64||typeof token!=='string'||!token||token.length>256)
    return NextResponse.json({valid:false,strict},{headers})
  const user=await db.user.findUnique({where:{id:userId},select:{sessionTokenHash:true,legacyTokenHashes:true,serviceKey:true}})
  const valid=!!user&&!user.serviceKey&&tokenAccepted(user,token)&&(!strict||await protectedAccount(db,userId))
  return NextResponse.json({valid,strict},{headers})
}
