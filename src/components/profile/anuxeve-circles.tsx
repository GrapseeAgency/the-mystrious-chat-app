'use client'
import {useState,useEffect} from 'react'
import {useQuery,useMutation,useQueryClient} from '@tanstack/react-query'
import {apiJson} from '@/lib/pulse-utils'
import {readStoredToken} from '@/lib/session-token-client'
import {usePulseSession} from '@/lib/pulse-store'
type Peer={id:string;name:string;username:string|null}
type Circle={viewerId:string;mode:'peers'|'close'|'private';revision:number;selected:Peer[];candidates:Peer[];nextCursor:string|null;maxFriends:number}
const modes=[['peers','Conversation peers'],['close','Close friends'],['private','Only me']] as const
export function AnuxeveCirclesPanel({viewer}:{viewer:string}){
 const [open,setOpen]=useState(false),[search,setSearch]=useState(''),[term,setTerm]=useState(''),[after,setAfter]=useState('')
 const [draft,setDraft]=useState<{mode:Circle['mode'];revision:number;selected:Peer[]}|null>(null)
 const qc=useQueryClient()
 const request=async(path:string,init?:RequestInit)=>{
  const token=readStoredToken(viewer),owns=()=>token&&readStoredToken(viewer)===token&&usePulseSession.getState().user?.id===viewer
  if(!owns())throw Error('Account changed.')
  const r=await apiJson<Circle>('/api/anuxeve/story-circles'+path,{...init,headers:{Authorization:'Bearer '+token}})
  if(!owns()||r.viewerId!==viewer||!modes.some(m=>m[0]===r.mode)||!Number.isSafeInteger(r.revision)||r.revision<0||r.maxFriends!==100||r.selected.length>100||r.candidates.length>50)throw Error('Circle not confirmed.')
  return r
 }
 const q=useQuery({queryKey:['story-circles',viewer,term,after],queryFn:({signal})=>request('?search='+encodeURIComponent(term)+'&after='+encodeURIComponent(after),{signal}),enabled:open,retry:false,gcTime:0})
 useEffect(()=>{if(!q.data||draft)return;const id=requestAnimationFrame(()=>setDraft({mode:q.data.mode,revision:q.data.revision,selected:q.data.selected}));return()=>cancelAnimationFrame(id)},[q.data,draft])
 const m=useMutation({mutationFn:async(d:NonNullable<typeof draft>)=>{
  const r=await request('',{method:'POST',body:JSON.stringify({mode:d.mode,revision:d.revision,peerIds:d.selected.map(p=>p.id)})})
  if(r.revision!==d.revision+1||r.mode!==d.mode||JSON.stringify(r.selected.map(p=>p.id).sort())!==JSON.stringify(d.selected.map(p=>p.id).sort()))throw Error('Save not confirmed.')
  return r
 },onSuccess:r=>{setDraft({mode:r.mode,revision:r.revision,selected:r.selected});setAfter('');setTerm('');setSearch('');qc.setQueryData(['story-circles',viewer,'',''],r)}})
 const stale=!!draft&&!!q.data&&draft.revision!==q.data.revision
 return <section className="mt-3 rounded-2xl border border-current/10 p-3">
  <button className="w-full min-h-11 text-left font-semibold" aria-expanded={open} onClick={()=>setOpen(v=>!v)}>Story audience & close friends</button>
  {open&&<div className="space-y-3">
   <p className="text-xs opacity-70">Applies to every active story. Close friends must also share a conversation.</p>
   {q.isError&&<p role="alert" className="text-xs text-rose-500">{q.error.message}</p>}
   {draft&&<fieldset disabled={m.isPending} className="space-y-2">
    <label className="block text-sm">Story audience<select className="ml-2 rounded border bg-transparent p-2" value={draft.mode} onChange={e=>setDraft({...draft,mode:e.target.value as Circle['mode']})}>{modes.map(([k,n])=><option key={k} value={k}>{n}</option>)}</select></label>
    <p className="text-sm font-semibold">Close friends · {draft.selected.length}/100</p>
    {draft.selected.map(p=><div key={p.id} className="flex justify-between gap-2 text-sm"><span>{p.name}</span><button onClick={()=>setDraft({...draft,selected:draft.selected.filter(v=>v.id!==p.id)})}>Remove</button></div>)}
    <div className="flex gap-2"><input className="min-w-0 flex-1 rounded border bg-transparent p-2" placeholder="Search accepted connections" aria-label="Search accepted connections" value={search} maxLength={64} onChange={e=>setSearch(e.target.value)}/><button onClick={()=>{setAfter('');setTerm(search)}}>Search</button></div>
    {q.data?.candidates.filter(p=>!draft.selected.some(v=>v.id===p.id)).map(p=><div key={p.id} className="flex justify-between text-sm"><span>{p.name}</span><button disabled={draft.selected.length>=100} onClick={()=>setDraft({...draft,selected:[...draft.selected,p]})}>Add</button></div>)}
    {q.data?.nextCursor&&<button onClick={()=>setAfter(q.data!.nextCursor!)}>More connections</button>}
    <button className="block w-full min-h-11 rounded-xl bg-current/10" disabled={stale||m.isPending} onClick={()=>m.mutate(draft)}>{m.isPending?'Saving…':'Save audience'}</button>
    {stale&&<p className="text-xs text-rose-500">Settings changed elsewhere. Reload before saving.</p>}
   </fieldset>}
   {m.isError&&<p role="alert" className="text-xs text-rose-500">{m.error.message}</p>}
   <button className="text-xs underline" onClick={()=>{setDraft(null);void q.refetch()}}>Reload saved settings</button>
  </div>}
 </section>
}
