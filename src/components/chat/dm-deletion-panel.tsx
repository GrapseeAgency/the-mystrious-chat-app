'use client'
import {useState} from 'react'
import {useQuery,useMutation,useQueryClient,type QueryClient} from '@tanstack/react-query'
import {apiJson,ApiError} from '@/lib/pulse-utils'
import {readStoredToken} from '@/lib/session-token-client'
import {usePulseSession} from '@/lib/pulse-store'
import {replaceHash} from '@/lib/hash-router'
import {markRetiredDm} from '@/lib/retired-dm'
import {pulseOutboxStore} from '@/lib/pulse-outbox'
import {retireRoomDraft} from '@/lib/pulse-drafts'
type Active={viewerId:string;conversationId:string;state:'active';updatedAt:string;metadataRev:number;eligible:boolean;reason:string|null}
type Deleted={viewerId:string;conversationId:string;state:'deleted';deletedAt:string}
type Receipt=Active|Deleted
async function request(owner:string,room:string,snapshot?:Active):Promise<Receipt>{
 const token=readStoredToken(owner)
 const current=()=>!!token&&readStoredToken(owner)===token&&usePulseSession.getState().user?.id===owner
 if(!current())throw Error('Account changed.')
 const r=await apiJson<Receipt>('/api/anuxeve/dm-deletion/'+encodeURIComponent(room),{
  method:snapshot?'POST':'GET',headers:{Authorization:'Bearer '+token},
  ...(snapshot?{body:JSON.stringify({confirm:'delete-for-both',updatedAt:snapshot.updatedAt,metadataRev:snapshot.metadataRev})}:{cache:'no-store'})
 })
 if(!current()||r.viewerId!==owner||r.conversationId!==room)throw Error('Deletion was not confirmed.')
 if(r.state==='deleted'&&Number.isFinite(Date.parse(r.deletedAt)))return r
 if(!snapshot&&r.state==='active'&&Number.isFinite(Date.parse(r.updatedAt))&&Number.isSafeInteger(r.metadataRev)&&r.metadataRev>=0&&typeof r.eligible==='boolean')return r
 throw Error('Deletion was not confirmed.')
}
async function retire(qc:QueryClient,owner:string,room:string){
 if(usePulseSession.getState().user?.id!==owner)return
 const token=readStoredToken(owner)
 if(!token)return
 const fresh=markRetiredDm(owner,room)
 retireRoomDraft(owner,room)
 pulseOutboxStore.setState(state=>({queue:state.queue.filter(entry=>entry.sender.id!==owner||entry.conversationId!==room)}))
 if(!fresh)return
 const roomQuery=(q:{queryKey:readonly unknown[]})=>q.queryKey[0]!=='dm-delete'&&q.queryKey.includes(room)
 // Stop active room reads before removing the projections. Full account query
 // invalidation also refreshes saved/library/search projections referencing it.
 await qc.cancelQueries({predicate:roomQuery})
 if(usePulseSession.getState().user?.id!==owner||readStoredToken(owner)!==token)return
 const hash=window.location.hash
 if(hash==='#/room/'+encodeURIComponent(room)||hash.startsWith('#/room/'+encodeURIComponent(room)+'/'))replaceHash('/')
 qc.removeQueries({predicate:roomQuery})
 qc.setQueryData<unknown>(['conversations',owner],old=>Array.isArray(old)?old.filter(r=>r?.id!==room):old)
 void qc.invalidateQueries({queryKey:['conversations',owner]})
 void qc.invalidateQueries({queryKey:['saved']})
}
export async function confirmDmRetirement(qc:QueryClient,owner:string,room:string){
 try{const r=await request(owner,room);if(r.state==='deleted')await retire(qc,owner,room)}catch{/* absent preview/network is not proof */}
}
export async function reconcileDmReceiptPage(qc:QueryClient,owner:string,after:string,signal:AbortSignal):Promise<string>{
 const token=readStoredToken(owner)
 const current=()=>!!token&&!signal.aborted&&readStoredToken(owner)===token&&usePulseSession.getState().user?.id===owner
 if(!current())return after
 const page=await apiJson<{viewerId:string;receipts:Deleted[];nextCursor:string|null}>(
  '/api/anuxeve/dm-deletion/receipts?after='+encodeURIComponent(after),{signal,cache:'no-store',headers:{Authorization:'Bearer '+token}})
 if(!current())return after
 const ids=page.receipts?.map(r=>r.conversationId)
 if(page.viewerId!==owner||!Array.isArray(ids)||ids.length>100||
  ids.some((id,i)=>typeof id!=='string'||!/^[A-Za-z0-9_-]{1,128}$/.test(id)||id<=(i?ids[i-1]:after))||
  (page.nextCursor!==null&&(ids.length!==100||page.nextCursor!==ids[99]))||
  page.receipts.some(r=>r.viewerId!==owner||r.state!=='deleted'||!Number.isFinite(Date.parse(r.deletedAt))))throw Error('Retirement receipts not confirmed.')
 for(const row of page.receipts){if(!current())return after;await retire(qc,owner,row.conversationId)}
 return page.nextCursor??''
}
export function DmDeletionPanel({owner,room}:{owner:string;room:string}){
 const qc=useQueryClient(),key=['dm-delete',owner,room]
 const [armed,setArmed]=useState<Active|null>(null)
 const q=useQuery({queryKey:key,queryFn:()=>request(owner,room),retry:false,gcTime:0,refetchInterval:15000})
 const m=useMutation({mutationFn:(s:Active)=>request(owner,room,s),onSuccess:async r=>{
  if(r.state==='deleted'){qc.setQueryData(key,r);await retire(qc,owner,room)}
 },onError:()=>{setArmed(null);void q.refetch()}})
 if(q.isError&&q.error instanceof ApiError&&q.error.status===404)return null
 if(q.isError)return <div className="mt-4 rounded-2xl border border-current/10 p-3 text-sm">Deletion status unavailable. <button className="underline" onClick={()=>void q.refetch()}>Retry</button></div>
 if(!q.data)return null
 if(q.data.state==='deleted')return <div className="mt-4 rounded-2xl p-3">Chat deleted for both participants. <button onClick={()=>void retire(qc,owner,room)} className="underline">Return to inbox</button></div>
 const data=q.data
 const changed=armed&&(armed.updatedAt!==data.updatedAt||armed.metadataRev!==data.metadataRev)
 return <section className="mt-4 space-y-2 rounded-2xl border border-rose-500/30 p-3">
  <h3 className="text-sm font-semibold">Delete chat for both</h3>
  <p className="text-xs opacity-75">Permanently removes this conversation and its server history for both participants. Copies already exported or received on devices cannot be recalled.</p>
  {!data.eligible?<p className="text-xs opacity-75">{data.reason}</p>:!armed||changed?
   <button className="min-h-11 w-full rounded-xl border border-rose-500/40 text-sm font-semibold text-rose-500" onClick={()=>setArmed(data)} disabled={m.isPending}>{changed?'Chat changed — review again':'Review deletion'}</button>:
   <div className="space-y-2"><p className="text-sm font-semibold text-rose-500">This cannot be undone.</p><div className="flex gap-2">
   <button className="min-h-11 flex-1 rounded-xl border border-current/20 text-sm" onClick={()=>setArmed(null)} disabled={m.isPending}>Cancel</button>
   <button className="min-h-11 flex-1 rounded-xl bg-rose-700 px-2 text-sm font-semibold text-white" disabled={m.isPending} onClick={()=>m.mutate(armed)}>{m.isPending?'Deleting…':'Delete for both'}</button></div></div>}
  {m.isError&&<p role="alert" className="text-xs text-rose-500">{m.error.message}</p>}
 </section>
}
