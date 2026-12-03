'use client'
import {useEffect,useRef,useState} from 'react'
import {useQuery,useMutation,useQueryClient} from '@tanstack/react-query'
import {apiJson,ApiError} from '@/lib/pulse-utils'
import {readStoredToken} from '@/lib/session-token-client'
import {usePulseSession} from '@/lib/pulse-store'
import {AnuxeveCirclesPanel} from './anuxeve-circles'
import {AnuxeveProfileScene} from './anuxeve-profile-scene'
const scenes=['classic','forest','ocean','city']
type Scene={theme:string;visibility:string}
type World={treeOverride:string|null;music:string;musicVisibility:string;revision:number;canCustomizeTree:boolean;signupTree:string;scene?:Scene|null}
type Receipt={viewerId:string;subjectId:string;music:string;settings:World|null;scene?:string}
const tracks=['none','dawn','tide','starlight'],trees=['oak','willow','pine']
function confirmed(r:Receipt,viewer:string,subject:string){
 const w=r.settings
 if((r.scene!==undefined&&!scenes.includes(r.scene))||(w?.scene&&(!scenes.includes(w.scene.theme)||!['private','connections'].includes(w.scene.visibility))))throw Error('Profile scene not confirmed.')
 if(r.viewerId!==viewer||r.subjectId!==subject||!tracks.includes(r.music)||
  (viewer===subject?(!w||w.music!==r.music||!['private','connections'].includes(w.musicVisibility)||!Number.isSafeInteger(w.revision)||w.revision<0||typeof w.canCustomizeTree!=='boolean'||!trees.includes(w.signupTree)||(w.treeOverride!==null&&!trees.includes(w.treeOverride))):w!==null||(r.music==='none'&&(!r.scene||r.scene==='classic'))))throw Error('Profile world not confirmed.')
 return r
}
export function synth(context:AudioContext,track:string){
 const frequencies=track==='dawn'?[130.8128,164.8138,195.9977,261.6256]:track==='tide'?[110,146.8324,164.8138,220]:[146.8324,185,220,293.6648]
 const rate=24000,b=context.createBuffer(1,rate*15,rate),samples=b.getChannelData(0)
 for(let i=0;i<samples.length;i++){
  const t=i/rate,env=Math.min(1,t/1.2)*Math.min(1,(15-t)/1.8)
  let signal=0;frequencies.forEach((f,n)=>{signal+=Math.sin(2*Math.PI*f*t+.16*Math.sin(2*Math.PI*(.12+n*.04)*t))*(.65+.35*Math.sin(2*Math.PI*(.10+n*.035)*t+n))})
  samples[i]=signal/frequencies.length*env*.22
 }
 return b
}
export function AnuxeveWorldPanel({viewer,subject,onScene}:{viewer:string;subject:string;onScene?:(scene:string)=>void}){
 return <><AnuxeveWorldContent viewer={viewer} subject={subject} onScene={onScene}/>{viewer===subject&&<AnuxeveCirclesPanel viewer={viewer}/>}</>
}
function AnuxeveWorldContent({viewer,subject,onScene}:{viewer:string;subject:string;onScene?:(scene:string)=>void}){
 const own=viewer===subject,qc=useQueryClient(),key=['anuxeve-world',viewer,subject]
 const [draft,setDraft]=useState<World|null>(null),[playing,setPlaying]=useState(false),[audioError,setAudioError]=useState('')
 const audio=useRef<{context:AudioContext;source:AudioBufferSourceNode}|null>(null)
 const stop=()=>{const active=audio.current;audio.current=null;if(active){try{active.source.stop()}catch{}void active.context.close()}setPlaying(false)}
 useEffect(()=>{const hide=()=>{if(document.visibilityState!=='visible')stop()};document.addEventListener('visibilitychange',hide);return()=>{document.removeEventListener('visibilitychange',hide);const active=audio.current;audio.current=null;if(active){try{active.source.stop()}catch{}void active.context.close()}}},[])
 const request=async(init?:RequestInit)=>{
  const token=readStoredToken(viewer),current=()=>token&&readStoredToken(viewer)===token&&usePulseSession.getState().user?.id===viewer
  if(!current())throw Error('Account changed.')
  const r=await apiJson<Receipt>('/api/anuxeve/profile-world/'+encodeURIComponent(subject),{...init,headers:{Authorization:'Bearer '+token}})
  if(!current())throw Error('Account changed.')
  return confirmed(r,viewer,subject)
 }
 const q=useQuery({queryKey:key,queryFn:({signal})=>request({signal}),retry:false,gcTime:0,refetchInterval:15000})
 const r=q.isError?undefined:q.data
 useEffect(()=>{const id=requestAnimationFrame(()=>onScene?.(r?.scene??'classic'));return()=>cancelAnimationFrame(id)},[r?.scene,onScene])
 useEffect(()=>{const id=requestAnimationFrame(()=>stop());return()=>cancelAnimationFrame(id)},[r?.music,viewer,subject])
 const play=async()=>{
  if(playing){stop();return}if(!r||r.music==='none')return
  try{
   setAudioError('')
   const context=new AudioContext(),source=context.createBufferSource()
   audio.current={context,source}
   source.buffer=synth(context,r.music);source.connect(context.destination)
   source.onended=()=>{if(audio.current?.source===source)stop()}
   await context.resume()
   if(audio.current?.source!==source)return
   source.start();setPlaying(true)
  }catch{stop();setAudioError('Could not play the preview.')}
 }
 const m=useMutation({mutationFn:async(d:World)=>{
  const result=await request({method:'POST',body:JSON.stringify({treeOverride:d.treeOverride,music:d.music,musicVisibility:d.musicVisibility,revision:d.revision,scene:d.scene})})
  const w=result.settings;if(!w||w.revision!==d.revision+1||w.music!==d.music||w.musicVisibility!==d.musicVisibility||w.treeOverride!==d.treeOverride||(d.scene&&(!w.scene||w.scene.theme!==d.scene.theme||w.scene.visibility!==d.scene.visibility)))throw Error('Settings not confirmed.')
  return result
 },onSuccess:next=>{qc.setQueryData(key,next);setDraft(null);void qc.invalidateQueries({queryKey:['anuxeve-tree',viewer]})},onError:()=>void q.refetch()})
 if(!r)return own&&q.isError&&!(q.error instanceof ApiError&&q.error.status===404)?<button className="text-xs underline" onClick={()=>void q.refetch()}>Profile world unavailable · Retry</button>:null
 return <section className="rounded-2xl border border-current/10 p-3 space-y-3">
  {r.scene&&r.scene!=='classic'&&<div className="relative h-28 overflow-hidden rounded-xl"><AnuxeveProfileScene theme={r.scene}/></div>}
  <h3 className="font-semibold">Profile music</h3>
  {r.music==='none'?<p className="text-xs opacity-60">No music selected.</p>:<div className="flex justify-between items-center gap-2"><span className="capitalize text-sm">{r.music} · 15 sec</span><button className="min-h-11 rounded-xl border px-4" onClick={()=>void play()}>{playing?'Stop':'Play'}</button></div>}
  {playing&&<div className="flex gap-1" aria-label="Playing">{[8,15,10,20,12].map((h,i)=><span key={i} className="w-1 rounded-full bg-current opacity-60" style={{height:h}}/>)}</div>}
  {audioError&&<p className="text-xs">{audioError}</p>}
  {own&&r.settings&&<><button className="min-h-11 text-sm underline" disabled={m.isPending} onClick={()=>setDraft(draft?null:r.settings)}>{draft?'Cancel':'Customize music and tree'}</button>
  {draft&&<fieldset className="space-y-2" disabled={m.isPending}>
   <label className="block text-xs">Original ambient track<select className="block min-h-11 w-full rounded-xl bg-transparent border px-3 capitalize" value={draft.music} onChange={e=>setDraft({...draft,music:e.target.value})}>{tracks.map(t=><option key={t}>{t}</option>)}</select></label>
   <label className="block text-xs">Music visibility<select className="block min-h-11 w-full rounded-xl bg-transparent border px-3 capitalize" value={draft.musicVisibility} onChange={e=>setDraft({...draft,musicVisibility:e.target.value})}><option>private</option><option>connections</option></select></label>
   {r.settings.canCustomizeTree?<label className="block text-xs">Living tree<select className="block min-h-11 w-full rounded-xl bg-transparent border px-3 capitalize" value={draft.treeOverride??'signup'} onChange={e=>setDraft({...draft,treeOverride:e.target.value==='signup'?null:e.target.value})}>{['signup',...trees].map(t=><option key={t}>{t}</option>)}</select></label>:<p className="text-xs">Signup tree: {r.settings.signupTree}. Changing it requires Pro, Elite or Legacy.</p>}
   {draft.scene&&<><label className="block text-xs">Time-based scene<select className="block min-h-11 w-full rounded-xl bg-transparent border px-3 capitalize" value={draft.scene.theme} onChange={e=>setDraft({...draft,scene:{...draft.scene!,theme:e.target.value}})}>{scenes.map(t=><option key={t} disabled={t!=='classic'&&!r.settings!.canCustomizeTree&&t!==draft.scene!.theme}>{t}</option>)}</select></label><label className="block text-xs">Scene visibility<select className="block min-h-11 w-full rounded-xl bg-transparent border px-3" value={draft.scene.visibility} onChange={e=>setDraft({...draft,scene:{...draft.scene!,visibility:e.target.value}})}><option value="private">Only me</option><option value="connections">Connections</option></select></label></>}
   <button className="min-h-11 w-full rounded-xl border" onClick={()=>{stop();m.mutate(draft)}}>{m.isPending?'Saving…':'Save profile world'}</button>
  </fieldset>}
  {m.isError&&<p role="alert" className="text-xs text-rose-500">{m.error.message}</p>}</>}
 </section>
}
