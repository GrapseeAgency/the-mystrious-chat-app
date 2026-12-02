'use client'
import {useQuery} from '@tanstack/react-query'
import type {AppUser,ConversationSummary} from '@/lib/types'
import {apiJson} from '@/lib/pulse-utils'
import {readStoredToken} from '@/lib/session-token-client'
import {usePulseSession} from '@/lib/pulse-store'
import {AnuxeveIncomingSparks} from '@/components/profile/anuxeve-connections'
import {isRetiredDm} from '@/lib/retired-dm'
export function AnuxeveNotifications({me,onOpenConversation}:{me:AppUser;onOpenConversation:(id:string)=>void}){
 const q=useQuery({queryKey:['anuxeve-notification-inbox',me.id],queryFn:async({signal})=>{
  const token=readStoredToken(me.id)
  const current=()=>!!token&&readStoredToken(me.id)===token&&usePulseSession.getState().user?.id===me.id
  if(!current())throw Error('Account changed.')
  const data=await apiJson<{conversations:ConversationSummary[]}>('/api/conversations?userId='+encodeURIComponent(me.id),{signal,headers:{Authorization:'Bearer '+token},cache:'no-store'})
  if(!current())throw Error('Account changed.')
  return data.conversations
 },refetchInterval:15000,retry:false,gcTime:0})
 const unread=(q.isError?[]:q.data??[]).filter(c=>!c.isSelf&&!isRetiredDm(me.id,c.id)&&(c.unreadCount>0||c.myManualUnread))
 return <div className="pulse-scroll h-full overflow-y-auto px-4 pt-[max(20px,env(safe-area-inset-top))] pb-28">
  <header className="mb-5"><h1 className="text-2xl font-semibold">Notifications</h1><p className="text-sm opacity-70">Unread conversations and requests that need your attention.</p></header>
  <section className="mb-4 space-y-3 rounded-2xl border border-current/10 p-4" aria-label="Unread conversations">
   <h2 className="font-semibold">Unread conversations</h2>
   {q.isPending?<p role="status" className="text-sm opacity-70">Loading conversations…</p>:q.isError?<p role="alert">Could not load conversations. <button className="underline" onClick={()=>void q.refetch()}>Retry</button></p>:
    unread.length===0?<p className="text-sm opacity-70">You’re caught up.</p>:unread.map(c=><button key={c.id} className="flex min-h-14 w-full items-center gap-3 border-t border-current/10 py-2 text-left"
     onClick={()=>{if(!isRetiredDm(me.id,c.id)&&usePulseSession.getState().user?.id===me.id)onOpenConversation(c.id)}}>
     <span className="min-w-0 flex-1"><span className="block truncate font-medium">{c.name??c.members.find(u=>u.id!==me.id)?.name??'Conversation'}</span>
     <span className="text-xs opacity-70">{c.unreadCount>0?c.unreadCount+' unread': 'Marked unread'}{c.archivedAt?' · Archived':''}</span></span>
     <span aria-hidden className="rounded-full bg-amber-700 px-2 py-1 text-xs text-white">Open</span>
    </button>)}
  </section>
  <AnuxeveIncomingSparks key={me.id} owner={me.id}/>
 </div>
}
