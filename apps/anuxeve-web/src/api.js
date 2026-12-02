// Credentials are deliberately in memory, not URL parameters or persistent
// browser storage. A page reload requires a fresh sign-in.
export class APIError extends Error {
 constructor(status,message){super(message);this.status=status}
}
export async function api(path,{token='',method='GET',body,signal}={}){
 const response=await fetch(path,{method,signal,cache:'no-store',credentials:'omit',
  headers:{Accept:'application/json',...(token?{Authorization:'Bearer '+token}:{}),...(body===undefined?{}:{'Content-Type':'application/json'})},
  ...(body===undefined?{}:{body:JSON.stringify(body)})})
 const result=await response.json().catch(()=>null)
 if(!response.ok||!result)throw new APIError(response.status,result?.error??'Request could not be confirmed.')
 return result
}
export function requireOwner(result,owner,key='ownerId'){
 if(result?.[key]!==owner)throw new Error('Account receipt did not match.')
 return result
}
