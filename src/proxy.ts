// Session-token optional-verify proxy - Wave 8 (spec §3.11
// A-2: "server verifies (middleware, optional-verify during
// migration so web keeps working)").
//
// Semantics (binding):
//   • NO Authorization header  → pass through untouched. Web and
//     pre-token clients keep working (the migration window).
//   • Authorization: Bearer <token> → the token must hash-match a
//     stored User.sessionTokenHash, else 401. This is what makes a
//     native token a real credential: stale/rotated/forged tokens
//     fail closed for the clients that present them.
//   • /api/internal/* stays excluded - those routes are already
//     guarded by the shared x-pulse-key, and the socket relay calls
//     /api/internal/verify WITHOUT a user Bearer by design.
import { NextResponse, type NextRequest } from 'next/server'
import { db } from '@/lib/db'
import { bearerToken, hashSessionToken } from '@/lib/session-token'
import { protectedAccount } from '@/lib/anuxeve/auth-guard'

export const config = {
  matcher: ['/api/:path*'],
}

export default async function proxy(req: NextRequest) {
  const path = req.nextUrl.pathname
  if (path.startsWith('/api/internal')) {
    return NextResponse.next()
  }

  const token = bearerToken(req as unknown as Request)
  const strict = process.env.ANUXEVE_AUTH_PREVIEW === '1'
  const publicAuth = path === '/api/anuxeve/auth/status' ||
    ['/api/anuxeve/auth/signup-start','/api/anuxeve/auth/signup-verify','/api/anuxeve/auth/login','/api/anuxeve/auth/reset-start','/api/anuxeve/auth/reset-verify'].includes(path)
  // Authentication entry points must not inherit a stale browser credential.
  if (publicAuth) return NextResponse.next()
  if (!token) {
    if (strict && path !== '/api/health' && path !== '/api/push/vapid-public' &&
      !path.startsWith('/api/uploads/')) {
      return NextResponse.json({error:'Sign in to continue.'},{status:401})
    }
    // Existing media clients use image/video URLs without Authorization.
    // This migration exception is NOT private-media authorization.
    return NextResponse.next()
  }

  // R52 - acceptance spans the primary hash AND the grace list, so a
  // second device's reclaim no longer invalidates this session.
  const hash = hashSessionToken(token)
  const user = await db.user.findFirst({
    where: {
      OR: [
        { sessionTokenHash: hash },
        { legacyTokenHashes: { contains: JSON.stringify([hash]).slice(1, -1) } },
      ],
    },
    select: { id: true },
  })
  if (!user || (strict && !await protectedAccount(db,user.id))) {
    return NextResponse.json({ error: 'Session token is invalid or has been rotated. Log in again.' }, { status: 401 })
  }
  return NextResponse.next()
}
