import { authConfig,authJson,authError } from '@/lib/anuxeve/auth-service'
export const dynamic='force-dynamic'
export async function GET(){
  if(process.env.ANUXEVE_AUTH_PREVIEW!=='1')return authJson({enabled:false})
  try{await authConfig();return authJson({enabled:true,available:true})}
  catch(error){return authJson({enabled:true,available:false},503)}
}
