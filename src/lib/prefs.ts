'use client'
import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { DEFAULT_PREFERENCES,mergePrefs,type PulsePrefs } from '@/lib/prefs-defaults'
import { getPulseUser } from '@/lib/pulse-store'
import { readStoredToken } from '@/lib/session-token-client'

type Patch=Partial<PulsePrefs>
type Intent={clientId:string;intentAt:string;fields:Patch;fieldTimes:Record<string,string>}
type Journal={active:Intent|null;pending:Patch;times:Record<string,string>}
type PrefsStore={
  userId:string|null;prefs:PulsePrefs;settingsRevision:number;hydratedFor:string|null
  hydrate:(userId:string)=>Promise<void>;refresh:(userId:string)=>Promise<void>
  save:(patch:Patch)=>void;flush:()=>Promise<void>
}
const privateDefaults=()=>({...DEFAULT_PREFERENCES,lastSeenVisible:false,typingVisible:false,readReceipts:false,storyViewReceipts:false,privateAccount:true,notifPreviews:false,presenceMode:'invisible' as const})
const journals=new Map<string,Journal>(),inFlight=new Set<string>()
let saveTimer:ReturnType<typeof setTimeout>|null=null
let retryTimer:ReturnType<typeof setTimeout>|null=null
let retryDelay=0
const journalKey=(owner:string)=>'pulse.settings.journal.v2.'+owner
function journal(owner:string):Journal{
  const cached=journals.get(owner)
  if(cached)return cached
  let result:Journal={active:null,pending:{},times:{}}
  try{
    const raw=window.localStorage.getItem(journalKey(owner))
    if(raw){
      const p=JSON.parse(raw)
      if(p&&typeof p==='object'&&p.pending&&p.times)result={active:p.active??null,pending:p.pending,times:p.times}
    }
  }catch{}
  journals.set(owner,result)
  return result
}
function persistJournal(owner:string,j:Journal){
  try{window.localStorage.setItem(journalKey(owner),JSON.stringify(j))}catch{}
}
function freshClientId(){
  return typeof crypto!=='undefined'&&'randomUUID' in crypto?crypto.randomUUID().replace(/-/g,''):`${Date.now().toString(16)}${Math.random().toString(16).slice(2)}${Math.random().toString(16).slice(2)}`.slice(0,32)
}
function current(owner:string,token?:string|null){
  return getPulseUser()?.id===owner&&(token===undefined||readStoredToken(owner)===token)
}
function merged(server:unknown,j:Journal){
  return mergePrefs({...mergePrefs(server),...j.active?.fields,...j.pending})
}
export const usePrefs=create<PrefsStore>()(persist((set,get)=>({
  userId:null,prefs:privateDefaults(),settingsRevision:0,hydratedFor:null,
  hydrate:async owner=>{
    if(!current(owner))return
    if(get().hydratedFor===owner)return
    if(saveTimer){clearTimeout(saveTimer);saveTimer=null}
    if(retryTimer){clearTimeout(retryTimer);retryTimer=null}
    retryDelay=0
    const j=journal(owner)
    set({userId:owner,hydratedFor:owner,prefs:merged(get().userId===owner?get().prefs:privateDefaults(),j),settingsRevision:get().userId===owner?get().settingsRevision:0})
    await get().refresh(owner)
    if(current(owner)&&(j.active||Object.keys(j.pending).length))void get().flush()
  },
  refresh:async owner=>{
    if(!current(owner)||get().userId!==owner)return
    const token=readStoredToken(owner)
    if(!token)return
    try{
      const res=await fetch('/api/settings?userId='+encodeURIComponent(owner),{headers:{Authorization:'Bearer '+token},cache:'no-store'})
      if(!res.ok)return
      const data=await res.json() as {preferences?:PulsePrefs;revision?:number}
      if(!current(owner,token)||get().userId!==owner||!data.preferences||typeof data.revision!=='number'||data.revision<get().settingsRevision)return
      set({prefs:merged(data.preferences,journal(owner)),settingsRevision:data.revision})
    }catch{}
  },
  save:patch=>{
    const owner=get().userId
    if(!owner||!current(owner))return
    const j=journal(owner),now=new Date().toISOString()
    j.pending={...j.pending,...patch}
    for(const key of Object.keys(patch))j.times[key]=now
    persistJournal(owner,j)
    set({prefs:mergePrefs({...get().prefs,...patch})})
    retryDelay=0
    if(saveTimer)clearTimeout(saveTimer)
    saveTimer=setTimeout(()=>void get().flush(),450)
  },
  flush:async()=>{
    if(saveTimer){clearTimeout(saveTimer);saveTimer=null}
    const owner=get().userId
    if(!owner||!current(owner)||inFlight.has(owner))return
    const token=readStoredToken(owner)
    if(!token)return
    const j=journal(owner)
    if(!j.active){
      if(!Object.keys(j.pending).length)return
      j.active={clientId:freshClientId(),intentAt:new Date().toISOString(),fields:j.pending,fieldTimes:j.times}
      j.pending={};j.times={};persistJournal(owner,j)
    }
    const active=j.active
    inFlight.add(owner)
    let retry=false
    try{
      const body=JSON.stringify({userId:owner,preferences:active.fields,clientId:active.clientId,intentAt:active.intentAt,fieldTimes:active.fieldTimes})
      const res=await fetch('/api/settings',{method:'PATCH',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body,cache:'no-store'})
      if(!res.ok)throw Error('Settings not confirmed')
      const data=await res.json() as {preferences?:PulsePrefs;revision?:number;applied?:string[];superseded?:string[]}
      if(!data.preferences||typeof data.revision!=='number'||!Array.isArray(data.applied)||!Array.isArray(data.superseded)||
        !Object.keys(active.fields).every(key=>data.applied!.includes(key)||data.superseded!.includes(key)))throw Error('Invalid settings receipt')
      if(j.active?.clientId!==active.clientId)return
      j.active=null;persistJournal(owner,j)
      if(current(owner,token)&&get().userId===owner){
        if(data.revision>=get().settingsRevision)set({prefs:merged(data.preferences,j),settingsRevision:data.revision})
        else await get().refresh(owner)
      }
      retryDelay=0
    }catch{retry=true}
    finally{
      inFlight.delete(owner)
      if(current(owner)&&get().userId===owner&&(j.active||Object.keys(j.pending).length)){
        if(retryTimer)clearTimeout(retryTimer)
        retryDelay=retry?Math.min(retryDelay?retryDelay*2:4000,30000):0
        retryTimer=setTimeout(()=>void get().flush(),retryDelay)
      }
    }
  },
}),{
  name:'pulse.prefs.v1',
  partialize:s=>({userId:s.userId,prefs:s.prefs,settingsRevision:s.settingsRevision}),
}))
export function usePrefsValues():PulsePrefs{
  return usePrefs(s=>s.prefs)
}
