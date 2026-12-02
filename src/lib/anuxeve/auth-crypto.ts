import { createHmac, randomBytes, randomInt, scrypt, timingSafeEqual } from 'node:crypto'

const KEY_BYTES=32
const SCRYPT={N:32768,r:8,p:3,maxmem:64*1024*1024}
const HASH_PATTERN=/^scrypt-v1\$([0-9a-f]{32})\$([0-9a-f]{64})$/
export const OTP_TTL_MS=10*60*1000
export const OTP_ATTEMPTS=5
export const TREE_STYLES=['oak','willow','pine'] as const
export type TreeStyle=typeof TREE_STYLES[number]
export function validTreeStyle(v: unknown): v is TreeStyle {
  return typeof v==='string' && (TREE_STYLES as readonly string[]).includes(v)
}
export function normalizeEmail(v:unknown):string|null {
  if(typeof v!=='string')return null
  const s=v.trim().toLowerCase()
  return s.length<=254 && /^[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$/.test(s) ? s:null
}
export function validPassword(v:unknown):v is string {
  return typeof v==='string' && [...v].length>=15 && Buffer.byteLength(v,'utf8')<=256
}
export function adultBirthDate(v:unknown,now=new Date()):v is string {
  if(typeof v!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(v))return false
  const d=new Date(v+'T00:00:00.000Z')
  if(!Number.isFinite(d.getTime())||d.toISOString().slice(0,10)!==v)return false
  const today=now.toISOString().slice(0,10)
  const years=Number(today.slice(0,4))-Number(v.slice(0,4))-(today.slice(5)<v.slice(5)?1:0)
  return years>=18 && years<=120
}
function derive(password:string,salt:Buffer):Promise<Buffer>{
  return new Promise((resolve,reject)=>scrypt(password,salt,KEY_BYTES,SCRYPT,(error,key)=>error?reject(error):resolve(key)))
}
export async function hashPassword(password:string):Promise<string>{
  if(!validPassword(password))throw new Error('Password must be at least 15 characters and at most 256 UTF-8 bytes.')
  const salt=randomBytes(16)
  const key=await derive(password,salt)
  return 'scrypt-v1$'+salt.toString('hex')+'$'+key.toString('hex')
}
/** Always run the expensive KDF for admissible passwords, including missing accounts. */
export async function verifyPassword(password:string,stored:string|null|undefined):Promise<boolean>{
  if(!validPassword(password))return false
  const match=HASH_PATTERN.exec(stored??'')
  const key=await derive(password,match?Buffer.from(match[1],'hex'):Buffer.alloc(16))
  return !!match && timingSafeEqual(key,Buffer.from(match[2],'hex'))
}
export function createOtp():string{return String(randomInt(0,1000000)).padStart(6,'0')}
export function createChallengeId():string{return randomBytes(24).toString('hex')}
export function otpDigest(secret:string,id:string,purpose:string,email:string,code:string):string {
  return createHmac('sha256',secret).update(JSON.stringify(['anuxeve-otp-v1',id,purpose,email,code])).digest('hex')
}
export function validOtp(secret:string,id:string,purpose:string,email:string,code:unknown,digest:string):boolean{
  return typeof code==='string'&&/^\d{6}$/.test(code)&&/^[a-f0-9]{64}$/.test(digest)&&
    timingSafeEqual(Buffer.from(otpDigest(secret,id,purpose,email,code),'hex'),Buffer.from(digest,'hex'))
}
export function validChallengeId(value:unknown):value is string{return typeof value==='string'&&/^[a-f0-9]{48}$/.test(value)}
