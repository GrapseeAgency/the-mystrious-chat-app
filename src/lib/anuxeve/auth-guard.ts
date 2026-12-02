import { db } from '@/lib/db'
import type { Prisma } from '../../../prisma/generated-client'

/** The legacy login guard is independent of feature flags. Disabling the
 * preview must never re-enable name-only credential issuance for its accounts. */
export async function protectedCredentialTable(client: Prisma.TransactionClient = db):Promise<boolean>{
  const result=await client.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveCredential'`
  return Number(result[0]?.n)===1
}
export async function protectedAccount(client:Prisma.TransactionClient,userId:string):Promise<boolean>{
  if(!await protectedCredentialTable(client))return false
  const rows=await client.$queryRaw<Array<{userId:string}>>`SELECT userId FROM AnuxeveCredential WHERE userId=${userId}`
  return rows.length===1
}
