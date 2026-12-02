import { createHmac } from 'node:crypto'
import { db } from '@/lib/db'
import { mapFullUser, normalizeColor, normalizeUsername, USER_NAME_MAX } from '@/lib/serializers'
import { generateSessionToken, hashSessionToken, pushLegacyTokenHash } from '@/lib/session-token'
import { adultBirthDate, normalizeEmail, validPassword, hashPassword, verifyPassword, createOtp, createChallengeId, validOtp, otpDigest, validChallengeId, validTreeStyle, OTP_TTL_MS, OTP_ATTEMPTS } from './auth-crypto'
import type { Prisma } from '../../../prisma/generated-client'

type Tx=Prisma.TransactionClient
type Purpose='signup'|'reset'
type Credential={userId:string;email:string;passwordHash:string}
type Challenge={id:string;purpose:Purpose;email:string;otpHash:string;expiresAtMs:bigint|number;attempts:bigint|number;payload:string|null;accountId:string|null}
type Signup={name:string;username:string;birthDate:string;color:string;treeStyle:string;passwordHash:string}
type Config={secret:string;url:string;deliveryKey:string}

export class AuthError extends Error {
  constructor(readonly status:number,message:string){super(message)}
}
export function authJson(body:unknown,status=200){
  return Response.json(body,{status,headers:{'Cache-Control':'private, no-store','Pragma':'no-cache','Vary':'Authorization'}})
}
export async function authConfig():Promise<Config>{
  if(process.env.ANUXEVE_AUTH_PREVIEW!=='1')throw new AuthError(404,'Protected account preview is disabled.')
  const secret=process.env.ANUXEVE_OTP_SECRET??'',deliveryKey=process.env.ANUXEVE_OTP_DELIVERY_KEY??''
  let url:URL
  try {url=new URL(process.env.ANUXEVE_OTP_DELIVERY_URL??'')} catch {throw new AuthError(503,'Account verification service is not configured.')}
  if(secret.length<32||deliveryKey.length<32||url.protocol!=='https:'||url.username||url.password||url.hash)
    throw new AuthError(503,'Account verification service is not configured.')
  const schema=await db.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name IN ('AnuxeveCredential','AnuxeveAuthChallenge','AnuxeveAuthThrottle')`
  if(Number(schema[0]?.n)!==3)throw new AuthError(503,'Account migration is required.')
  const relayKey=process.env.CRON_SECRET??''
  if(relayKey.length<24||relayKey==='change-me')throw new AuthError(503,'Protected relay key is not configured.')
  const relayBase=(process.env.PULSE_RELAY_BASE??'http://localhost:3003').replace(/\/+$/,'')
  const policy=await fetch(relayBase+'/auth-policy',{headers:{'x-pulse-key':relayKey},cache:'no-store',redirect:'error',signal:AbortSignal.timeout(2500)})
    .then(async r=>r.ok?await r.json() as {version?:unknown;strict?:unknown}:null).catch(()=>null)
  if(policy?.version!==1||policy.strict!==true)throw new AuthError(503,'Protected realtime admission is unavailable.')
  return {secret,url:url.href,deliveryKey}
}

/** Bounded persistent windows. Hash scopes to avoid retaining email addresses
 * in throttle storage. No trust in arbitrary client-supplied IP headers. */
async function throttle(config:Config,kind:string,email:string,max:number,windowMs:number){
  const now=Date.now(), start=Math.floor(now/windowMs)*windowMs
  const scope=createHmac('sha256',config.secret).update(JSON.stringify(['rate-v1',kind,email])).digest('hex')
  const count=await db.$transaction(async tx=>{
    await tx.$executeRaw`DELETE FROM AnuxeveAuthThrottle WHERE windowStartMs < ${BigInt(now-2*86400000)}`
    await tx.$executeRaw`INSERT INTO AnuxeveAuthThrottle(scope,windowStartMs,count) VALUES(${scope},${BigInt(start)},1)
      ON CONFLICT(scope) DO UPDATE SET count=CASE WHEN windowStartMs=excluded.windowStartMs THEN count+1 ELSE 1 END,windowStartMs=excluded.windowStartMs`
    const result=await tx.$queryRaw<Array<{count:bigint}>>`SELECT count FROM AnuxeveAuthThrottle WHERE scope=${scope}`
    return Number(result[0]?.count)
  },{isolationLevel:'Serializable'})
  if(count>max)throw new AuthError(429,'Too many attempts. Try again later.')
}
async function admission(config:Config,purpose:string,email:string){
  await throttle(config,purpose+'-global','global',60,60000)
  await throttle(config,purpose+'-email',email,5,3600000)
}
async function credential(client:Tx,email:string){
  const rows=await client.$queryRaw<Credential[]>`SELECT userId,email,passwordHash FROM AnuxeveCredential WHERE email=${email}`
  return rows[0]??null
}
function parseEmail(body:Record<string,unknown>){
  const email=normalizeEmail(body.email)
  if(!email)throw new AuthError(400,'Enter a valid email address.')
  return email
}
async function sendCode(config:Config,email:string,code:string,purpose:Purpose){
  // Operator-provided HTTPS mail adapter. It receives only the fields needed
  // to send the email, not passwords, bearer tokens or date of birth.
  const response=await fetch(config.url,{method:'POST',redirect:'error',cache:'no-store',
    signal:AbortSignal.timeout(8000),headers:{'Content-Type':'application/json','Authorization':'Bearer '+config.deliveryKey},
    body:JSON.stringify({to:email,purpose,code,expiresInSeconds:OTP_TTL_MS/1000})}).catch(()=>null)
  if(!response?.ok)throw new AuthError(503,'Could not send verification email. Try again later.')
}
async function issue(config:Config,purpose:Purpose,email:string,payload:Signup|null,accountId:string|null,deliver:boolean){
  const id=createChallengeId(), code=createOtp(), now=Date.now()
  await db.$transaction(async tx=>{
    await tx.$executeRaw`DELETE FROM AnuxeveAuthChallenge WHERE expiresAtMs<=${BigInt(now)}`
    await tx.$executeRaw`INSERT INTO AnuxeveAuthChallenge(id,purpose,email,otpHash,expiresAtMs,attempts,payload,accountId,issuedAtMs)
      VALUES(${id},${purpose},${email},${otpDigest(config.secret,id,purpose,email,code)},${BigInt(now+OTP_TTL_MS)},0,${payload?JSON.stringify(payload):null},${accountId},${BigInt(now)})`
  },{isolationLevel:'Serializable'})
  if(deliver){
    try{await sendCode(config,email,code,purpose)}
    catch(error){
      await db.$executeRaw`DELETE FROM AnuxeveAuthChallenge WHERE id=${id}`
      throw error
    }
  }
  // The code is never returned to the app, logs or a development response.
  return authJson({challengeId:id,expiresInSeconds:OTP_TTL_MS/1000},202)
}

export async function signupStart(config:Config,body:Record<string,unknown>){
  const email=parseEmail(body)
  const name=typeof body.name==='string'?body.name.trim():''
  const username=normalizeUsername(body.username)
  if(!name||name.length>USER_NAME_MAX||!username)throw new AuthError(400,'Enter a display name and a valid username.')
  if(!adultBirthDate(body.birthDate))throw new AuthError(400,'This preview is available to adults aged 18 and over.')
  if(!validPassword(body.password))throw new AuthError(400,'Use at least 15 characters, at most 256 UTF-8 bytes.')
  if(!validTreeStyle(body.treeStyle))throw new AuthError(400,'Choose a tree style.')
  await admission(config,'signup',email)
  const existing=await credential(db,email)
  if(existing) return issue(config,'signup',email,null,null,false)
  const passwordHash=await hashPassword(body.password)
  return issue(config,'signup',email,{name,username,birthDate:body.birthDate,color:normalizeColor(body.color),treeStyle:body.treeStyle,passwordHash},null,true)
}
async function challenge(tx:Tx,config:Config,purpose:Purpose,id:string,code:unknown):Promise<Challenge|null>{
  const rows=await tx.$queryRaw<Challenge[]>`SELECT * FROM AnuxeveAuthChallenge WHERE id=${id} AND purpose=${purpose}`
  const row=rows[0]
  if(!row||Number(row.expiresAtMs)<=Date.now()||Number(row.attempts)>=OTP_ATTEMPTS)return null
  if(!validOtp(config.secret,id,purpose,row.email,code,row.otpHash)){
    await tx.$executeRaw`UPDATE AnuxeveAuthChallenge SET attempts=attempts+1 WHERE id=${id} AND attempts<${OTP_ATTEMPTS}`
    return null
  }
  // Consumed in the same transaction as account creation or password reset.
  const deleted=await tx.$executeRaw`DELETE FROM AnuxeveAuthChallenge WHERE id=${id} AND attempts<${OTP_ATTEMPTS}`
  return deleted===1?row:null
}
function verifyInput(body:Record<string,unknown>){
  if(!validChallengeId(body.challengeId)||typeof body.code!=='string'||!/^\d{6}$/.test(body.code))
    throw new AuthError(400,'Enter the six-digit verification code.')
  return {id:body.challengeId,code:body.code}
}
export async function signupVerify(config:Config,body:Record<string,unknown>){
  const {id,code}=verifyInput(body)
  await throttle(config,'signup-verify-global','global',120,60000)
  return db.$transaction(async tx=>{
    const row=await challenge(tx,config,'signup',id,code)
    if(!row||!row.payload)return authJson({error:'Invalid, expired or exhausted verification code.'},400)
    const data=JSON.parse(row.payload) as Signup
    if(await credential(tx,row.email)||await tx.user.findUnique({where:{username:data.username},select:{id:true}}))
      return authJson({error:'Account details are no longer available. Restart sign up.'},409)
    // Preserve existing unique display-name semantics for legacy clients.
    const existing=await tx.$queryRaw<Array<{id:string}>>`SELECT id FROM User WHERE lower(name)=lower(${data.name}) LIMIT 1`
    if(existing.length)return authJson({error:'Display name is already taken. Restart sign up.'},409)
    const token=generateSessionToken()
    const user=await tx.user.create({data:{name:data.name,username:data.username,color:data.color,about:'',sessionTokenHash:hashSessionToken(token)}})
    await tx.userWallet.create({data:{userId:user.id}})
    await tx.$executeRaw`INSERT INTO AnuxeveCredential(userId,email,passwordHash,birthDate,treeStyle,verifiedAtMs)
      VALUES(${user.id},${row.email},${data.passwordHash},${data.birthDate},${data.treeStyle},${BigInt(Date.now())})`
    await tx.$executeRaw`DELETE FROM AnuxeveAuthChallenge WHERE email=${row.email} AND purpose='signup'`
    return authJson({user:mapFullUser(user),token},201)
  },{isolationLevel:'Serializable'})
}
export async function login(config:Config,body:Record<string,unknown>){
  const email=parseEmail(body)
  if(!validPassword(body.password))throw new AuthError(400,'Enter your email and password.')
  await admission(config,'login',email)
  const before=await credential(db,email)
  if(!await verifyPassword(body.password,before?.passwordHash)||!before)throw new AuthError(401,'Email or password is incorrect.')
  return db.$transaction(async tx=>{
    // A successful old-password check must not issue a session after a reset.
    const current=await credential(tx,email)
    if(!current||current.passwordHash!==before.passwordHash)return authJson({error:'Email or password is incorrect.'},401)
    const user=await tx.user.findUnique({where:{id:current.userId}})
    if(!user||user.serviceKey)return authJson({error:'Email or password is incorrect.'},401)
    const token=generateSessionToken()
    await tx.user.update({where:{id:user.id},data:{sessionTokenHash:hashSessionToken(token),legacyTokenHashes:pushLegacyTokenHash(user.sessionTokenHash,user.legacyTokenHashes),lastSeenAt:new Date()}})
    return authJson({user:mapFullUser(user),token})
  },{isolationLevel:'Serializable'})
}
export async function resetStart(config:Config,body:Record<string,unknown>){
  const email=parseEmail(body)
  await admission(config,'reset',email)
  const account=await credential(db,email)
  return issue(config,'reset',email,null,account?.userId??null,!!account)
}
export async function resetVerify(config:Config,body:Record<string,unknown>){
  const {id,code}=verifyInput(body)
  if(!validPassword(body.password))throw new AuthError(400,'Use at least 15 characters, at most 256 UTF-8 bytes.')
  await throttle(config,'reset-verify-global','global',60,60000)
  // KDF outside the database transaction; limit to a verified challenge at
  // commit, not an expensive operation while holding the SQLite write lock.
  const passwordHash=await hashPassword(body.password)
  return db.$transaction(async tx=>{
    const row=await challenge(tx,config,'reset',id,code)
    if(!row||!row.accountId)return authJson({error:'Invalid, expired or exhausted verification code.'},400)
    const account=await credential(tx,row.email)
    if(!account||account.userId!==row.accountId)return authJson({error:'Invalid, expired or exhausted verification code.'},400)
    await tx.$executeRaw`UPDATE AnuxeveCredential SET passwordHash=${passwordHash} WHERE userId=${account.userId}`
    await tx.user.update({where:{id:account.userId},data:{sessionTokenHash:null,legacyTokenHashes:null}})
    await tx.$executeRaw`DELETE FROM AnuxeveAuthChallenge WHERE email=${row.email}`
    return authJson({ok:true})
  },{isolationLevel:'Serializable'})
}
export function authError(error:unknown){
  if(error instanceof AuthError)return authJson({error:error.message},error.status)
  const code=(error as {code?:string})?.code
  if(code==='P2002')return authJson({error:'Account details are no longer available.'},409)
  if(['P1008','P2028','P2034','P2010'].includes(code??''))return authJson({error:'Account service is busy. Try again.'},503)
  return authJson({error:'Account service unavailable.'},503)
}
