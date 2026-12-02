import { authConfig,authJson,authError,signupStart,signupVerify,login,resetStart,resetVerify } from '@/lib/anuxeve/auth-service'
export const runtime='nodejs'
export const dynamic='force-dynamic'
type Context={params:Promise<{action:string}>}
export async function POST(req:Request,{params}:Context){
  try{
    const action=(await params).action
    const handlers={ 'signup-start':signupStart,'signup-verify':signupVerify,login,'reset-start':resetStart,'reset-verify':resetVerify }
    if(!Object.hasOwn(handlers,action))return authJson({error:'Unknown account action.'},404)
    const config=await authConfig()
    if(!req.headers.get('content-type')?.toLowerCase().startsWith('application/json'))return authJson({error:'JSON request required.'},415)
    // Reject oversized bodies, including chunked requests, before parsing.
    const reader=req.body?.getReader()
    if(!reader)return authJson({error:'Invalid request.'},400)
    const chunks:Uint8Array[]=[];let length=0
    while(true){
      const part=await reader.read()
      if(part.done)break
      length+=part.value.length
      if(length>4096){await reader.cancel();return authJson({error:'Request is too large.'},413)}
      chunks.push(part.value)
    }
    let body:unknown
    try{body=JSON.parse(Buffer.concat(chunks).toString('utf8'))}catch{return authJson({error:'Invalid request.'},400)}
    if(!body||typeof body!=='object'||Array.isArray(body))return authJson({error:'Invalid request.'},400)
    return await handlers[action as keyof typeof handlers](config,body as Record<string,unknown>)
  }catch(error){return authError(error)}
}
