'use client'

import { useEffect, useState } from 'react'
import { profileDayPhase, type ProfileDayPhase } from '@/lib/anuxeve/profile-day-phase'

const palettes = {
  morning: { sky: '#688a9e', horizon: '#f5c58a', hill: '#577868', land: '#294c49', light: '#fff1ba', x: 110, y: 59 },
  noon: { sky: '#5593bf', horizon: '#c6e2dc', hill: '#729c89', land: '#416c60', light: '#fff8d4', x: 180, y: 24 },
  evening: { sky: '#594e79', horizon: '#ed9d68', hill: '#825965', land: '#393d52', light: '#ffddaa', x: 240, y: 75 },
  night: { sky: '#101b36', horizon: '#344765', hill: '#34465a', land: '#192c3e', light: '#e8ecdc', x: 243, y: 31 },
} satisfies Record<ProfileDayPhase, {sky: string; horizon: string; hill: string; land: string; light: string; x: number; y: number}>

const stars = [[24,19],[54,40],[87,15],[126,33],[155,13],[188,48],[278,20],[313,43],[338,12]]
/** Decorative, deterministic and motionless; never overrides an uploaded cover.
 * The minute-boundary refresh is independent of the account and does not
 * transmit the viewer's timezone. SSR keeps the pre-existing cover underneath.
 */
export function AnuxeveProfileScene({theme='classic'}:{theme?:string}) {
  const [phase, setPhase] = useState<ProfileDayPhase | null>(null)
  useEffect(() => {
    const refresh = () => setPhase(profileDayPhase(new Date().getHours()))
    refresh()
    const timer = window.setInterval(refresh, 30_000)
    window.addEventListener('focus', refresh)
    document.addEventListener('visibilitychange', refresh)
    return () => {
      window.clearInterval(timer)
      window.removeEventListener('focus', refresh)
      document.removeEventListener('visibilitychange', refresh)
    }
  }, [])
  if (!phase) return null
  const p = palettes[phase]
  const night = phase === 'night'
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden"
      style={{background: `linear-gradient(180deg, ${p.sky}, ${p.horizon})`}}>
      <svg viewBox="0 0 360 132" preserveAspectRatio="xMidYMid slice" className="absolute inset-0 h-full w-full">
        {night ? (
          <>
            {stars.map(([x,y]) => <circle key={x} cx={x} cy={y} r={1.15} fill={p.light} opacity=".8" />)}
            <path d="M251 14 A17 17 0 1 0 260 42 A15 15 0 0 1 251 14Z" fill={p.light}/>
          </>
        ) : (
          <>
            <circle cx={p.x} cy={p.y} r="29" fill={p.light} opacity=".14"/>
            <circle cx={p.x} cy={p.y} r="17" fill={p.light}/>
            <path d="M18 34 Q28 26 38 34 Q48 26 58 34 M80 48 Q89 41 98 48 Q107 41 116 48" stroke={p.land} strokeWidth="1.4" strokeLinecap="round" fill="none" opacity=".7"/>
            <path d="M275 50 H332 M288 55 H346" stroke="#fff" strokeWidth="3" strokeLinecap="round" opacity=".26"/>
          </>
        )}
        {theme==='ocean'?<><rect y="83" width="360" height="49" fill={p.hill}/>{[0,1,2,3,4].map(i=><path key={i} d={'M0 '+(89+i*10)+' Q45 '+(84+i*10)+' 90 '+(89+i*10)+' T180 '+(89+i*10)+' T270 '+(89+i*10)+' T360 '+(89+i*10)} fill="none" stroke={i%2?p.land:p.light} strokeOpacity=".6" strokeWidth="2"/>)}</>:theme==='city'?<><rect y="105" width="360" height="27" fill={p.land}/>{[32,55,42,72,48,64,35,56,42,68,37,48].map((h,i)=><g key={i}><rect x={i*30+2} y={110-h} width="25" height={h} fill={i%2?p.land:p.hill}/>{Array.from({length:Math.floor(h/12)},(_,j)=><rect key={j} x={i*30+9} y={116-h+j*12} width="3" height="5" fill={p.light} opacity=".65"/>)}</g>)}</>:<><path d="M0 105 Q47 66 102 92 T210 87 T360 89 V132 H0Z" fill={p.hill}/><path d="M0 116 Q64 88 125 110 T244 105 T360 108 V132 H0Z" fill={p.land}/>{theme==='forest'&&[24,52,93,287,324,350].map((x,i)=><path key={x} d={'M'+x+' '+(67+i%3*9)+' l-18 39 h11 l-17 20 h48 l-17-20 h10Z'} fill={p.land}/>)}</>}
      </svg>
    </div>
  )
}
