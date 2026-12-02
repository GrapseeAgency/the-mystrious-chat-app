'use client'
import {useEffect,useState,useRef} from 'react'
import {readStoredToken} from '@/lib/session-token-client'
import {usePulseSession} from '@/lib/pulse-store'
type Receipt={ownerId:string;currentSession:true;otherSessions:number;revoked:number}
function valid(r:Receipt,owner:string,revoke:boolean){return r.ownerId===owner&&r.currentSession===true&&Number.isInteger(r.otherSessions)&&r.otherSessions>=0&&Number.isInteger(r.revoked)&&r.revoked>=0&&(revoke?r.otherSessions===0:r.revoked===0)}
export function AccountSecurityPanel({owner}:{owner:string}){
 const [value,setValue]=useState<Receipt|null>(null),[busy,setBusy]=useState(false),[armed,setArmed]=useState(false),[notice,setNotice]=useState('')
 const pending=useRef<AbortController|null>(null)
 async function request(revoke:boolean){
  const token=readStoredToken(owner)
  if(!token)return
  pending.current?.abort();const controller=new AbortController();pending.current=controller
  setBusy(true);setNotice('')
  try{
   const response=await fetch('/api/anuxeve/auth/security',{method:revoke?'POST':'GET',cache:'no-store',signal:controller.signal,headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},...(revoke?{body:JSON.stringify({action:'revoke-others'})}:{})})
   if(!response.ok)throw Error('Account security unavailable.')
   const receipt=await response.json() as Receipt
   if(!valid(receipt,owner,revoke))throw Error('Session state not confirmed.')
   if(controller.signal.aborted||usePulseSession.getState().user?.id!==owner||readStoredToken(owner)!==token)return
   setValue(receipt);setArmed(false);if(revoke)setNotice('Other credentials revoked.')
  }catch{if(!controller.signal.aborted){setValue(null);setNotice('Session state could not be confirmed. Refresh to retry.')}}
  finally{if(pending.current===controller){pending.current=null;setBusy(false)}}
 }
 useEffect(()=>{void request(false);return()=>pending.current?.abort()},[owner])
 return <section className="space-y-3 rounded-2xl border border-current/10 p-4"><h3 className="font-semibold">Account security</h3><p className="text-sm opacity-75">{value?value.otherSessions+' other accepted credentials':'Session count unavailable'}</p><p className="text-xs opacity-70">This counts active sign-in credentials, not unique devices. Revoking keeps this credential signed in.</p><div className="flex flex-wrap gap-2"><button disabled={busy} onClick={()=>void request(false)} className="min-h-11 rounded-xl border px-3">Refresh</button>{value&&value.otherSessions>0&&<button disabled={busy} onClick={()=>armed?void request(true):setArmed(true)} className="min-h-11 rounded-xl border border-rose-500/40 px-3 text-rose-500">{armed?'Confirm revoke other sessions':'Revoke other sessions'}</button>}{armed&&<button disabled={busy} onClick={()=>setArmed(false)} className="min-h-11 px-3">Cancel</button>}</div>{notice&&<p role="status" className="text-xs">{notice}</p>}</section>
}
