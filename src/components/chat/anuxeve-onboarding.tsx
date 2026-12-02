'use client'

import { useEffect,useRef,useState } from 'react'
import type { FormEvent } from 'react'
import type { AppUser } from '@/lib/types'
import { usePulseSession } from '@/lib/pulse-store'
import { storeSessionToken,readStoredToken } from '@/lib/session-token-client'
import { PULSE_COLORS,AVATAR_GRADIENTS,type AvatarColor } from '@/lib/pulse-utils'

type Screen='identity'|'credentials'|'profile'|'verify'|'login'|'reset'|'resetVerify'
type TreeStyle='oak'|'willow'|'pine'
type Challenge={challengeId:string;expiresInSeconds:number}
type Session={user:AppUser;token:string}
const inputClass='min-h-12 w-full rounded-xl border border-current/20 bg-transparent px-3 py-2 text-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2'
const primaryClass='min-h-12 w-full rounded-xl bg-emerald-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50'

async function request<T>(action:string,body:Record<string,unknown>,signal:AbortSignal):Promise<T>{
  const r=await fetch('/api/anuxeve/auth/'+action,{method:'POST',headers:{'Content-Type':'application/json'},cache:'no-store',body:JSON.stringify(body),signal})
  const data=await r.json()
  if(!r.ok)throw new Error(typeof data.error==='string'?data.error:'Account request failed.')
  return data as T
}
function TreeChoice({style}:{style:TreeStyle}){
  return <svg viewBox="0 0 96 76" className="h-20 w-full" aria-hidden="true">
    <path d="M48 69 Q45 44 48 24 M48 44 L28 31 M48 38 L69 26" stroke="#a38467" strokeWidth="4" strokeLinecap="round" fill="none"/>
    {style==='pine'?<path d="M48 5 23 37H34L16 54H80L62 37H73Z" fill="#407459"/>:style==='willow'?<><ellipse cx="48" cy="27" rx="32" ry="18" fill="#7e9e6a"/><path d="M23 24 Q11 45 18 62 M32 28 Q22 43 29 61 M63 27 Q78 45 70 63 M74 24 Q90 46 80 59" stroke="#6b986c" strokeWidth="6" strokeLinecap="round" fill="none"/></>:<><circle cx="48" cy="19" r="19" fill="#56835e"/><circle cx="29" cy="33" r="18" fill="#719b68"/><circle cx="68" cy="32" r="20" fill="#648c61"/><circle cx="48" cy="35" r="20" fill="#80a578"/></>}
    <path d="M13 69H83" stroke="#a6a493" strokeWidth="1" strokeLinecap="round"/>
  </svg>
}

export function AnuxeveOnboarding(){
  const setUser=usePulseSession(s=>s.setUser)
  const [screen,setScreen]=useState<Screen>('identity')
  const [name,setName]=useState('')
  const [username,setUsername]=useState('')
  const [birthDate,setBirthDate]=useState('')
  const [email,setEmail]=useState('')
  const [password,setPassword]=useState('')
  const [color,setColor]=useState<AvatarColor>('emerald')
  const [treeStyle,setTreeStyle]=useState<TreeStyle>('oak')
  const [challenge,setChallenge]=useState('')
  const [code,setCode]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState('')
  const controller=useRef<AbortController|null>(null)
  const heading=useRef<HTMLHeadingElement>(null)
  useEffect(()=>()=>controller.current?.abort(),[])
  useEffect(()=>heading.current?.focus(),[screen])
  function navigate(next:Screen){
    controller.current?.abort()
    setBusy(false);setError('');setNotice('');setCode('');setScreen(next)
    if(next==='identity'||next==='login'||next==='reset'){setPassword('');setChallenge('')}
  }
  function enter(result:Session){
    if(!result.user?.id || !/^[a-f0-9]{64}$/.test(result.token))throw new Error('Account session was not confirmed.')
    storeSessionToken(result.user.id,result.token)
    if(readStoredToken(result.user.id)!==result.token)throw new Error('Your browser could not store the session.')
    setPassword('');setCode('');setUser(result.user)
  }
  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    if(busy||controller.current)return
    setError('');setNotice('')
    if(screen==='identity'){
      if(!name.trim()||!/^[a-z0-9_]{3,20}$/.test(username)||!birthDate){setError('Complete your display name, username and date of birth.');return}
      const today=new Date().toISOString().slice(0,10)
      const age=Number(today.slice(0,4))-Number(birthDate.slice(0,4))-(today.slice(5)<birthDate.slice(5)?1:0)
      if(age<18||age>120){setError('This preview is available to adults aged 18 and over.');return}
      setScreen('credentials');return
    }
    if(screen==='credentials'){
      if([...password].length<15||new TextEncoder().encode(password).length>256){setError('Use at least 15 characters and at most 256 UTF-8 bytes.');return}
      setScreen('profile');return
    }
    const abort=new AbortController()
    controller.current=abort;setBusy(true)
    try{
      if(screen==='profile'){
        const r=await request<Challenge>('signup-start',{name,username,birthDate,email,password,color,treeStyle},abort.signal)
        if(abort.signal.aborted)return
        if(!/^[a-f0-9]{48}$/.test(r.challengeId))throw new Error('Verification request was not confirmed.')
        setChallenge(r.challengeId);setPassword('');setCode('');setScreen('verify');setNotice('If registration is available, a code has been sent to your email.')
      }else if(screen==='verify'){
        const r=await request<Session>('signup-verify',{challengeId:challenge,code},abort.signal)
        if(!abort.signal.aborted)enter(r)
      }else if(screen==='login'){
        const r=await request<Session>('login',{email,password},abort.signal)
        if(!abort.signal.aborted)enter(r)
      }else if(screen==='reset'){
        const r=await request<Challenge>('reset-start',{email},abort.signal)
        if(abort.signal.aborted)return
        if(!/^[a-f0-9]{48}$/.test(r.challengeId))throw new Error('Recovery request was not confirmed.')
        setChallenge(r.challengeId);setPassword('');setCode('');setScreen('resetVerify');setNotice('If an account exists, a code has been sent to your email.')
      }else{
        const r=await request<{ok:boolean}>('reset-verify',{challengeId:challenge,code,password},abort.signal)
        if(abort.signal.aborted)return
        if(r.ok!==true)throw new Error('Password reset was not confirmed.')
        setPassword('');setCode('');setChallenge('');setScreen('login');setNotice('Password changed. Sign in with your new password.')
      }
    }catch(error){if(!abort.signal.aborted)setError(error instanceof Error?error.message:'Request failed. Try again.')}
    finally{if(controller.current===abort){controller.current=null;setBusy(false)}}
  }
  const signup=['identity','credentials','profile','verify'].includes(screen)
  const step=({identity:1,credentials:2,profile:3,verify:4} as Partial<Record<Screen,number>>)[screen]
  const title=({identity:'Create your account',credentials:'Your private credentials',profile:'Make it yours',verify:'Verify your email',login:'Welcome back',reset:'Recover your account',resetVerify:'Choose a new password'})[screen]
  return <main className="pulse-scroll min-h-0 flex-1 overflow-y-auto bg-gradient-to-b from-emerald-950/[0.04] to-transparent px-6 py-10">
    <div className="mx-auto max-w-md space-y-6">
      <div className="text-center">
        <p className="text-sm font-semibold tracking-widest text-emerald-800 dark:text-emerald-300">ANUXEVE</p>
        {signup&&<div className="mt-4 flex gap-2" aria-label={`Step ${step} of 4`}>{[1,2,3,4].map(n=><div key={n} className={`h-1 flex-1 rounded-full ${n<=(step??0)?'bg-emerald-700':'bg-current/10'}`}/>)}</div>}
        <h1 ref={heading} tabIndex={-1} className="mt-5 text-2xl font-semibold outline-none">{title}</h1>
        {signup&&<p className="mt-2 text-xs opacity-70">Step {step} of 4</p>}
      </div>
      <form className="space-y-4" onSubmit={submit}>
        {screen==='identity'&&<>
          <label className="block space-y-1 text-sm">Display name<input className={inputClass} autoComplete="name" required maxLength={32} value={name} onChange={e=>setName(e.target.value)}/></label>
          <label className="block space-y-1 text-sm">Username<input className={inputClass} autoComplete="username" required minLength={3} maxLength={20} pattern="[a-z0-9_]+" value={username} onChange={e=>setUsername(e.target.value.toLowerCase().replace(/[^a-z0-9_]/g,''))}/></label>
          <label className="block space-y-1 text-sm">Date of birth<input className={inputClass} type="date" required autoComplete="bday" value={birthDate} max={new Date().toISOString().slice(0,10)} onChange={e=>setBirthDate(e.target.value)}/><span className="block text-xs opacity-70">Private. Adults-only preview.</span></label>
        </>}
        {['credentials','login','reset'].includes(screen)&&<label className="block space-y-1 text-sm">Email<input className={inputClass} type="email" autoComplete="email" required maxLength={254} value={email} onChange={e=>setEmail(e.target.value)}/></label>}
        {['credentials','login','resetVerify'].includes(screen)&&<label className="block space-y-1 text-sm">{screen==='resetVerify'?'New password':'Password'}<input className={inputClass} type="password" autoComplete={screen==='login'?'current-password':'new-password'} required minLength={15} maxLength={256} value={password} onChange={e=>setPassword(e.target.value)}/><span className="block text-xs opacity-70">At least 15 characters.</span></label>}
        {screen==='profile'&&<>
          <fieldset><legend className="text-sm font-medium mb-2">Avatar color</legend>
            <div className="flex flex-wrap gap-2">{PULSE_COLORS.map(c=><button key={c} type="button" aria-label={c+' avatar'} aria-pressed={color===c} onClick={()=>setColor(c)} className={`size-11 rounded-full bg-gradient-to-br ${AVATAR_GRADIENTS[c]} ${color===c?'ring-2 ring-offset-2 ring-emerald-500':''}`}>{color===c&&<span className="text-white" aria-hidden>✓</span>}</button>)}</div>
          </fieldset>
          <fieldset><legend className="text-sm font-medium mb-2">Your tree</legend><div className="grid grid-cols-3 gap-2">{(['oak','willow','pine'] as const).map(s=><button key={s} type="button" aria-pressed={treeStyle===s} onClick={()=>setTreeStyle(s)} className={`rounded-xl border p-2 capitalize text-xs ${treeStyle===s?'border-emerald-600':'border-current/15'}`}><TreeChoice style={s}/>{s}</button>)}</div></fieldset>
        </>}
        {(screen==='verify'||screen==='resetVerify')&&<label className="block space-y-1 text-sm">Email verification code<input className={inputClass+' text-center tracking-[0.4em] tabular-nums'} autoComplete="one-time-code" inputMode="numeric" required pattern="[0-9]{6}" maxLength={6} value={code} onChange={e=>setCode(e.target.value.replace(/\D/g,''))}/><span className="block text-xs opacity-70">The code expires after 10 minutes.</span></label>}
        {notice&&<p role="status" className="text-xs opacity-80">{notice}</p>}
        {error&&<p role="alert" className="text-sm text-rose-600 dark:text-rose-400">{error}</p>}
        <button type="submit" className={primaryClass} disabled={busy}>{busy?'Please wait…':({identity:'Continue',credentials:'Continue',profile:'Send verification code',verify:'Create account',login:'Sign in',reset:'Send recovery code',resetVerify:'Reset password'})[screen]}</button>
      </form>
      <div className="flex flex-wrap justify-center gap-4 text-sm">
        {screen==='identity'?<button className="underline" type="button" disabled={busy} onClick={()=>navigate('login')}>Already have an account? Sign in</button>:null}
        {screen==='credentials'||screen==='profile'?<button type="button" disabled={busy} className="underline" onClick={()=>navigate(screen==='profile'?'credentials':'identity')}>Back</button>:null}
        {screen==='login'?<><button type="button" className="underline" disabled={busy} onClick={()=>navigate('identity')}>Create account</button><button type="button" className="underline" disabled={busy} onClick={()=>navigate('reset')}>Forgot password?</button></>:null}
        {screen==='verify'||screen==='resetVerify'||screen==='reset'?<button type="button" disabled={busy} className="underline" onClick={()=>navigate(screen==='verify'?'identity':'login')}>{screen==='verify'?'Restart sign up':'Back to sign in'}</button>:null}
      </div>
    </div>
  </main>
}
