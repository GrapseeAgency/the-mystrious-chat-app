import type { Prisma } from '../../../prisma/generated-client'
import { validTreeStyle,type TreeStyle } from './auth-crypto'
import { protectedCredentialTable } from './auth-guard'
type Tx=Prisma.TransactionClient
export type World={treeOverride:TreeStyle|null;music:'none'|'dawn'|'tide'|'starlight';musicVisibility:'private'|'connections';revision:number}
type Row=Omit<World,'revision'>&{revision:bigint|number}
export async function worldReady(tx:Tx){
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveProfileWorld'`
 return Number(rows[0]?.n)===1
}
export async function treeEntitlement(tx:Tx,owner:string,now=Date.now()){
 if(process.env.ANUXEVE_MEMBERSHIP_PREVIEW!=='1')return false
 const tables=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name IN ('AnuxeveMembershipGrant','AnuxeveMembershipRevocation')`
 if(Number(tables[0]?.n)!==2)return false
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveMembershipGrant g
 WHERE g.userId=${owner} AND g.kind IN ('pro','elite','legacy') AND g.issuedAtMs<=${BigInt(now)} AND (g.expiresAtMs IS NULL OR g.expiresAtMs>${BigInt(now)})
 AND NOT EXISTS(SELECT 1 FROM AnuxeveMembershipRevocation r WHERE r.grantId=g.id AND r.revokedAtMs<=${BigInt(now)})`
 return Number(rows[0]?.n)>0
}
export async function readWorld(tx:Tx,owner:string):Promise<World>{
 const rows=await tx.$queryRaw<Row[]>`SELECT treeOverride,music,musicVisibility,revision FROM AnuxeveProfileWorld WHERE userId=${owner}`
 const r=rows[0]
 return r?{...r,revision:Number(r.revision)}:{treeOverride:null,music:'none',musicVisibility:'private',revision:0}
}
export async function signupTree(tx:Tx,owner:string):Promise<TreeStyle>{
 if(!await protectedCredentialTable(tx))return 'oak'
 const style=(await tx.$queryRaw<Array<{treeStyle:string}>>`SELECT treeStyle FROM AnuxeveCredential WHERE userId=${owner}`)[0]?.treeStyle
 return validTreeStyle(style)?style:'oak'
}
export async function effectiveTree(tx:Tx,owner:string){
 if(await worldReady(tx)&&await treeEntitlement(tx,owner)){
  const value=await readWorld(tx,owner)
  if(validTreeStyle(value.treeOverride))return value.treeOverride
 }
 return signupTree(tx,owner)
}
