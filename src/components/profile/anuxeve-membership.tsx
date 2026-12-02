'use client'
import {useQuery} from '@tanstack/react-query'
import {apiJson,ApiError} from '@/lib/pulse-utils'
import {readStoredToken} from '@/lib/session-token-client'
import {usePulseSession} from '@/lib/pulse-store'
type Receipt={viewerId:string;subjectId:string;tier:'basic'|'pro'|'elite'|'legacy';verification:{premium:boolean;community:boolean;standard:boolean};badge:'premium'|'community'|'standard'|'none';collectibles:{kind:string;earnedAt:string}[];ownProgress:null|{connections:number;loyaltyTarget:string;communityAccountAge30Days:boolean}}
type Quota={ownerId:string;tier:string;usedBytes:number;limitBytes:number|null;remainingBytes:number|null;resetsAt:string}
const names={premium:'Premium Verified',community:'Community Verified',standard:'Standard Verified',none:'Not verified'}
function confirmed(r:Receipt,viewer:string,subject:string){
 const v=r.verification,badge=v.premium?'premium':v.community?'community':v.standard?'standard':'none'
 if(r.viewerId!==viewer||r.subjectId!==subject||!['basic','pro','elite','legacy'].includes(r.tier)||v.premium!==(r.tier!=='basic')||badge!==r.badge||
  [v.premium,v.community,v.standard].some(x=>typeof x!=='boolean')||!Array.isArray(r.collectibles)||r.collectibles.length>2||
  r.collectibles.some(c=>!['connections-100','loyalty-6-months'].includes(c.kind))||
  (viewer===subject?(!r.ownProgress||!Number.isInteger(r.ownProgress.connections)||r.ownProgress.connections<0||r.ownProgress.connections>100):r.ownProgress!==null||r.collectibles.length!==0))throw Error('Membership not confirmed.')
 return r
}
function Badge({kind}:{kind:Exclude<Receipt['badge'],'none'>}){
 const color=kind==='premium'?'#9b72f0':kind==='community'?'#fbc02d':'#1da1f2'
 return <svg viewBox="0 0 24 24" width="22" height="22" aria-label={names[kind]} role="img">
 {kind==='premium'?<path fill={color} d="M12 1 23 12 12 23 1 12Z"/>:kind==='community'?<path fill={color} d="m12 1 3.1 7.1 7.8.8-5.8 5.2 1.7 7.7-6.8-4-6.8 4 1.7-7.7L1.1 8.9l7.8-.8Z"/>:<><circle cx="12" cy="12" r="10" fill={color}/><path d="m6.5 12 3.5 4 7.5-8" stroke="white" strokeWidth="2" fill="none" strokeLinecap="round"/></>}
 </svg>
}
export function AnuxeveMembershipPanel({viewer,subject}:{viewer:string;subject:string}){
 const own=viewer===subject
 const q=useQuery({queryKey:['membership',viewer,subject],retry:false,gcTime:0,refetchInterval:15000,queryFn:async({signal})=>{
  const token=readStoredToken(viewer),current=()=>token&&readStoredToken(viewer)===token&&usePulseSession.getState().user?.id===viewer
  if(!current())throw Error('Account changed.')
  const r=await apiJson<Receipt>('/api/anuxeve/membership/'+encodeURIComponent(subject),{signal,headers:{Authorization:'Bearer '+token}})
  if(!current())throw Error('Account changed.')
  return confirmed(r,viewer,subject)
 }})
 const quota=useQuery({queryKey:['upload-quota',viewer],enabled:own&&!!q.data,retry:false,gcTime:0,refetchInterval:15000,queryFn:async({signal})=>{
  const token=readStoredToken(viewer)
  const r=await apiJson<Quota>('/api/anuxeve/membership/upload-quota',{signal,headers:{Authorization:'Bearer '+token}})
  if(!token||readStoredToken(viewer)!==token||usePulseSession.getState().user?.id!==viewer||r.ownerId!==viewer||!Number.isSafeInteger(r.usedBytes)||r.usedBytes<0||!['basic','pro','elite','legacy'].includes(r.tier)||!Number.isFinite(Date.parse(r.resetsAt))||(r.tier==='basic'?(r.limitBytes!==100000000||r.remainingBytes!==Math.max(0,r.limitBytes-r.usedBytes)):(r.limitBytes!==null||r.remainingBytes!==null)))throw Error('Upload allowance not confirmed.')
  return r
 }})
 if(q.isError)return own&&!(q.error instanceof ApiError&&q.error.status===404)?<button onClick={()=>void q.refetch()} className="text-sm underline">Membership unavailable · Retry</button>:null
 const r=q.data
 if(!r||(!own&&r.badge==='none'))return null
 return <section className="space-y-3 rounded-2xl border border-current/10 p-3" aria-label="Membership and verification">
  {own&&<h3 className="font-semibold">Membership · <span className="capitalize">{r.tier}</span></h3>}
  {r.badge!=='none'&&<div className="flex items-center gap-2" title={names[r.badge]}><Badge kind={r.badge}/><span className="text-sm font-semibold">{names[r.badge]}</span></div>}
  {own&&<><h4 className="text-sm font-medium">Daily upload allowance</h4>{quota.isError||!quota.data?<button className="text-xs underline" onClick={()=>void quota.refetch()}>Upload allowance unavailable · Refresh</button>:<div className="space-y-1 text-xs"><p>{(quota.data.usedBytes/1e6).toFixed(1)} MB uploaded today{quota.data.limitBytes!==null?' of 100 MB':' · Basic cap does not apply'}</p>{quota.data.limitBytes!==null&&<progress className="block w-full" max={quota.data.limitBytes} value={Math.min(quota.data.usedBytes,quota.data.limitBytes)}/>}<p className="opacity-70">Resets at midnight UTC. Per-file size limits still apply.</p></div>}
   <h4 className="text-sm font-medium">Verification status</h4>
   {([['Premium subscription or Legacy invitation',r.verification.premium],['Community recognition',r.verification.community],['Identity confirmation',r.verification.standard]] as const).map(([label,active])=><div key={label} className="flex justify-between gap-3 text-xs"><span>{label}</span><span className="shrink-0 opacity-70">{active?'Confirmed':'Not verified'}</span></div>)}
   <h4 className="text-sm font-medium">Collectibles</h4>
   {r.collectibles.length===0?<p className="text-xs opacity-70">No collectibles earned yet.</p>:r.collectibles.map(item=><p key={item.kind} className="text-sm">✦ {item.kind==='connections-100'?'100 Connections':'Six-month loyalty'}</p>)}
   {r.ownProgress&&<><label className="block text-xs">Connections: {r.ownProgress.connections}/100<progress className="mt-1 block w-full" max={100} value={r.ownProgress.connections}/></label><p className="text-xs opacity-70">Loyalty milestone: {r.ownProgress.loyaltyTarget.slice(0,10)}</p><p className="text-xs opacity-70">{r.ownProgress.communityAccountAge30Days?'30-day account milestone reached; community approval is separate.':'Community verification requires a separate review.'}</p></>}
  </>}
 </section>
}
