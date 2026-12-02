import { db } from '@/lib/db'
import { protectedCredentialTable } from './auth-guard'
import { validTreeStyle } from './auth-crypto'
import { Prisma } from '../../../prisma/generated-client'
import { requireActionOwner } from '@/lib/wallet-authorization'
import { canonicalPair, ConnectionConflict, type ConnectionAction, type ConnectionRow, transitionConnection, viewConnection, growthStage } from './connection-state'

const empty: ConnectionRow = {state:'none',requesterId:null,revision:0}
type RawConnectionRow = Omit<ConnectionRow,'revision'> & {revision:number|bigint}
function normalizeRow(row: RawConnectionRow): ConnectionRow {
  const revision = Number(row.revision)
  if (!Number.isSafeInteger(revision) || revision<0) throw new ConnectionConflict('Invalid connection revision.')
  return {...row,revision}
}
type Tx = Prisma.TransactionClient
export function socialJson(body: unknown, status = 200) {
  return Response.json(body,{status,headers:{'Cache-Control':'private, no-store',Vary:'Authorization'}})
}

export async function socialOwner(req: Request): Promise<string | Response> {
  // The old name-only login is not a production authentication boundary.
  // Enable only for isolated test accounts until Anuxeve secure auth is live.
  if (process.env.ANUXEVE_SOCIAL_PREVIEW !== '1') return socialJson({error:'Social preview is not enabled.'},404)
  const owner = new URL(req.url).searchParams.get('ownerId') ?? ''
  if (!owner || owner.length > 128) return socialJson({error:'Account required.'},400)
  const denied = await requireActionOwner(req,owner,'Anuxeve social')
  if (denied) return socialJson({error:'Account session required.'},denied.status)
  const user = await db.user.findUnique({where:{id:owner},select:{serviceKey:true}})
  if (!user || user.serviceKey) return socialJson({error:'Account unavailable.'},404)
  const schema = await db.$queryRaw<Array<{n: bigint}>>`
    SELECT COUNT(*) AS n FROM sqlite_master WHERE
    (type='table' AND name='AnuxeveConnection') OR
    (type='trigger' AND name IN ('anuxeve_connection_block_insert','anuxeve_connection_block_update','anuxeve_connection_guard_insert','anuxeve_connection_guard_update'))`
  if (Number(schema[0]?.n) !== 5) return socialJson({error:'Social migration is required.'},503)
  return owner
}

function unblocked(actor: string, peer: Prisma.Sql) {
  return Prisma.sql`NOT EXISTS (SELECT 1 FROM UserBlock b WHERE
    (b.blockerId=${actor} AND b.blockedId=${peer}) OR
    (b.blockerId=${peer} AND b.blockedId=${actor}))`
}

async function pairRow(tx: Tx, actor: string, peer: string) {
  const [low,high] = canonicalPair(actor,peer)
  const allowed = await tx.$queryRaw<Array<{id:string}>>`
    SELECT u.id FROM User u WHERE u.id=${peer} AND u.serviceKey IS NULL AND ${unblocked(actor,Prisma.sql`u.id`)}`
  if (!allowed.length) return null
  const rows = await tx.$queryRaw<RawConnectionRow[]>`
    SELECT state,requesterId,revision FROM AnuxeveConnection WHERE lowId=${low} AND highId=${high}`
  return {low,high,row:rows[0] ? normalizeRow(rows[0]) : empty}
}

export async function connectionPair(actor: string, peer: string, action?: ConnectionAction, revision?: number) {
  return db.$transaction(async tx => {
    const current = await pairRow(tx,actor,peer)
    if (!current) return socialJson({error:'Connection unavailable.'},404)
    let row = current.row
    if (action) {
      row = transitionConnection(row,actor,action,revision ?? -1)
      const changed = await tx.$executeRaw`
        INSERT INTO AnuxeveConnection (lowId,highId,state,requesterId,revision,updatedAtMs)
        VALUES (${current.low},${current.high},${row.state},${row.requesterId},${row.revision},${BigInt(Date.now())})
        ON CONFLICT(lowId,highId) DO UPDATE SET state=excluded.state,requesterId=excluded.requesterId,
        revision=excluded.revision,updatedAtMs=excluded.updatedAtMs
        WHERE AnuxeveConnection.revision=${revision}`
      if (changed !== 1) throw new ConnectionConflict('Connection changed. Refresh and try again.')
    }
    return socialJson({ownerId:actor,peerId:peer,state:viewConnection(row,actor),revision:row.revision})
  },{isolationLevel:'Serializable'})
}

export async function connectionList(actor: string, after: string) {
  const rows = await db.$queryRaw<Array<RawConnectionRow & {peerId:string;name:string;username:string|null}>>`
    SELECT c.state,c.requesterId,c.revision,u.id AS peerId,u.name,u.username
    FROM AnuxeveConnection c JOIN User u ON u.id=CASE WHEN c.lowId=${actor} THEN c.highId ELSE c.lowId END
    WHERE (c.lowId=${actor} OR c.highId=${actor}) AND c.state!='none' AND u.id>${after}
      AND u.serviceKey IS NULL AND ${unblocked(actor,Prisma.sql`u.id`)}
    ORDER BY u.id ASC LIMIT 51`
  return socialJson({ownerId:actor,connections:rows.slice(0,50).map(r=>({peerId:r.peerId,name:r.name,username:r.username,state:viewConnection(normalizeRow(r),actor),revision:normalizeRow(r).revision})),
    nextCursor:rows.length>50?rows[49].peerId:null})
}

export async function livingTree(actor: string) {
  const now = Date.now()
  const since = new Date(now - 7*86400000)
  return db.$transaction(async tx => {
    const [messages,stories,friends] = await Promise.all([
      tx.message.count({where:{senderId:actor,createdAt:{gte:since},deletedAt:null,OR:[{expiresAt:null},{expiresAt:{gt:new Date(now)}}]}}),
      tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM StatusStory WHERE userId=${actor} AND expiresAt>${BigInt(now)}`,
      tx.$queryRaw<Array<{n:bigint}>>`
        SELECT COUNT(*) AS n FROM AnuxeveConnection c JOIN User u ON u.id=CASE WHEN c.lowId=${actor} THEN c.highId ELSE c.lowId END
        WHERE (c.lowId=${actor} OR c.highId=${actor}) AND c.state='accepted'
          AND u.serviceKey IS NULL AND ${unblocked(actor,Prisma.sql`u.id`)}`
    ])
    const flowerCount = Number(stories[0]?.n ?? 0)
    const friendCount = Number(friends[0]?.n ?? 0)
    // Only the owner can fetch this aggregate. Select the style alone, not
    // private credential data. Old social-only preview databases use oak.
    const chosen = await protectedCredentialTable(tx)
      ? (await tx.$queryRaw<Array<{treeStyle:string}>>`SELECT treeStyle FROM AnuxeveCredential WHERE userId=${actor}`)[0]?.treeStyle
      : undefined
    const treeStyle = validTreeStyle(chosen) ? chosen : 'oak'
    return socialJson({ownerId:actor,treeStyle,stage:growthStage(messages,flowerCount,friendCount),
      blossoms:Math.min(8,flowerCount),birds:Math.min(6,friendCount),friends:friendCount,
      stories:flowerCount,recentMessages:messages})
  },{isolationLevel:'Serializable'})
}

export function connectionError(error: unknown) {
  if (error instanceof ConnectionConflict) return socialJson({error:error.message},409)
  if (['P1008','P2002','P2028','P2034','P2010'].includes((error as {code?:string})?.code ?? ''))
    return socialJson({error:'Connection unavailable or changed. Refresh and try again.'},409)
  throw error
}
