// Pulse - Status story composer (WhatsApp/Telegram-style).
// Two modes: Text (caption + gradient background, live full-screen
// preview) and Photo (upload via /api/uploads + optional caption).
// Posts to POST /api/stories and invalidates ['stories', me.id].
'use client'
import { StoryMusicButton } from './story-music-button'

import { useEffect, useRef, useState } from 'react'
import { readStoredToken } from '@/lib/session-token-client'
import { usePulseSession } from '@/lib/pulse-store'
import { motion } from 'framer-motion'
import { useQueryClient } from '@tanstack/react-query'
import { ImagePlus, LoaderCircle, Type, X } from 'lucide-react'
import { toast } from 'sonner'
import type { AppUser } from '@/lib/types'
import { apiJson, compressImageToDataUrl, gradientFor, PULSE_COLORS } from '@/lib/pulse-utils'
import { cn } from '@/lib/utils'
import { storiesQueryKey } from '@/components/chat/stories-sheet'

const PHOTO_FILTERS=['original','warm','cool','mono'] as const
type PhotoFilter=typeof PHOTO_FILTERS[number]
const PHOTO_STICKERS=['none','star','heart','moon'] as const
type PhotoSticker=typeof PHOTO_STICKERS[number]
type StickerPlacement={x:number;y:number;size:number}
const DEFAULT_STICKER_PLACEMENT:StickerPlacement={x:1,y:1,size:.09}
function samePlacement(a:StickerPlacement,b:StickerPlacement){return a.x===b.x&&a.y===b.y&&a.size===b.size}
async function renderStoryFilter(source:string,filter:PhotoFilter,sticker:PhotoSticker,placement:StickerPlacement){
  if(filter==='original'&&sticker==='none')return source
  const image=await new Promise<HTMLImageElement>((resolve,reject)=>{
    const el=new Image();el.onload=()=>resolve(el);el.onerror=()=>reject(Error('Could not read photo'));el.src=source
  })
  const canvas=document.createElement('canvas')
  canvas.width=image.naturalWidth;canvas.height=image.naturalHeight
  if(canvas.width<1||canvas.height<1||canvas.width>1280||canvas.height>1280)throw Error('Photo size exceeded preparation limit')
  const ctx=canvas.getContext('2d')
  if(!ctx)throw Error('Photo filter unavailable')
  ctx.drawImage(image,0,0)
  const pixels=ctx.getImageData(0,0,canvas.width,canvas.height)
  const p=pixels.data
  for(let i=0;i<p.length;i+=4){
    const r=p[i],g=p[i+1],b=p[i+2]
    if(filter==='warm'){p[i]=r*1.06+5;p[i+1]=g*1.01+1;p[i+2]=b*.91}
    else if(filter==='cool'){p[i]=r*.92;p[i+1]=g*1.01+1;p[i+2]=b*1.08+5}
    else if(filter==='mono'){const gray=r*.213+g*.715+b*.072;p[i]=gray;p[i+1]=gray;p[i+2]=gray}
  }
  ctx.putImageData(pixels,0,0)
  if(sticker!=='none'){
    const r=Math.min(canvas.width,canvas.height)*Math.max(.04,Math.min(.18,placement.size)),margin=r*1.35
    ctx.save();ctx.translate(margin+(canvas.width-2*margin)*Math.max(0,Math.min(1,placement.x)),margin+(canvas.height-2*margin)*Math.max(0,Math.min(1,placement.y)));ctx.scale(r,r)
    ctx.fillStyle='#172638dd';ctx.beginPath();ctx.arc(0,0,1,0,2*Math.PI);ctx.fill()
    ctx.fillStyle=sticker==='heart'?'#f0a0ae':sticker==='moon'?'#f0e8cb':'#ffd37e'
    ctx.beginPath()
    if(sticker==='star'){for(let i=0;i<10;i++){const a=2*Math.PI*i/10-Math.PI/2,rr=i%2===0?.73:.32;const x=Math.cos(a)*rr,y=Math.sin(a)*rr;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y)}}
    else if(sticker==='heart'){ctx.moveTo(0,.65);ctx.bezierCurveTo(-.9,-.05,-.87,-.75,-.34,-.58);ctx.bezierCurveTo(-.18,-.56,-.08,-.4,0,-.28);ctx.bezierCurveTo(.08,-.4,.18,-.56,.34,-.58);ctx.bezierCurveTo(.87,-.75,.9,-.05,0,.65)}
    else{ctx.moveTo(.25,-.74);ctx.bezierCurveTo(-.77,-.83,-.95,.48,-.12,.72);ctx.bezierCurveTo(.28,.83,.59,.57,.7,.26);ctx.bezierCurveTo(-.04,.53,-.4,-.24,.25,-.74)}
    ctx.closePath();ctx.fill();ctx.restore()
  }
  return canvas.toDataURL('image/jpeg',.82)
}
export const STORY_COMPOSER_CAPTION_MAX = 280

interface StoryComposerSheetProps {
  me: AppUser
  onClose: () => void
}

export function StoryComposerSheet({ me, onClose }: StoryComposerSheetProps) {
  const queryClient = useQueryClient()
  const [mode, setMode] = useState<'text' | 'photo'>('text')
  const [caption, setCaption] = useState('')
  const [music,setMusic]=useState('none')
  const publication=useRef<{key:string;id:string}|null>(null)
  const [background, setBackground] = useState<string>('emerald')
  const [photo, setPhoto] = useState<{ imagePath: string; preview: string } | null>(null)
  const [uploading, setUploading] = useState(false)
  const [posting, setPosting] = useState(false)
  const fileRef = useRef<HTMLInputElement | null>(null)
  const original=useRef<string|null>(null)
  const [filter,setFilter]=useState<PhotoFilter>('original')
  const [sticker,setSticker]=useState<PhotoSticker>('none')
  const [placement,setPlacement]=useState(DEFAULT_STICKER_PLACEMENT)
  const [placementDraft,setPlacementDraft]=useState(DEFAULT_STICKER_PLACEMENT)
  const pending=useRef<AbortController|null>(null)
  const mounted=useRef(true)
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;pending.current?.abort()}},[])
  const current=(token:string)=>mounted.current&&usePulseSession.getState().user?.id===me.id&&readStoredToken(me.id)===token
  const uploadPhoto=async(dataUrl:string,token:string,signal:AbortSignal)=>{
    if(!current(token)||signal.aborted)throw Error('Account changed')
    const up=await apiJson<{imagePath:string}>('/api/uploads',{
      method:'POST',headers:{Authorization:'Bearer '+token},body:JSON.stringify({dataUrl}),signal,
    })
    if(!current(token)||signal.aborted)throw Error('Account changed')
    if(!up.imagePath)throw Error('Photo upload was not confirmed')
    return up.imagePath
  }

  const canPost =
    !posting &&
    !uploading &&
    (mode === 'text' ? caption.trim().length > 0 : photo !== null)

  const pickPhoto = async (file: File | undefined) => {
    const token=readStoredToken(me.id)
    if(!file||!token||!current(token)||posting)return
    pending.current?.abort()
    const controller=new AbortController();pending.current=controller
    setUploading(true)
    try {
      const dataUrl=await compressImageToDataUrl(file)
      const path=await uploadPhoto(dataUrl,token,controller.signal)
      original.current=dataUrl
      setFilter('original');setSticker('none');setPlacement(DEFAULT_STICKER_PLACEMENT);setPlacementDraft(DEFAULT_STICKER_PLACEMENT)
      setPhoto({imagePath:path,preview:dataUrl})
    }catch{
      if(!controller.signal.aborted&&current(token))toast.error('Could not attach that photo')
    }finally{
      if(pending.current===controller){pending.current=null;if(current(token))setUploading(false)}
      if(fileRef.current)fileRef.current.value=''
    }
  }
  const applyFilter=async(next:PhotoFilter,chosen:PhotoSticker=sticker,requested:StickerPlacement=placement)=>{
    const source=original.current,token=readStoredToken(me.id)
    if(!source||!token||!current(token)||posting||uploading||(next===filter&&chosen===sticker&&samePlacement(requested,placement)))return
    pending.current?.abort()
    const controller=new AbortController();pending.current=controller
    setUploading(true)
    try{
      const rendered=await renderStoryFilter(source,next,chosen,requested)
      const path=await uploadPhoto(rendered,token,controller.signal)
      setPhoto({imagePath:path,preview:rendered});setFilter(next);setSticker(chosen);setPlacement(requested);setPlacementDraft(requested)
    }catch{
      if(!controller.signal.aborted&&current(token))toast.error('Could not apply that filter. Your previous photo is kept.')
    }finally{
      if(pending.current===controller){pending.current=null;if(current(token))setUploading(false)}
    }
  }

  const post = async () => {
    const token=readStoredToken(me.id)
    if(!canPost||!token||!current(token))return
    setPosting(true)
    try {
      const key=JSON.stringify([me.id,caption.trim(),mode,mode==='text'?background:photo?.imagePath,music])
      const attempt=publication.current?.key===key?publication.current:{key,id:crypto.randomUUID()}
      publication.current=attempt
      const receipt=await apiJson<{ story:{id:string;music?:string} }>('/api/stories', {
        method: 'POST',headers:{Authorization:'Bearer '+token},
        body: JSON.stringify({
          requesterId: me.id,
          caption: caption.trim(),
          music,clientId:attempt.id,
          ...(mode === 'text' ? { background } : {}),
          ...(mode === 'photo' && photo ? { imagePath: photo.imagePath } : {}),
        }),
      })
      if(!current(token))return
      if(!receipt.story?.id||(receipt.story.music??'none')!==music)throw Error('Publication not confirmed.')
      toast.success('Status posted')
      // ring row picks up the new story instantly
      void queryClient.invalidateQueries({ queryKey: storiesQueryKey(me.id) })
      onClose()
    } catch (error) {
      if(!current(token))return
      toast.error(error instanceof Error ? error.message : 'Could not post the status')
      setPosting(false)
    }
  }

  return (
    <motion.div
      initial={{ y: '100%' }}
      animate={{ y: 0 }}
      exit={{ y: '100%' }}
      transition={{ type: 'spring', stiffness: 320, damping: 34 }}
      className="absolute inset-0 z-[80] flex flex-col overflow-hidden"
      role="dialog"
      aria-modal="true"
      aria-label="New status"
    >
      {/* live preview stage - full-screen gradient (text) or photo */}
      {mode === 'text' ? (
        <div className={cn('absolute inset-0 bg-gradient-to-br', gradientFor(background))} aria-hidden />
      ) : (
        <div className="absolute inset-0 bg-zinc-950" aria-hidden />
      )}
      {mode === 'text' ? (
        <div className="pointer-events-none relative flex min-h-0 flex-1 items-center justify-center px-8">
          {caption.trim() ? (
            <p className="max-h-[52dvh] w-full overflow-y-auto whitespace-pre-wrap text-center text-[26px] font-bold leading-snug text-white [text-shadow:0_1px_14px_rgba(0,0,0,0.28)]">
              {caption}
            </p>
          ) : (
            <p className="text-center text-[22px] font-semibold text-white/60">
              Type your status…
            </p>
          )}
        </div>
      ) : (
        <div className="relative flex min-h-0 flex-1 items-center justify-center p-4">
          {photo ? (
            <div className="relative flex max-h-full items-center justify-center">
              <img
                src={photo.preview}
                alt="Status photo preview"
                className="max-h-full max-w-full rounded-2xl object-contain shadow-2xl shadow-black/60"
              />
              {caption.trim() ? (
                <p className="absolute inset-x-4 bottom-4 rounded-2xl bg-black/55 px-3.5 py-2 text-center text-[15px] font-medium leading-snug text-white backdrop-blur-sm">
                  <span className="line-clamp-3 whitespace-pre-wrap">{caption}</span>
                </p>
              ) : null}
            </div>
          ) : (
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              disabled={uploading}
              className="flex h-44 w-64 flex-col items-center justify-center gap-3 rounded-3xl border-2 border-dashed border-white/25 text-white/70 outline-none transition-colors hover:border-amber-400/60 hover:text-amber-300 active:scale-[0.98] disabled:opacity-60"
            >
              {uploading ? (
                <>
                  <LoaderCircle className="size-7 animate-spin" aria-hidden />
                  <span className="text-sm font-medium">Uploading…</span>
                </>
              ) : (
                <>
                  <ImagePlus className="size-8" aria-hidden />
                  <span className="text-sm font-semibold">Choose a photo</span>
                  <span className="text-xs text-white/50">It disappears after 24 hours</span>
                </>
              )}
            </button>
          )}
        </div>
      )}

      {/* top bar */}
      <div className="absolute inset-x-0 top-0 z-10 flex items-center gap-2 bg-gradient-to-b from-black/45 to-transparent px-3 pb-8 pt-[max(0.6rem,env(safe-area-inset-top))]">
        <button
          type="button"
          aria-label="Discard status"
          onClick={onClose}
          className="flex size-10 items-center justify-center rounded-full text-white/90 outline-none transition-transform hover:bg-white/10 active:scale-90"
        >
          <X className="size-5" aria-hidden />
        </button>
        <h2 className="text-[15px] font-bold tracking-tight text-white">New status</h2>
        <button
          type="button"
          onClick={post}
          disabled={!canPost}
          className="ml-auto flex h-9 items-center rounded-full bg-white px-4 text-[13px] font-bold text-zinc-900 shadow-lg shadow-black/25 outline-none transition-all hover:bg-emerald-50 active:scale-95 disabled:opacity-40"
        >
          {posting ? <LoaderCircle className="size-4 animate-spin" aria-hidden /> : 'Post'}
        </button>
      </div>

      {/* control panel */}
      <div className="relative z-10 shrink-0 rounded-t-3xl bg-zinc-900/95 pb-[max(0.9rem,env(safe-area-inset-bottom))] pt-3 backdrop-blur-xl">
        <input
          ref={fileRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          className="hidden"
          onChange={(e) => pickPhoto(e.target.files?.[0])}
          aria-label="Choose a photo from your device"
        />

        {/* mode toggle */}
        <div className="mx-auto mb-3 flex w-fit gap-1 rounded-full bg-white/10 p-1" role="tablist" aria-label="Status type">
          {([
            { key: 'text', label: 'Text', icon: Type },
            { key: 'photo', label: 'Photo', icon: ImagePlus },
          ] as const).map(({ key, label, icon: Icon }) => {
            const active = mode === key
            return (
              <button
                key={key}
                type="button"
                role="tab"
                aria-selected={active}
                disabled={posting||uploading}
                onClick={() => {
                  setMode(key)
                  if (key === 'photo' && !photo) fileRef.current?.click()
                }}
                className={cn(
                  'flex h-8 items-center gap-1.5 rounded-full px-4 text-[13px] font-semibold outline-none transition-all active:scale-95',
                  active ? 'bg-amber-500 text-white shadow-sm' : 'text-zinc-300 hover:text-white',
                )}
              >
                <Icon className="size-3.5" aria-hidden />
                {label}
              </button>
            )
          })}
        </div>

        {mode==='photo'&&photo&&<div className="flex gap-2 overflow-x-auto px-3 pb-3" role="group" aria-label="Photo filter">
          {PHOTO_FILTERS.map(f=><button key={f} type="button" disabled={posting||uploading} aria-pressed={filter===f} onClick={()=>void applyFilter(f)} className={cn('min-h-11 shrink-0 rounded-xl px-3 text-xs font-semibold capitalize disabled:opacity-50',filter===f?'bg-white text-zinc-900':'bg-white/10 text-white')}>{f}</button>)}
        </div>}
        {mode==='photo'&&photo&&<div className="flex gap-2 overflow-x-auto px-3 pb-3" role="group" aria-label="Photo sticker">
          {PHOTO_STICKERS.map(s=><button key={s} type="button" disabled={posting||uploading} aria-pressed={sticker===s} onClick={()=>void applyFilter(filter,s)} className={cn('min-h-11 shrink-0 rounded-xl px-3 text-xs font-semibold capitalize disabled:opacity-50',sticker===s?'bg-white text-zinc-900':'bg-white/10 text-white')}>{s}</button>)}
        </div>}
        {mode==='photo'&&photo&&sticker!=='none'&&<fieldset className="mx-3 mb-3 space-y-2 rounded-xl border border-white/15 p-3 text-xs text-white" disabled={posting||uploading}>
          <legend className="px-1 font-semibold">Sticker placement</legend>
          {([{key:'x',label:'Horizontal',min:0,max:1,step:.01},{key:'y',label:'Vertical',min:0,max:1,step:.01},{key:'size',label:'Size',min:.04,max:.18,step:.01}] as const).map(control=><label key={control.key} className="flex items-center gap-2"><span className="w-20">{control.label}</span><input aria-label={control.label} className="min-w-0 flex-1" type="range" min={control.min} max={control.max} step={control.step} value={placementDraft[control.key]} onChange={e=>setPlacementDraft({...placementDraft,[control.key]:Number(e.target.value)})}/></label>)}
          <div className="flex items-center gap-3"><button type="button" className="min-h-11 flex-1 rounded-lg border border-white/20" onClick={()=>setPlacementDraft(DEFAULT_STICKER_PLACEMENT)}>Reset</button><button type="button" className="min-h-11 flex-1 rounded-lg bg-white/15 disabled:opacity-50" disabled={samePlacement(placement,placementDraft)} onClick={()=>void applyFilter(filter,sticker,placementDraft)}>Apply</button></div>
          {!samePlacement(placement,placementDraft)&&<p>Apply to update the published photo.</p>}
        </fieldset>}
        <div className="flex items-center gap-2 px-4 pb-3"><label className="text-xs text-white/70" htmlFor="story-music">Soundtrack</label><select id="story-music" disabled={posting} value={music} onChange={e=>setMusic(e.target.value)} className="min-w-0 flex-1 rounded-xl bg-black/40 px-3 py-2 text-sm text-white"><option value="none">None</option><option value="dawn">Dawn</option><option value="tide">Tide</option><option value="starlight">Starlight</option></select><StoryMusicButton key={music} track={music}/></div>
        {mode === 'text' ? (
          <>
            {/* gradient swatches */}
            <div className="mb-2.5 flex items-center justify-center gap-2.5 px-4" role="radiogroup" aria-label="Background gradient">
              {PULSE_COLORS.map((color) => {
                const active = background === color
                return (
                  <motion.button
                    key={color}
                    type="button"
                    role="radio"
                    aria-checked={active}
                    aria-label={`${color} background`}
                    onClick={() => setBackground(color)}
                    whileTap={{ scale: 0.82 }}
                    animate={{ scale: active ? 1.18 : 1 }}
                    transition={{ type: 'spring', stiffness: 500, damping: 24 }}
                    className={cn(
                      'size-7 rounded-full bg-gradient-to-br shadow-md outline-none',
                      gradientFor(color),
                      active && 'ring-2 ring-white ring-offset-2 ring-offset-zinc-900',
                    )}
                  />
                )
              })}
            </div>
            <div className="px-3">
              <textarea
                value={caption}
                onChange={(e) => setCaption(e.target.value.slice(0, STORY_COMPOSER_CAPTION_MAX))}
                rows={2}
                maxLength={STORY_COMPOSER_CAPTION_MAX}
                placeholder="What's happening?"
                aria-label="Status text"
                className="w-full resize-none rounded-2xl border border-white/10 bg-white/10 px-4 py-3 text-[15px] text-white placeholder:text-white/40 outline-none focus:border-amber-400/60 focus:ring-2 focus:ring-amber-500/30"
              />
              <p className="mt-1 text-right text-[10px] font-medium tabular-nums text-white/40">
                {caption.length}/{STORY_COMPOSER_CAPTION_MAX}
              </p>
            </div>
          </>
        ) : (
          <div className="flex items-end gap-2 px-3">
            <div className="flex-1">
              <input
                value={caption}
                onChange={(e) => setCaption(e.target.value.slice(0, STORY_COMPOSER_CAPTION_MAX))}
                maxLength={STORY_COMPOSER_CAPTION_MAX}
                placeholder={photo ? 'Add a caption… (optional)' : 'Choose a photo first'}
                aria-label="Photo caption"
                disabled={!photo}
                className="h-11 w-full rounded-2xl border border-white/10 bg-white/10 px-4 text-[15px] text-white placeholder:text-white/40 outline-none focus:border-amber-400/60 focus:ring-2 focus:ring-amber-500/30 disabled:opacity-50"
              />
              <p className="mt-1 text-right text-[10px] font-medium tabular-nums text-white/40">
                {caption.length}/{STORY_COMPOSER_CAPTION_MAX}
              </p>
            </div>
            {photo ? (
              <button
                type="button"
                onClick={() => fileRef.current?.click()}
                disabled={uploading}
                className="flex h-11 shrink-0 items-center gap-1.5 rounded-2xl bg-white/10 px-3.5 text-[13px] font-semibold text-white outline-none transition-colors hover:bg-white/15 active:scale-95 disabled:opacity-50"
              >
                {uploading ? (
                  <LoaderCircle className="size-4 animate-spin" aria-hidden />
                ) : (
                  <ImagePlus className="size-4" aria-hidden />
                )}
                Change
              </button>
            ) : null}
          </div>
        )}
      </div>
    </motion.div>
  )
}
