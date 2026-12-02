'use client'

import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiJson, ApiError } from '@/lib/pulse-utils'
import { readStoredToken } from '@/lib/session-token-client'
import { usePulseSession } from '@/lib/pulse-store'
import type { ConnectionAction, ConnectionView } from '@/lib/anuxeve/connection-state'

type Pair = {ownerId:string;peerId:string;state:ConnectionView;revision:number}
type Connection = Omit<Pair,'ownerId'> & {name:string;username:string|null}
type Page = {ownerId:string;connections:Connection[];nextCursor:string|null}
type Tree = {ownerId:string;stage:number;blossoms:number;birds:number;friends:number;stories:number;recentMessages:number;treeStyle?:'oak'|'willow'|'pine'}

function ownerRequest<T>(owner:string,path:string,init?:RequestInit) {
  const token = readStoredToken(owner)
  if (!token || usePulseSession.getState().user?.id!==owner) throw new Error('Account session changed.')
  return apiJson<T>(`${path}${path.includes('?')?'&':'?'}ownerId=${encodeURIComponent(owner)}`,{...init,headers:{Authorization:`Bearer ${token}`}}).then(result=>{
    if(readStoredToken(owner)!==token||usePulseSession.getState().user?.id!==owner)throw Error('Account session changed.')
    return result
  })
}
function pairPath(peer:string){return '/api/anuxeve/connections/'+encodeURIComponent(peer)}
function hidden(error:unknown){return error instanceof ApiError && error.status===404}

const buttons:Record<ConnectionView,Array<[ConnectionAction,string]>> = {
  none:[['spark','Spark']],
  outgoing:[['cancel','Cancel request']],
  incoming:[['accept','Accept Spark'],['decline','Decline']],
  connected:[['remove','Remove connection']],
}
const states:Record<ConnectionView,string>={none:'Not connected',outgoing:'Sparking',incoming:'Spark received',connected:'Ignited'}

function PairActions({owner,peer,state,revision}:{owner:string;peer:string;state:ConnectionView;revision:number}){
  const qc=useQueryClient()
  const change=useMutation({
    mutationFn:(action:ConnectionAction)=>ownerRequest<Pair>(owner,pairPath(peer),{method:'POST',body:JSON.stringify({action,revision})}),
    onSettled:()=>{
      void qc.invalidateQueries({queryKey:['anuxeve-pair',owner,peer]})
      void qc.invalidateQueries({queryKey:['anuxeve-connections',owner]})
      void qc.invalidateQueries({queryKey:['anuxeve-incoming',owner]})
      void qc.invalidateQueries({queryKey:['anuxeve-tree',owner]})
    },
  })
  return <div className="space-y-2">
    <p className="text-xs font-medium text-zinc-500 dark:text-zinc-400">{states[state]}</p>
    <div className="flex flex-wrap gap-2">
      {buttons[state].map(([action,label])=><button key={action} type="button" disabled={change.isPending}
        onClick={()=>change.mutate(action)}
        className="min-h-11 rounded-xl border border-current/20 px-3 text-sm font-semibold text-[var(--ui-accent,#c9762b)] disabled:opacity-50">{label}</button>)}
    </div>
    {change.isError && <p role="alert" className="text-xs text-rose-600 dark:text-rose-400">{change.error.message}</p>}
  </div>
}

export function AnuxeveConnectionControl({owner,peer}:{owner:string;peer:string}){
  const q=useQuery({
    queryKey:['anuxeve-pair',owner,peer],
    queryFn:async({signal})=>{
      const p=await ownerRequest<Pair>(owner,pairPath(peer),{signal})
      if(p.ownerId!==owner || p.peerId!==peer)throw new Error('Connection belongs to a different account.')
      return p
    },retry:false,refetchInterval:15_000,
  })
  if(hidden(q.error))return null
  if(q.isError)return <p role="status" className="text-xs text-zinc-500">Connections unavailable. <button className="underline" onClick={()=>void q.refetch()}>Retry</button></p>
  if(!q.data)return null
  return <section aria-label="Connection" className="rounded-2xl border border-current/10 p-3">
    <PairActions key={owner+':'+peer+':'+q.data.revision} owner={owner} peer={peer} state={q.data.state} revision={q.data.revision}/>
  </section>
}

function TreeIllustration({tree}:{tree:Tree}){
  const style=tree.treeStyle??'oak'
  const leaves=style==='willow'?[[180,34],[143,39],[217,39],[113,53],[247,53],[90,74],[270,74],[84,96],[276,96],[105,112],[255,112],[180,63]]
    :style==='pine'?[[180,24],[180,41],[162,58],[198,58],[145,78],[215,78],[180,72],[127,100],[233,100],[151,112],[209,112],[180,100]]
    :[[88,87],[113,64],[148,49],[180,34],[212,50],[245,68],[268,91],[151,92],[207,89],[179,72],[112,106],[245,110]]
  const branches=style==='willow'?'M180 148 Q174 105 180 38 M180 53 Q113 17 90 110 M180 53 Q247 17 270 110 M180 74 Q125 48 112 119 M180 74 Q235 48 248 119'
    :style==='pine'?'M180 148 L180 24 M180 63 L150 72 M180 63 L210 72 M180 91 L120 107 M180 91 L240 107'
    :'M180 148 Q174 106 180 57 M180 115 Q145 89 113 64 M180 107 Q217 84 245 68 M180 78 L148 49 M180 78 L212 50'
  const n=Math.min(leaves.length,2+tree.stage*2)
  return <svg viewBox="0 0 360 168" className="h-auto w-full" role="img" aria-label={`Living ${style} tree, growth stage ${tree.stage+1} of 6`}>
    <rect width="360" height="168" rx="14" fill="#182c2c"/>
    <circle cx="294" cy="31" r="14" fill="#f2ddab" opacity=".8"/>
    <path d="M0 142 Q90 128 180 143 T360 141 V168 H0Z" fill="#29493e"/>
    <path d={branches} stroke="#af9273" strokeWidth={7+tree.stage} strokeLinecap="round" fill="none"/>
    {leaves.slice(0,n).map(([x,y],i)=>style==='pine'
      ?<path key={i} d={`M${x} ${y-17-tree.stage} l${17+tree.stage} ${27+tree.stage} h-${2*(17+tree.stage)} Z`} fill={i%2?'#426c64':'#679789'}/>
      :<ellipse key={i} cx={x} cy={y} rx={style==='willow'?10+tree.stage:18+tree.stage} ry={style==='willow'?22+tree.stage:13+tree.stage} fill={style==='willow'?(i%2?'#799764':'#abc28a'):(i%2?'#638e6a':'#87aa79')} opacity=".94"/>)} 
    {leaves.slice(0,tree.blossoms).map(([x,y],i)=><circle key={'flower'+i} cx={x+4} cy={y-4} r="5" fill="#f1c1a5" stroke="#f7e3bd" strokeWidth="1.5"/>)}
    {Array.from({length:tree.birds},(_,i)=><path key={'bird'+i} d={`M${26+i*45} ${25+(i%3)*10} q5 -5 10 0 q5 -5 10 0`} stroke="#f6e4c3" strokeWidth="1.5" fill="none" strokeLinecap="round"/>)}
  </svg>
}

export function AnuxeveSocialProfile({owner}:{owner:string}){
  const [after,setAfter]=useState('')
  const list=useQuery({queryKey:['anuxeve-connections',owner,after],queryFn:async({signal})=>{
    const p=await ownerRequest<Page>(owner,'/api/anuxeve/connections?after='+encodeURIComponent(after),{signal})
    if(p.ownerId!==owner)throw new Error('Account session changed.')
    return p
  },retry:false,refetchInterval:15_000})
  const tree=useQuery({queryKey:['anuxeve-tree',owner],queryFn:async({signal})=>{
    const t=await ownerRequest<Tree>(owner,'/api/anuxeve/tree',{signal})
    if(t.ownerId!==owner || (t.treeStyle!==undefined && !['oak','willow','pine'].includes(t.treeStyle)))throw new Error('Living tree was not confirmed.')
    return t
  },retry:false,refetchInterval:30_000})
  if(hidden(list.error)&&hidden(tree.error))return null
  return <section aria-label="Living profile and connections" className="mx-5 mt-6 space-y-4">
    {tree.data?<div className="rounded-2xl border border-current/10 p-3">
      <h3 className="mb-2 text-sm font-semibold">Your living tree · <span className="capitalize">{tree.data.treeStyle??'oak'}</span></h3>
      <TreeIllustration tree={tree.data}/>
      <p className="mt-2 text-xs text-zinc-500 dark:text-zinc-400">{tree.data.friends} connections · {tree.data.stories} active stories · {tree.data.recentMessages} messages this week</p>
      <p className="mt-1 text-xs text-zinc-500 dark:text-zinc-400">Visible only to you in this preview.</p>
    </div>:tree.isError&&!hidden(tree.error)?<p role="status" className="text-xs">Tree unavailable. <button className="underline" onClick={()=>void tree.refetch()}>Retry</button></p>:null}
    <div className="rounded-2xl border border-current/10 p-3">
      <h3 className="text-sm font-semibold">Connections</h3>
      {list.data?.connections.length===0?<p className="mt-2 text-xs text-zinc-500">No connections on this page. Send a Spark from someone’s profile.</p>:null}
      {list.data?.connections.map(p=><div key={p.peerId} className="mt-3 border-t border-current/10 pt-3">
        <p className="text-sm font-semibold">{p.name}</p>
        {p.username&&<p className="text-xs text-zinc-500">@{p.username}</p>}
        <PairActions key={p.peerId+':'+p.revision} owner={owner} peer={p.peerId} state={p.state} revision={p.revision}/>
      </div>)}
      {list.isPending?<p className="mt-2 text-xs text-zinc-500">Loading connections…</p>:null}
      {list.isError&&!hidden(list.error)?<p role="alert" className="mt-2 text-xs">Connections unavailable. <button className="underline" onClick={()=>void list.refetch()}>Retry</button></p>:null}
      <div className="mt-2 flex gap-3 text-xs">
        {after&&<button className="underline" onClick={()=>setAfter('')}>First page</button>}
        {list.data?.nextCursor&&<button className="underline" onClick={()=>setAfter(list.data!.nextCursor!)}>Next page</button>}
      </div>
    </div>
  </section>
}


/** Live pending requests, not a synthetic notification history. Filtering is
 * server-side BEFORE pagination, so a large friend list cannot hide Sparks. */
export function AnuxeveIncomingSparks({owner}:{owner:string}){
 const [after,setAfter]=useState('')
 const list=useQuery({queryKey:['anuxeve-incoming',owner,after],queryFn:async({signal})=>{
   const page=await ownerRequest<Page>(owner,'/api/anuxeve/connections?filter=incoming&after='+encodeURIComponent(after),{signal})
   const ids=page.connections.map(p=>p.peerId)
   if(page.ownerId!==owner||ids.length>50||ids.some((id,i)=>!id||id===owner||id<=(i?ids[i-1]:after))||
      page.connections.some(p=>p.state!=='incoming'||!Number.isSafeInteger(p.revision)||p.revision<1)||
      (page.nextCursor!==null&&(ids.length!==50||page.nextCursor!==ids[49])))throw Error('Incoming requests not confirmed.')
   return page
 },refetchInterval:15000,retry:false,gcTime:0})
 return <section aria-label="Spark requests" className="rounded-2xl border border-current/10 p-4 space-y-3">
  <h2 className="font-semibold">Spark requests</h2>
  {list.isPending?<p role="status" className="text-sm opacity-70">Loading requests…</p>:list.isError?
   <p className="text-sm opacity-70">{hidden(list.error)?'Spark requests are unavailable on this server.':<>Could not load requests. <button onClick={()=>void list.refetch()} className="underline">Retry</button></>}</p>:
   list.data.connections.length===0?<p className="text-sm opacity-70">No pending requests on this page.</p>:list.data.connections.map(p=>
    <article key={p.peerId} className="space-y-2 border-t border-current/10 pt-3">
     <p className="font-medium break-words">{p.name}</p>{p.username&&<p className="text-xs opacity-70">@{p.username}</p>}
     <PairActions key={p.peerId+':'+p.revision} owner={owner} peer={p.peerId} state={p.state} revision={p.revision}/>
    </article>)}
  <div className="flex gap-4 text-sm">{after&&<button onClick={()=>setAfter('')} className="underline">First page</button>}
   {list.data?.nextCursor&&<button onClick={()=>setAfter(list.data!.nextCursor!)} className="underline">Next page</button>}</div>
 </section>
}
