'use client'
import {useState,useRef} from 'react'
import {useMutation,useQuery,useQueryClient} from '@tanstack/react-query'
import {apiJson} from '@/lib/pulse-utils'
import {usePulseSession} from '@/lib/pulse-store'
import {readStoredToken} from '@/lib/session-token-client'
type Message={id:string;authorId:string;name:string;username:string|null;content:string;createdAt:string}
type Page={viewerId:string;joined:boolean;suspended:boolean;rulesVersion:string;messages:Message[];nextCursor:string|null}
type Action={action:'join'|'leave'|'send'|'report';rulesVersion?:string;content?:string;clientId?:string;messageId?:string;reason?:string}
type Receipt={viewerId:string;joined?:boolean;suspended?:boolean;rulesVersion?:string;message?:Message;clientId?:string;reportedId?:string}
function valid(m:Message){return /^[a-f0-9-]{36}$/.test(m.id)&&typeof m.content==='string'&&m.content.length>=1&&m.content.length<=1000&&typeof m.authorId==='string'&&typeof m.name==='string'}
export function AnuxeveGlobalChat({owner}:{owner:string}){
 const [open,setOpen]=useState(false),[before,setBefore]=useState(''),[draft,setDraft]=useState(''),[notice,setNotice]=useState('')
 const key=useRef<string|null>(null),qc=useQueryClient(),[report,setReport]=useState<string|null>(null)
 const request=async<T,>(init?:RequestInit,boundary='')=>{
  const token=readStoredToken(owner),current=()=>token&&readStoredToken(owner)===token&&usePulseSession.getState().user?.id===owner
  if(!current())throw Error('Account changed.')
  const r=await apiJson<T>('/api/anuxeve/global-chat?before='+encodeURIComponent(boundary),{...init,headers:{Authorization:'Bearer '+token}})
  if(!current())throw Error('Account changed.')
  return r
 }
 const q=useQuery({queryKey:['global-chat',owner,before],enabled:open,retry:false,gcTime:0,refetchInterval:open?5000:false,queryFn:async({signal})=>{
  const r=await request<Page>({signal},before)
  if(r.viewerId!==owner||r.rulesVersion!=='global-v1'||typeof r.joined!=='boolean'||typeof r.suspended!=='boolean'||!Array.isArray(r.messages)||r.messages.length>40||!r.messages.every(valid)||new Set(r.messages.map(m=>m.id)).size!==r.messages.length||(!r.joined&&r.messages.length)|| (r.nextCursor!==null&&(r.messages.length!==40||!r.nextCursor.endsWith('.'+r.messages[39].id))))throw Error('Global Chat not confirmed.')
  return r
 }})
 const m=useMutation({mutationFn:async(action:Action)=>{
  const r=await request<Receipt>({method:'POST',body:JSON.stringify(action)})
  if(r.viewerId!==owner)throw Error('Action not confirmed.')
  if(action.action==='join'||action.action==='leave'){if(r.joined!==(action.action==='join')||r.rulesVersion!=='global-v1')throw Error('Membership not confirmed.')}
  else if(action.action==='send'){if(!r.message||!valid(r.message)||r.clientId!==action.clientId||r.message.authorId!==owner||r.message.content!==action.content)throw Error('Send not confirmed.')}
  else if(r.reportedId!==action.messageId)throw Error('Report not confirmed.')
  return action
 },onSuccess:action=>{
  if(action.action==='send'||action.action==='leave'){setDraft('');key.current=null;setBefore('')}
  if(action.action==='report'){setNotice('Report received.');setReport(null)}
  void qc.invalidateQueries({queryKey:['global-chat',owner]})
 }})
 const p=q.isError?undefined:q.data
 const act=(a:Action)=>{setNotice('');m.mutate(a)}
 return <section className="m-3 space-y-3 rounded-2xl border border-current/15 p-3">
 <button className="min-h-11 w-full rounded-xl border border-current/15 font-semibold" disabled={m.isPending} onClick={()=>{setOpen(!open);setBefore('');setReport(null)}}>{open?'Close Global Chat':'Global Chat'}</button>
 {open&&<>
 {q.isError?<p className="text-xs">{q.error.message} <button className="underline" onClick={()=>void q.refetch()}>Retry</button></p>:!p?<p role="status">Loading…</p>:!p.joined?<><p className="text-sm">Your display name, username and messages are visible to joined members. Do not share private information, harass others or post spam. Leaving does not erase published messages.</p><button className="min-h-11 w-full rounded-xl bg-amber-600 text-white" disabled={m.isPending||p.suspended} onClick={()=>act({action:'join',rulesVersion:p.rulesVersion})}>Accept rules and join</button>{p.suspended&&<p>Access suspended.</p>}</>:<>
 <div className="flex justify-between items-center"><h3 className="font-semibold">Global Chat</h3><button className="min-h-11 text-rose-500" onClick={()=>act({action:'leave'})} disabled={m.isPending}>Leave</button></div>
 {before&&<button className="underline text-sm" onClick={()=>setBefore('')}>Latest</button>}
 <div className="max-h-[360px] overflow-y-auto space-y-3">
 {!p.messages.length&&<p className="text-sm opacity-60">No visible messages yet.</p>}
 {[...p.messages].reverse().map(row=><article className="border-b border-current/10 pb-2" key={row.id}><p className="text-xs font-semibold">{row.name}{row.username?' · @'+row.username:''}</p><p className="text-sm whitespace-pre-wrap break-words">{row.content}</p>
 {row.authorId!==owner&&<button disabled={m.isPending} className="min-h-10 text-xs underline" onClick={()=>setReport(report===row.id?null:row.id)}>Report</button>}
 {report===row.id&&<div className="flex flex-wrap gap-2">{['spam','harassment','unsafe','other'].map(reason=><button key={reason} className="min-h-10 rounded-lg border px-2 text-xs capitalize" disabled={m.isPending} onClick={()=>act({action:'report',messageId:row.id,reason})}>{reason}</button>)}</div>}</article>)}
 </div>
 {p.nextCursor&&<button className="text-sm underline" onClick={()=>setBefore(p.nextCursor!)} disabled={m.isPending}>Older messages</button>}
 {p.suspended?<p>Sending is suspended.</p>:<form onSubmit={e=>{e.preventDefault();if(!draft.trim()||m.isPending)return;key.current??=crypto.randomUUID();act({action:'send',content:draft.trim(),clientId:key.current})}} className="space-y-2"><textarea aria-label="Public message" maxLength={1000} value={draft} onChange={e=>{setDraft(e.target.value);key.current=null}} disabled={m.isPending} className="w-full rounded-xl border border-current/20 bg-transparent p-2 text-sm" placeholder="Public message"/><button className="min-h-11 w-full rounded-xl bg-amber-600 text-white" disabled={m.isPending||!draft.trim()}>{m.isPending?'Confirming…':'Send'}</button></form>}
 </>}
 {m.isError&&<p role="alert" className="text-xs text-rose-500">{m.error.message}</p>}{notice&&<p role="status" className="text-xs">{notice}</p>}
 </>}
 </section>
}
