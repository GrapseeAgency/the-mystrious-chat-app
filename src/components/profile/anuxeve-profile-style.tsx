'use client'
import { useState } from 'react'
import { useMutation,useQuery,useQueryClient } from '@tanstack/react-query'
import { apiJson,ApiError } from '@/lib/pulse-utils'
import { readStoredToken } from '@/lib/session-token-client'
import { usePulseSession } from '@/lib/pulse-store'

const moods=['none','calm','joyful','reflective','focused','dreamy'] as const
const auras=['none','amber','jade','moon','rose'] as const
const bios=['plain','serif','mono'] as const
const visibilities=['private','connections'] as const
type Style={mood:typeof moods[number];aura:typeof auras[number];bioStyle:typeof bios[number];visibility:typeof visibilities[number];revision:number}
type Receipt={viewerId:string;subjectId:string;style:Style;bio:string}
const colors:Record<Style['aura'],string>={none:'#87909b',amber:'#d6ad66',jade:'#72b5a1',moon:'#a8b9ec',rose:'#d8a2b3'}
const human=(v:string)=>v.charAt(0).toUpperCase()+v.slice(1)
function valid(r:Receipt,viewer:string,subject:string){
 const s=r.style
 if(r.viewerId!==viewer||r.subjectId!==subject||typeof r.bio!=='string'||!moods.includes(s.mood)||!auras.includes(s.aura)||!bios.includes(s.bioStyle)||!visibilities.includes(s.visibility)||!Number.isSafeInteger(s.revision)||s.revision<0)throw Error('Profile style not confirmed.')
 return r
}
function Art({style,bio}:{style:Style;bio:string}){
 const tint=colors[style.aura]
 return <div className="relative overflow-hidden rounded-2xl border border-current/10 px-4 py-5 text-center" style={{background:'radial-gradient(ellipse at 50% 30%,'+tint+'26,transparent 75%)'}}>
  <svg viewBox="0 0 200 96" className="mx-auto h-24 w-full max-w-52" aria-hidden>
   <g fill="none" stroke={tint}>
    <ellipse cx="100" cy="48" rx="62" ry="34" opacity=".2"/>
    <ellipse cx="100" cy="48" rx="48" ry="30" opacity=".45"/>
    <circle cx="100" cy="48" r="23" strokeWidth="1.6"/>
   </g>
   <path d="M100 30 Q104 45 118 48 Q104 52 100 66 Q96 52 82 48 Q96 45 100 30Z" fill={tint}/>
   <g fill={tint} opacity=".65"><circle cx="51" cy="25" r="2"/><circle cx="148" cy="69" r="2"/><circle cx="159" cy="29" r="1.4"/><circle cx="43" cy="64" r="1.4"/></g>
  </svg>
  {style.mood!=='none'&&<p className="text-sm font-semibold" style={{color:tint}}>{human(style.mood)}</p>}
  {bio.trim()&&<p className={'mt-2 break-words whitespace-pre-wrap text-sm leading-relaxed '+(style.bioStyle==='serif'?'font-serif':style.bioStyle==='mono'?'font-mono':'font-sans')}>{bio}</p>}
 </div>
}
function Choice<T extends string>({label,values,value,onChange}:{label:string;values:readonly T[];value:T;onChange:(v:T)=>void}){
 return <label className="block text-sm"><span>{label}</span><select value={value} onChange={e=>{const next=values.find(v=>v===e.target.value);if(next)onChange(next)}} className="mt-1 min-h-11 w-full rounded-xl border border-current/15 bg-transparent px-3">{values.map(v=><option key={v} value={v}>{human(v)}</option>)}</select></label>
}
export function AnuxeveProfileStyle({viewer,subject}:{viewer:string;subject:string}){
 const own=viewer===subject,qc=useQueryClient(),key=['anuxeve-style',viewer,subject]
 const [draft,setDraft]=useState<Style|null>(null)
 const request=async(init?:RequestInit)=>{
  const token=readStoredToken(viewer)
  if(!token||usePulseSession.getState().user?.id!==viewer)throw Error('Account changed.')
  const r=await apiJson<Receipt>('/api/anuxeve/profile-style/'+encodeURIComponent(subject)+'?ownerId='+encodeURIComponent(viewer),{...init,headers:{Authorization:'Bearer '+token}})
  if(readStoredToken(viewer)!==token||usePulseSession.getState().user?.id!==viewer)throw Error('Account changed.')
  return valid(r,viewer,subject)
 }
 const query=useQuery({queryKey:key,queryFn:({signal})=>request({signal}),retry:false,gcTime:0,refetchInterval:15000})
 const mutation=useMutation({mutationFn:async(s:Style)=>{
  const r=await request({method:'POST',body:JSON.stringify(s)})
  if(r.style.revision!==s.revision+1||r.style.mood!==s.mood||r.style.aura!==s.aura||r.style.bioStyle!==s.bioStyle||r.style.visibility!==s.visibility)throw Error('Profile style not confirmed.')
  return r
 },onSuccess:r=>{qc.setQueryData(key,r);setDraft(null)},onError:()=>void query.refetch()})
 if(query.isError){if(query.error instanceof ApiError&&query.error.status===404)return null;return own?<p className="text-xs">Profile style unavailable. <button className="underline" onClick={()=>void query.refetch()}>Retry</button></p>:null}
 if(!query.data)return null
 const style=draft??query.data.style
 return <section className="space-y-3 rounded-2xl border border-current/10 p-3" aria-label="Profile expression">
  <div className="flex items-center justify-between"><h3 className="text-sm font-semibold">Profile expression</h3>{own&&<button className="min-h-11 px-2 text-sm underline" onClick={()=>setDraft(draft?null:query.data.style)} disabled={mutation.isPending}>{draft?'Cancel':'Customize'}</button>}</div>
  <Art style={style} bio={query.data.bio}/>
  {own&&draft&&<fieldset disabled={mutation.isPending} className="grid grid-cols-2 gap-2">
    <Choice label="Mood" values={moods} value={style.mood} onChange={mood=>setDraft({...style,mood})}/>
    <Choice label="Aura" values={auras} value={style.aura} onChange={aura=>setDraft({...style,aura})}/>
    <Choice label="Bio typography" values={bios} value={style.bioStyle} onChange={bioStyle=>setDraft({...style,bioStyle})}/>
    <Choice label="Visibility" values={visibilities} value={style.visibility} onChange={visibility=>setDraft({...style,visibility})}/>
    <p className="col-span-2 text-xs opacity-70">Private by default. Connections can see your expression only if you choose Connections. Your existing bio has its own visibility rules.</p>
    <button className="col-span-2 min-h-11 rounded-xl border border-current/20 font-medium" onClick={()=>mutation.mutate(draft)}>Save expression</button>
   </fieldset>}
  {mutation.isError&&<p role="alert" className="text-xs text-rose-500">{mutation.error.message}</p>}
 </section>
}
