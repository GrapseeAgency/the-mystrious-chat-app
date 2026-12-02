'use client'
import { useState } from 'react'
import { useQuery,useMutation,useQueryClient } from '@tanstack/react-query'
import { apiJson,ApiError } from '@/lib/pulse-utils'
import { navigateHash } from '@/lib/hash-router'
import { UserAvatar } from './user-avatar'
type Mode='off'|'region'|'global'
type Pref={visibility:Mode;region:string|null;revision:number}
type Person={id:string;name:string;username:string|null;color:string;avatar:string|null;about:string}
type Settings={ownerId:string;preference:Pref}
type Page={ownerId:string;scope:string;people:Person[];nextCursor:string|null}
const actionClass='min-h-11 rounded-xl border border-current/15 px-3 py-2 text-sm disabled:opacity-50'
export function AnuxeveExplore({owner}:{owner:string}){
  const client=useQueryClient()
  const [opened,setOpened]=useState(false)
  const [draft,setDraft]=useState<Pref|null>(null)
  const [query,setQuery]=useState('')
  const [submitted,setSubmitted]=useState('')
  const [after,setAfter]=useState('')
  const settings=useQuery({queryKey:['anuxeve-discovery',owner],queryFn:async()=>{
    const r=await apiJson<Settings>('/api/anuxeve/discovery')
    if(r.ownerId!==owner)throw Error('Account changed.')
    return r.preference
  },retry:false,staleTime:0})
  const confirmed=settings.data
  const selection=draft??confirmed
  const scope=confirmed?.visibility==='region'?'region':'global'
  const browse=useQuery({queryKey:['anuxeve-explore',owner,scope,submitted,after,confirmed?.revision],queryFn:async()=>{
    const r=await apiJson<Page>('/api/anuxeve/discovery?'+new URLSearchParams({scope,q:submitted,after}))
    if(r.ownerId!==owner||r.scope!==scope)throw Error('Account changed.')
    return r
  },enabled:opened&&!!confirmed&&confirmed.visibility!=='off'&&!settings.isError,refetchInterval:15000,staleTime:0,retry:false})
  const save=useMutation({mutationFn:async(p:Pref)=>{
    const r=await apiJson<Settings>('/api/anuxeve/discovery',{method:'POST',body:JSON.stringify(p)})
    if(r.ownerId!==owner||r.preference.revision!==p.revision+1)throw Error('Settings not confirmed.')
    return r.preference
  },onSuccess:p=>{
    client.setQueryData(['anuxeve-discovery',owner],p)
    client.removeQueries({queryKey:['anuxeve-explore',owner]})
    setDraft(null);setAfter('');setSubmitted('');setQuery('')
  },onError:()=>void settings.refetch()})
  if(settings.error instanceof ApiError&&settings.error.status===404)return null
  if(!opened)return <button className="mx-3 mt-3 rounded-2xl border border-current/15 p-4 text-left" onClick={()=>setOpened(true)}><span className="block font-semibold">Explore</span><span className="text-xs opacity-70">Discover people by mutual choice.</span></button>
  return <section className="mx-3 mt-3 space-y-3 rounded-2xl border border-current/15 p-4">
    <div className="flex items-center justify-between"><h2 className="font-semibold">Explore</h2><button className={actionClass} onClick={()=>setOpened(false)}>Close</button></div>
    {settings.isError?<div role="alert" className="text-sm">Discovery is unavailable. <button className="underline" onClick={()=>void settings.refetch()}>Retry</button></div>:!selection?<p role="status" className="text-sm">Loading preferences…</p>:<>
      <p className="text-xs opacity-75">Off by default. Share only an approximate, self-declared region or join the worldwide directory. No GPS or precise location is collected.</p>
      <fieldset className="flex flex-wrap gap-2" disabled={save.isPending}>
        <legend className="mb-2 text-sm">Who can discover you?</legend>
        {(['off','region','global'] as const).map(v=><button type="button" key={v} aria-pressed={selection.visibility===v} className={actionClass+(selection.visibility===v?' bg-emerald-700 text-white':'')} onClick={()=>setDraft({...selection,visibility:v,region:v==='region'?selection.region??'':null})}>{v==='off'?'Hidden':v==='region'?'Same region':'Worldwide'}</button>)}
      </fieldset>
      {selection.visibility==='region'&&<label className="block text-sm">Broad region<input className="mt-1 min-h-11 w-full rounded-xl border border-current/20 bg-transparent px-3" value={selection.region??''} maxLength={64} placeholder="Province or state" disabled={save.isPending} onChange={e=>setDraft({...selection,region:e.target.value})}/></label>}
      {draft&&<div className="flex gap-2"><button className={actionClass+' bg-emerald-700 text-white'} disabled={save.isPending} onClick={()=>save.mutate(draft)}>Save privacy</button><button className={actionClass} disabled={save.isPending} onClick={()=>setDraft(null)}>Discard</button></div>}
      {save.isError&&<p role="alert" className="text-sm text-rose-600">{save.error.message}</p>}
      {confirmed?.visibility==='off'?<p className="text-sm opacity-70">You are hidden from Explore.</p>:confirmed&&<>
        <form className="flex gap-2" onSubmit={e=>{e.preventDefault();setAfter('');setSubmitted(query.trim())}}>
          <input aria-label="Search discoverable people" placeholder="Name or username" className="min-w-0 flex-1 rounded-xl border border-current/20 bg-transparent px-3 text-sm" maxLength={32} value={query} onChange={e=>setQuery(e.target.value)}/>
          <button className={actionClass}>Search</button>
        </form>
        <p className="text-xs opacity-70">{scope==='region'?'People who chose the same broad region.':'People who opted into worldwide discovery.'}</p>
        {browse.isError?<p role="alert" className="text-sm">Could not load people. <button className="underline" onClick={()=>void browse.refetch()}>Retry</button></p>:browse.isPending?<p role="status" className="text-sm">Finding people…</p>:browse.data?.people.length===0?<p className="text-sm opacity-70">No matching people yet.</p>:browse.data?.people.map(p=><button key={p.id} className="flex min-h-14 w-full items-center gap-3 rounded-xl border border-current/10 p-2 text-left" onClick={()=>navigateHash('/user/'+encodeURIComponent(p.id))}><UserAvatar name={p.name} color={p.color} avatar={p.avatar} size={40}/><span className="min-w-0"><span className="block truncate text-sm font-medium">{p.name}</span>{p.username&&<span className="block truncate text-xs opacity-70">@{p.username}</span>}</span></button>)}
        <div className="flex gap-2">{after&&<button className={actionClass} onClick={()=>setAfter('')}>First page</button>}{browse.data?.nextCursor&&<button className={actionClass} onClick={()=>setAfter(browse.data!.nextCursor!)}>Next page</button>}</div>
      </>}
    </>}
  </section>
}
