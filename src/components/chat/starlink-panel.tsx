'use client'
import { useMutation,useQuery,useQueryClient } from '@tanstack/react-query'
import { readStoredToken } from '@/lib/session-token-client'
import { usePulseSession } from '@/lib/pulse-store'
import { apiJson } from '@/lib/pulse-utils'
type Node={id:string;label:string;createdAt:string}
type Edge={lowId:string;highId:string}
type Graph={viewerId:string;authorId:string;storyId:string;canEdit:boolean;nodes:Node[];edges:Edge[];hasMore:boolean}
function linked(g:Graph,a:string,b:string){return g.edges.some(e=>(e.lowId===a&&e.highId===b)||(e.lowId===b&&e.highId===a))}
function confirm(g:Graph,viewer:string,author:string,story:string){
  const ids=g.nodes.map(n=>n.id)
  if(g.viewerId!==viewer||g.authorId!==author||g.storyId!==story||g.canEdit!==(viewer===author)||
    ids.length<1||ids.length>24||new Set(ids).size!==ids.length||!ids.includes(story)||g.edges.length>36||
    g.nodes.some(n=>typeof n.label!=='string'||n.label.length>80)||g.edges.some(e=>e.lowId>=e.highId||!ids.includes(e.lowId)||!ids.includes(e.highId))||
    new Set(g.edges.map(e=>e.lowId+':'+e.highId)).size!==g.edges.length||ids.some(id=>g.edges.filter(e=>e.lowId===id||e.highId===id).length>3))throw Error('Constellation not confirmed.')
  return g
}
function Stars({g,onSelect}:{g:Graph;onSelect:(id:string)=>void}){
  const n=g.nodes.length
  const points=g.nodes.map((node,i)=>{
    const outer=n<=12||i<12,count=n<=12?n:outer?12:n-12,index=outer?i:i-12
    const a=2*Math.PI*index/count-Math.PI/2,r=outer?90:45
    return {id:node.id,x:160+r*Math.cos(a),y:112+r*Math.sin(a)}
  })
  const byId=new Map(points.map(p=>[p.id,p]))
  return <svg viewBox="0 0 320 224" className="w-full rounded-2xl" aria-label="Story constellation diagram" role="img">
    <rect width="320" height="224" fill="#111d2c" rx="14"/>
    {g.edges.map(e=>{const a=byId.get(e.lowId),b=byId.get(e.highId);return a&&b?<line key={e.lowId+e.highId} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="#caa66d" strokeWidth="1.3"/>:null})}
    {points.map((p,i)=><g key={p.id} onClick={()=>onSelect(p.id)} className="cursor-pointer"><circle cx={p.x} cy={p.y} r={p.id===g.storyId?16:12} fill="#f4dda8" opacity=".18"/><circle cx={p.x} cy={p.y} r={p.id===g.storyId?12:9} fill={p.id===g.storyId?'#f4dda8':'#7897b7'}/><text x={p.x} y={p.y} dy=".34em" textAnchor="middle" fontSize="9" fontWeight="700" fill="#111d2c">{i+1}</text></g>)}
  </svg>
}
export function StarlinkPanel({viewer,author,story,available,onClose,onOpen}:{viewer:string;author:string;story:string;available:Set<string>;onClose:()=>void;onOpen:(id:string)=>void}){
  const qc=useQueryClient(),key=['starlink',viewer,story]
  const request=async(init?:RequestInit)=>{
    const token=readStoredToken(viewer)
    if(!token||usePulseSession.getState().user?.id!==viewer)throw Error('Account changed.')
    const g=await apiJson<Graph>('/api/anuxeve/starlink/'+encodeURIComponent(story)+'?requesterId='+encodeURIComponent(viewer),{...init,headers:{Authorization:'Bearer '+token}})
    if(readStoredToken(viewer)!==token||usePulseSession.getState().user?.id!==viewer)throw Error('Account changed.')
    return confirm(g,viewer,author,story)
  }
  const query=useQuery({queryKey:key,queryFn:({signal})=>request({signal}),retry:false,gcTime:0,refetchInterval:15000})
  const mutation=useMutation({
    mutationFn:async({target,expected}:{target:string;expected:boolean})=>{
      const g=await request({method:'POST',body:JSON.stringify({targetId:target,linked:!expected,expectedLinked:expected})})
      if(!g.canEdit||!g.nodes.some(n=>n.id===target)||linked(g,story,target)===expected)throw Error('Link not confirmed.')
      return g
    },onSuccess:g=>qc.setQueryData(key,g),onSettled:()=>void qc.invalidateQueries({queryKey:key}),
  })
  const open=(id:string)=>{if(!mutation.isPending&&id!==story&&available.has(id))onOpen(id)}
  const g=query.isError?undefined:query.data
  return <div role="dialog" aria-modal="true" aria-label="Starlink" className="absolute inset-0 z-40 flex flex-col bg-[#0b1522] p-4 text-white" onPointerDown={e=>e.stopPropagation()}>
    <div className="flex items-center justify-between pt-[env(safe-area-inset-top)]"><h2 className="text-lg font-semibold">Starlink</h2><button onClick={onClose} className="min-h-11 rounded-xl bg-white/10 px-4 text-sm">Close</button></div>
    <div className="min-h-0 flex-1 space-y-3 overflow-y-auto pt-3">
      {query.isError?<p role="alert">{query.error.message} <button className="underline" onClick={()=>void query.refetch()}>Retry</button></p>:!g?<p role="status">Finding your stars…</p>:<>
        <p className="text-sm text-white/70">{g.canEdit?'Connect active stories into a constellation. Up to three links per story.':'The author’s active story constellation.'}</p>
        <Stars g={g} onSelect={open}/>
        {g.hasMore&&<p className="text-xs text-white/60">Showing the selected story and up to 23 recent stories.</p>}
        {g.nodes.length===1&&<p className="text-sm text-white/70">Post another story to begin a constellation.</p>}
        {g.nodes.map((node,i)=>{const active=node.id===story,connected=linked(g,story,node.id);return <div key={node.id} className="flex min-h-14 items-center gap-2 border-b border-white/10 py-2">
          <div className="min-w-0 flex-1"><p className="break-words text-sm font-medium">{i+1}. {node.label}</p><p className="text-xs text-white/60">{active?'Current story':connected?'Linked':'Unlinked'}</p></div>
          {!active&&available.has(node.id)&&<button disabled={mutation.isPending} onClick={()=>open(node.id)} className="min-h-11 rounded-xl bg-white/10 px-3 text-xs">Open</button>}
          {!active&&g.canEdit&&<button disabled={mutation.isPending} onClick={()=>mutation.mutate({target:node.id,expected:connected})} className="min-h-11 rounded-xl border border-amber-200/40 px-3 text-xs text-amber-200">{connected?'Unlink':'Link'}</button>}
        </div>})}
        {mutation.isPending&&<p role="status">Saving link…</p>}{mutation.isError&&<p role="alert" className="text-sm text-rose-300">{mutation.error.message}</p>}
      </>}
    </div>
  </div>
}
