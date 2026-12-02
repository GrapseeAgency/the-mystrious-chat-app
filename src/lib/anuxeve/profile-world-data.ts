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

export const sceneThemes=['classic','forest','ocean','city'] as const
export type SceneTheme=typeof sceneThemes[number]
export type SceneSettings={theme:SceneTheme;visibility:'private'|'connections'}
export function validScene(value:unknown):value is SceneSettings{
 if(!value||typeof value!=='object'||Array.isArray(value))return false
 const v=value as Record<string,unknown>
 return typeof v.theme==='string'&&(sceneThemes as readonly string[]).includes(v.theme)&&(v.visibility==='private'||v.visibility==='connections')
}
export async function sceneReady(tx:Tx){
 const rows=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name='AnuxeveProfileScene'`
 return Number(rows[0]?.n)===1
}
export async function readScene(tx:Tx,owner:string):Promise<SceneSettings|null>{
 if(!await sceneReady(tx))return null
 const rows=await tx.$queryRaw<SceneSettings[]>`SELECT theme,visibility FROM AnuxeveProfileScene WHERE userId=${owner}`
 if(!rows.length)return {theme:'classic',visibility:'private'}
 if(!validScene(rows[0]))throw Error('Invalid scene settings')
 return rows[0]
}
export async function saveScene(tx:Tx,owner:string,scene:SceneSettings){
 await tx.$executeRaw`INSERT INTO AnuxeveProfileScene(userId,theme,visibility) VALUES(${owner},${scene.theme},${scene.visibility})
 ON CONFLICT(userId) DO UPDATE SET theme=excluded.theme,visibility=excluded.visibility`
}
